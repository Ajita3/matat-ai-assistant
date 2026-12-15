
from app.services.retrieval import DocumentRetriever
from app.services.answer_generator import generate_answer


retriever = DocumentRetriever()

questions = [
    "How much does standard delivery cost, and when is it free?",

    "What is the return period for Summit Club members?",

    "מהן שעות הפתיחה של סניף באר שבע ביום שלישי?",

    "כמה עולה השכרת אוהל לשני אנשים ליום, ומהי תקופת ההשכרה המינימלית?",

    "How much does zipper replacement cost at the repair lab? Answer only in Hebrew.",

    "What is the purchase price of the Ridgeline Aravah 2 tent?"
]

try:
    for question in questions:
        print("\n" + "=" * 70)
        print("QUESTION:", question)

        retrieved_chunks = retriever.search(question, limit=5)

        result = generate_answer(question, retrieved_chunks)

        print("\nANSWER:")
        print(result["answer"])

        print("\nANSWERABLE:")
        print(result["answerable"])

        print("\nSOURCES:")
        for source in result["sources"]:
            print("Document:", source["document"])
            print("Passage:", source["passage"])

finally:
    retriever.client.close()
