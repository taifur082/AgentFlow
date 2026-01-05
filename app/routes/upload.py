"""File upload endpoint routes."""

from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List

from app.models.request import FileUploadResponse
from app.utils.document_processor import document_processor
from app.utils.rag import rag_pipeline
from app.exceptions import ValidationError
from app.logging_config import get_logger
import uuid

logger = get_logger(__name__)

router = APIRouter(prefix="/upload", tags=["upload"])

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx", ".doc"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


@router.post("", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    conversation_id: str = None,
) -> FileUploadResponse:
    """
    Upload and process a document file.

    Args:
        file: Uploaded file
        conversation_id: Optional conversation ID (generated if not provided)

    Returns:
        FileUploadResponse with upload status
    """
    try:
        # Generate conversation ID if not provided
        if not conversation_id:
            conversation_id = str(uuid.uuid4())

        # Validate file extension
        file_ext = "." + file.filename.split(".")[-1].lower() if "." in file.filename else ""
        if file_ext not in ALLOWED_EXTENSIONS:
            raise ValidationError(
                f"File type {file_ext} not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
            )

        # Read file content
        content = await file.read()

        # Validate file size
        if len(content) > MAX_FILE_SIZE:
            raise ValidationError(f"File size exceeds maximum of {MAX_FILE_SIZE / 1024 / 1024}MB")

        # Process document
        chunks = document_processor.process_uploaded_file(content, file.filename)

        # Add to RAG pipeline
        rag_pipeline.add_documents(conversation_id, chunks)

        logger.info(
            f"File {file.filename} uploaded and processed for conversation {conversation_id}"
        )

        return FileUploadResponse(
            success=True,
            message=f"File '{file.filename}' processed successfully",
            chunks=len(chunks),
            conversation_id=conversation_id,
        )

    except ValidationError as e:
        logger.warning(f"Upload validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Upload error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")


@router.delete("/{conversation_id}")
async def clear_documents(conversation_id: str):
    """
    Clear documents for a conversation.

    Args:
        conversation_id: Conversation identifier

    Returns:
        Success message
    """
    rag_pipeline.clear_documents(conversation_id)
    return {"message": f"Documents cleared for conversation {conversation_id}"}


