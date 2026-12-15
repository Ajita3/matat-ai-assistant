
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, field_validator

from app.services.retrieval import DocumentRetriever
from app.services.answer_generator import generate_answer


# Request format
class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)

    @field_validator("question")
    @classmethod
    def question_must_not_be_empty(cls, value):
        if not value.strip():
            raise ValueError("Question cannot be empty.")
        return value.strip()


# Source format
class Source(BaseModel):
    document: str
    passage: str


# Response format
class AskResponse(BaseModel):
    answer: str
    answerable: bool
    sources: list[Source]


# Initialize the document retriever when the API starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    retriever = DocumentRetriever()

    try:
        print("Building document index...")
        retriever.build_index()
        app.state.retriever = retriever

        print("Document index is ready.")
        yield

    finally:
        retriever.client.close()
        print("Qdrant connection closed.")


app = FastAPI(
    title="Matat Ask the Documents API",
    description="A multilingual document question-answering service.",
    version="1.0.0",
    lifespan=lifespan
)


# Main question-answering endpoint
@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest, http_request: Request):

    try:
        retriever = http_request.app.state.retriever

        # Retrieve the five most relevant passages
        retrieved_chunks = retriever.search(
            request.question,
            limit=5
        )

        # Generate an answer using the retrieved evidence
        result = generate_answer(
            request.question,
            retrieved_chunks
        )

        return result

    except Exception as error:
        print("Error while processing question:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to process the question. Please try again."
        ) from error
