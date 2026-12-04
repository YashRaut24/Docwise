import logging
from chromadb.errors import NotFoundError
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from state import retriever, generator

logger = logging.getLogger(__name__)
router = APIRouter()


class ChatRequest(BaseModel):
    doc_id: str
    question: str


@router.post("/chat")
def chat(request: ChatRequest):
    if not request.question.strip():
        return JSONResponse(status_code=400, content={"error": "Question cannot be empty."})

    try:
        chunks = retriever.retrieve(request.question, doc_id=request.doc_id)

        if not chunks:
            return {
                "answer": "I couldn't find relevant information in this document.",
                "pages_used": []
            }

        result = generator.generate(request.question, chunks)

        return {
            "answer": result["answer"],
            "pages_used": result["pages_used"]
        }

    except (NotFoundError, ValueError):
        return JSONResponse(
            status_code=404,
            content={"error": "Document not found. Please upload the PDF again."}
        )
    except Exception:
        logger.exception("Chat request failed for doc_id=%s", request.doc_id)
        return JSONResponse(
            status_code=500,
            content={"error": "Something went wrong while generating an answer. Please try again."}
        )