
from app.services.document_loader import load_documents
from app.services.chunking import chunk_documents
from app.services.embeddings import embed_texts, embed_query

# Load and split documents
documents = load_documents()
chunks = chunk_documents(documents)

# Generate embeddings for the first 3 chunks
texts = [chunk["text"] for chunk in chunks[:3]]
vectors = embed_texts(texts)

print("Number of embeddings:", len(vectors))
print("Vector dimensions:", len(vectors[0]))

# Test an English question
query_vector = embed_query("What is the delivery cost?")

print("Query vector dimensions:", len(query_vector))
print("Embedding test successful!")
