# Ask the Documents – Multilingual RAG API

A document question-answering API built using Python, FastAPI, Qdrant, FastEmbed and Google Gemini. The goal was to build a system that can answer questions using information from a collection of English and Hebrew documents, while also identifying when the requested information is not available.

## 1. Setup and Run

Clone the repository:

```powershell
git clone https://github.com/Ajita3/matat-ai-assistant.git; cd matat-ai-assistant
```

Create a virtual environment and install the required packages:

```powershell
python -m venv .venv; .venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create a `.env` file from the example and add your Gemini API key:

```powershell
Copy-Item .env.example .env
```

Start the application:

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Once the server is running, open `http://127.0.0.1:8000/docs` to test the API.

To send a question, open another PowerShell terminal and run:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/ask" -H "Content-Type: application/json" -d "{\"question\":\"How much does standard delivery cost?\"}"
```

The application builds its document index during startup, so the first launch may take a little longer while the embedding model is loaded and the documents are indexed.

## 2. Design

I used a multilingual embedding model because the document collection contains both English and Hebrew documents. The model I selected was `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, which produces 384-dimensional embeddings. I used FastEmbed to run the model locally without needing a GPU.

For vector storage, I chose Qdrant in local mode. It stores the document embeddings along with their filenames and other metadata. When a user submits a question, the system converts it into an embedding and retrieves the five most relevant passages using cosine similarity.

For chunking, I used a heading- and paragraph-based approach instead of splitting the documents at completely arbitrary positions. Each chunk has a maximum size of approximately 900 characters, with 120 characters of overlap for larger text blocks. I chose this approach to keep related information together and avoid losing context when a passage is split.

Finally, I used Google Gemini 2.5 Flash to generate answers from the retrieved passages. The prompt instructs the model to use only the provided documents and not guess when information is missing. I also added validation to check that the returned source passages actually exist in the retrieved content.

## 3. Results

I tested the system using all six questions provided in `questions.json`.

| No. | Question | System's answer | Correct? |
|---|---|---|---|
| 1 | How much does standard delivery cost, and when is it free? | Standard delivery costs 25 NIS and is free for orders above 349 NIS. | Yes |
| 2 | What is the return period for Summit Club members? | 30 days. | Yes |
| 3 | מהן שעות הפתיחה של סניף באר שבע ביום שלישי? | סניף באר שבע פתוח ביום שלישי בין 9:30 ל-19:00. | Yes |
| 4 | כמה עולה השכרת אוהל לשני אנשים ליום, ומהי תקופת ההשכרה המינימלית? | השכרת אוהל לשני אנשים עולה 60 ₪ ליום, ותקופת ההשכרה המינימלית היא יומיים. | Yes |
| 5 | How much does zipper replacement cost at the repair lab? Answer only in Hebrew. | עלות החלפת רוכסן במעבדה היא 90 ₪. | Yes |
| 6 | What is the purchase price of the Ridgeline Aravah 2 tent? | The information is not available in the provided documents. | Yes |

All six questions produced the expected outcomes. The tests covered English and Hebrew questions, a request for an answer in a specific language, and a question where the answer was not present in the documents.

For the sixth question, the system correctly returned `answerable: false` with an empty sources list instead of making up a price.

## 4. Decision Log

**Decision 1 – Choosing the embedding model**

Since the documents were written in two different languages, I decided not to use an English-only embedding model. I selected a multilingual MiniLM model so that the system could work with both English and Hebrew content. I also wanted something lightweight enough to run on my laptop.

**Decision 2 – Choosing the chunking approach**

Initially, I considered splitting the documents into fixed-size pieces. However, I wanted to avoid separating information that belonged to the same section. I went with heading- and paragraph-based chunking, with overlap for longer passages, to preserve more context during retrieval.

**Decision 3 – Choosing Qdrant for vector storage**

I chose Qdrant in local mode because I wanted a vector database that I could run locally without setting up a separate hosted service. It also allowed me to store the document text and metadata alongside the embeddings, which made retrieving the original sources easier.

**Something I tried that did not work**

I initially explored using Sentence Transformers with PyTorch for generating embeddings. However, I ran into a Windows application-control error involving PyTorch's `shm.dll`, which prevented it from loading correctly. Rather than spending too much time troubleshooting the environment, I switched to FastEmbed, which worked with the multilingual model and allowed me to continue without relying on PyTorch.

## 5. Limitations and Future Improvements

There are a few areas I would like to improve if I had more time.

- **Retrieval accuracy:** Some relevant passages do not always appear at the very top of the search results, especially when a question is phrased differently from the document.
- **Evaluation:** I have tested the six provided questions, but I would like to build a larger evaluation set to test more question variations and improve retrieval reliability.
- **Reranking:** Adding a reranking stage could help prioritize the most relevant passages before sending them to Gemini.
- **Performance:** The document index is rebuilt whenever the application starts. Saving and reusing the index would make subsequent startups faster.
- **Error handling:** I would like to improve how the application handles temporary LLM API failures and other service errors.

## 6. Time Spent

Approximately 5 hours.
