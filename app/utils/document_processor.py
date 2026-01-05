"""Document processing utilities for file uploads."""

import os
from typing import List, Optional
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
)
from app.logging_config import get_logger
from app.exceptions import ValidationError

logger = get_logger(__name__)


class DocumentProcessor:
    """Process uploaded documents for RAG."""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize document processor.

        Args:
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )

    def load_document(self, file_path: str) -> List[str]:
        """
        Load document from file path.

        Args:
            file_path: Path to document file

        Returns:
            List of document chunks

        Raises:
            ValidationError: If file type is not supported
        """
        file_ext = Path(file_path).suffix.lower()

        try:
            if file_ext == ".pdf":
                loader = PyPDFLoader(file_path)
            elif file_ext == ".txt":
                loader = TextLoader(file_path, encoding="utf-8")
            elif file_ext in [".docx", ".doc"]:
                loader = Docx2txtLoader(file_path)
            else:
                raise ValidationError(
                    f"Unsupported file type: {file_ext}. Supported types: .pdf, .txt, .docx"
                )

            documents = loader.load()
            logger.info(f"Loaded {len(documents)} pages from {file_path}")

            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            text_chunks = [chunk.page_content for chunk in chunks]

            logger.info(f"Split into {len(text_chunks)} chunks")
            return text_chunks

        except Exception as e:
            logger.error(f"Error loading document: {str(e)}", exc_info=True)
            raise ValidationError(f"Failed to load document: {str(e)}")

    def process_uploaded_file(self, file_content: bytes, filename: str) -> List[str]:
        """
        Process uploaded file content.

        Args:
            file_content: File content as bytes
            filename: Original filename

        Returns:
            List of document chunks
        """
        # Save to temporary file
        temp_dir = Path("temp_uploads")
        temp_dir.mkdir(exist_ok=True)

        temp_file = temp_dir / filename
        try:
            with open(temp_file, "wb") as f:
                f.write(file_content)

            # Load and process
            chunks = self.load_document(str(temp_file))

            # Clean up
            os.remove(temp_file)

            return chunks

        except Exception as e:
            # Clean up on error
            if temp_file.exists():
                os.remove(temp_file)
            raise


# Global document processor instance
document_processor = DocumentProcessor()


