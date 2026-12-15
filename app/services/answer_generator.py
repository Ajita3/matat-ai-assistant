

import os
import json

from dotenv import load_dotenv
from google import genai


# Load environment variables from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Please add it to your .env file."
    )


# Initialize Gemini client
client = genai.Client(api_key=API_KEY)


def generate_answer(question, retrieved_chunks):
    """
    Generate an answer using only the retrieved document passages.
    """

    # Prepare document context
    context = []

    for chunk in retrieved_chunks:
        context.append({
            "document": chunk["document"],
            "passage": chunk["text"]
        })

    # Create the prompt
    prompt = f"""
You are a document question-answering assistant.

Answer the user's question using ONLY the supplied document passages.

Rules:
1. Follow the language explicitly requested by the user.
   If no language is specified, answer in the same language as the question.
2. Do not use outside knowledge.
3. If the passages do not contain enough information,
   return answerable as false.
4. Never guess or invent information.
5. If answerable is true, provide up to 5 sources.
6. Each source must contain the exact document filename
   and an exact supporting passage copied from the context.
7. If answerable is false, return an empty sources list.
8. Return only valid JSON. Do not use Markdown code fences.

USER QUESTION:
{question}

DOCUMENT PASSAGES:
{json.dumps(context, ensure_ascii=False)}

Return valid JSON with exactly these keys:

{{
    "answer": "Your answer",
    "answerable": true,
    "sources": [
        {{
            "document": "filename.md",
            "passage": "Exact supporting passage"
        }}
    ]
}}

For an unanswerable question, use:

{{
    "answer": "The information is not available in the provided documents.",
    "answerable": false,
    "sources": []
}}
"""

    # Generate response using Gemini
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    # Check for an empty response
    if not response.text:
        print("Gemini response:", repr(response))
        raise RuntimeError(
            "Gemini returned an empty response."
        )

    # Parse the JSON response
    try:
        result = json.loads(response.text)

    except json.JSONDecodeError as error:
        print("Invalid Gemini response:", repr(response.text))
        raise ValueError(
            "Gemini did not return valid JSON."
        ) from error

    # Validate response structure
    if not isinstance(result, dict):
        raise ValueError("Gemini response must be a JSON object.")

    if not isinstance(result.get("answer"), str):
        raise ValueError("Invalid answer returned by the model.")

    if not isinstance(result.get("answerable"), bool):
        raise ValueError("Invalid answerable value.")

    if not isinstance(result.get("sources"), list):
        raise ValueError("Invalid sources format.")

    # Handle unanswerable questions
    if not result["answerable"]:
        return {
            "answer": result["answer"],
            "answerable": False,
            "sources": []
        }

    # Validate citations against retrieved passages
    valid_sources = []

    for source in result["sources"][:5]:

        if not isinstance(source, dict):
            continue

        for chunk in retrieved_chunks:

            if (
                source.get("document") == chunk["document"]
                and isinstance(source.get("passage"), str)
                and source["passage"]
                and source["passage"] in chunk["text"]
            ):
                valid_sources.append({
                    "document": chunk["document"],
                    "passage": source["passage"]
                })
                break

    if not valid_sources:
        raise ValueError(
            "The model did not provide a verifiable source."
        )

    # Return the required response format
    return {
        "answer": result["answer"],
        "answerable": True,
        "sources": valid_sources
    }
