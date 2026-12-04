import logging
import os
import uuid
from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from config import UPLOAD_DIR, MAX_UPLOAD_MB
from core.parser import parse_pdf, get_pdf_metadata
from core.chunker import chunk_pages
from state import retriever

logger = logging.getLogger(__name__)
router = APIRouter()

os.makedirs(UPLOAD_DIR, exist_ok=True)
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        return JSONResponse(status_code=400, content={"error": "Only PDF files are supported"})

    doc_id = str(uuid.uuid4())[:8]
    file_path = os.path.join(UPLOAD_DIR, f"{doc_id}.pdf")

    total_bytes = 0
    header = b""
    try:
        with open(file_path, "wb") as f:
            while chunk := await file.read(1024 * 1024):
                total_bytes += len(chunk)
                if total_bytes > MAX_UPLOAD_BYTES:
                    raise ValueError(f"File too large. Maximum size is {MAX_UPLOAD_MB} MB.")
                if len(header) < 1024:
                    header += chunk[: 1024 - len(header)]
                f.write(chunk)
    except ValueError as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        return JSONResponse(status_code=413, content={"error": str(e)})
    except Exception:
        logger.exception("Failed to save uploaded PDF")
        if os.path.exists(file_path):
            os.remove(file_path)
        return JSONResponse(status_code=500, content={"error": "Failed to save uploaded PDF."})

    if b"%PDF-" not in header:
        if os.path.exists(file_path):
            os.remove(file_path)
        return JSONResponse(status_code=400, content={"error": "Invalid PDF file."})

    try:
        metadata = get_pdf_metadata(file_path)
        pages = parse_pdf(file_path)

        if not pages:
            if os.path.exists(file_path):
                os.remove(file_path)
            return JSONResponse(
                status_code=400,
                content={"error": "Could not extract text from this PDF. It may be scanned."}
            )

        chunks = chunk_pages(pages)
        retriever.ingest_document(doc_id, chunks)

        return {
            "doc_id": doc_id,
            "filename": file.filename,
            "page_count": metadata["page_count"],
            "chunks_created": len(chunks),
            "message": f"Successfully processed '{file.filename}'"
        }

    except Exception:
        logger.exception("Failed to process PDF %s", doc_id)
        if os.path.exists(file_path):
            os.remove(file_path)
        return JSONResponse(status_code=500, content={"error": "Failed to process PDF. Please try again."})

