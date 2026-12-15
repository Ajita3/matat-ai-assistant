
from app.services.retrieval import DocumentRetriever

retriever = DocumentRetriever()

try:
    questions = [
        "How much does it cost to replace a zipper at the repair lab?",
        "What is the zipper replacement repair price?",
        "How much is a zipper replacement?",
        "כמה עולה החלפת רוכסן במעבדת התיקונים?"
    ]

    for question in questions:
        print("\n" + "=" * 60)
        print("Question:", question)

        results = retriever.search(question, limit=5)

        for rank, result in enumerate(results, start=1):
            print(f"\nRank {rank}: {result['document']}")
            print("Score:", round(result["score"], 4))
            print("Passage:", result["text"][:300])

finally:
    retriever.client.close()
