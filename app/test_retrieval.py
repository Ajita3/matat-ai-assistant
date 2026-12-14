
from app.services.retrieval import DocumentRetriever

retriever = DocumentRetriever()

try:
    retriever.build_index()

    question = "What is the standard delivery cost?"
    results = retriever.search(question, limit=5)

    print("\nQuestion:", question)

    for result in results:
        print("\n----------------------------")
        print("Document:", result["document"])
        print("Similarity:", round(result["score"], 4))
        print("Passage:")
        print(result["text"])

finally:
    retriever.client.close()
