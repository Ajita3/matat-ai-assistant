
from app.services.retrieval import DocumentRetriever


questions = [
    {
        "id": "q1",
        "question": "How much does standard delivery cost, and from what order value is it free?",
        "expected_source": "en_02_shipping_policy.md"
    },
    {
        "id": "q2",
        "question": "I am a Summit Club member. How many days do I have to return an item?",
        "expected_source": "en_03_returns_and_refunds.md"
    },
    {
        "id": "q3",
        "question": "מה שעות הפתיחה של הסניף בבאר שבע ביום שלישי?",
        "expected_source": "he_01_branches_and_pickup.md"
    },
    {
        "id": "q4",
        "question": "כמה עולה להשכיר אוהל זוגי ליום, ומה תקופת ההשכרה המינימלית?",
        "expected_source": "he_04_gear_rental.md"
    },
    {
        "id": "q5",
        "question": "How much does it cost to replace a zipper at the repair lab?",
        "expected_source": "he_03_repair_lab.md"
    },
    {
        "id": "q6",
        "question": "What is the purchase price of the Ridgeline Aravah 2 tent?",
        "expected_source": None
    }
]


retriever = DocumentRetriever()

try:
    retriever.build_index()

    for item in questions:
        print("\n" + "=" * 65)
        print("QUESTION:", item["id"])
        print(item["question"])

        results = retriever.search(item["question"], limit=3)

        print("\nExpected source:", item["expected_source"])
        print("\nRetrieved results:")

        for rank, result in enumerate(results, start=1):
            print(f"\nRank {rank}")
            print("Document:", result["document"])
            print("Similarity:", round(result["score"], 4))
            print("Passage:", result["text"][:350])

        if results:
            actual_source = results[0]["document"]
            print("\nTop result correct:",
                  actual_source == item["expected_source"])

finally:
    retriever.client.close()
