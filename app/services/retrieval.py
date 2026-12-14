
from pathlib import Path

from qdrant_client import QdrantClient, models

from app.services.document_loader import load_documents
from app.services.chunking import chunk_documents
from app.services.embeddings import embed_texts, embed_query


COLLECTION_NAME = "matat_documents"
VECTOR_SIZE = 384


class DocumentRetriever:

    def __init__(self):
        project_root = Path(__file__).resolve().parents[2]

        # Store the vector database locally
        self.client = QdrantClient(
            path=str(project_root / "qdrant_data")
        )

    def build_index(self):
        """
        Load documents, create chunks, generate embeddings,
        and store everything in Qdrant.
        """

        documents = load_documents()
        chunks = chunk_documents(documents)

        print(f"Creating embeddings for {len(chunks)} chunks...")

        texts = [chunk["text"] for chunk in chunks]
        vectors = embed_texts(texts)

        # Rebuild the collection to avoid duplicate entries
        if self.client.collection_exists(COLLECTION_NAME):
            self.client.delete_collection(COLLECTION_NAME)

        self.client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )

        points = []

        for index, (chunk, vector) in enumerate(zip(chunks, vectors)):
            points.append(
                models.PointStruct(
                    id=index,
                    vector=vector,
                    payload=chunk
                )
            )

        self.client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )

        print(f"Indexed {len(points)} chunks successfully.")

    def search(self, question, limit=5):
        """
        Find the most relevant document chunks for a question.
        """

        query_vector = embed_query(question)

        results = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=limit,
            with_payload=True
        ).points

        retrieved_chunks = []

        for result in results:
            retrieved_chunks.append({
                "document": result.payload["document"],
                "chunk_index": result.payload["chunk_index"],
                "text": result.payload["text"],
                "score": result.score
            })

        return retrieved_chunks
