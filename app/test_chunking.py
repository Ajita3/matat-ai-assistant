
from app.services.document_loader import load_documents
from app.services.chunking import chunk_documents


# Load original documents
documents = load_documents()

# Convert documents into chunks
chunks = chunk_documents(documents)

print("\nTotal chunks created:", len(chunks))

# Display the first five chunks
for chunk in chunks[:5]:

    print("\n------------------------------")
    print("Document:", chunk["document"])
    print("Chunk index:", chunk["chunk_index"])
    print("Chunk content:")
    print(chunk["text"])
