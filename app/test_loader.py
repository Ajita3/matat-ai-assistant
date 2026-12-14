from app.services.document_loader import load_documents


documents = load_documents()

for doc in documents:
    print("\nDocument:", doc["document"])
    print("Content preview:", doc["content"][:150])