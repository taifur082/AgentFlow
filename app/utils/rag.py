"""RAG (Retrieval Augmented Generation) utilities."""

from typing import List, Optional
from app.utils.document_processor import document_processor
from app.logging_config import get_logger

logger = get_logger(__name__)


class RAGPipeline:
    """Simple RAG pipeline for document-based conversations."""

    def __init__(self):
        """Initialize RAG pipeline."""
        self.documents: dict = {}  # conversation_id -> documents

    def add_documents(self, conversation_id: str, documents: List[str]):
        """
        Add documents to conversation context.

        Args:
            conversation_id: Conversation identifier
            documents: List of document chunks
        """
        if conversation_id not in self.documents:
            self.documents[conversation_id] = []

        self.documents[conversation_id].extend(documents)
        logger.info(
            f"Added {len(documents)} document chunks to conversation {conversation_id}"
        )

    def get_context(self, conversation_id: str, query: str, top_k: int = 3) -> str:
        """
        Get relevant context from documents for a query.

        Args:
            conversation_id: Conversation identifier
            query: User query
            top_k: Number of relevant chunks to return

        Returns:
            Context string
        """
        if conversation_id not in self.documents or not self.documents[conversation_id]:
            return ""

        # Simple keyword-based retrieval (in production, use embeddings + vector store)
        query_lower = query.lower()
        query_words = set(query_lower.split())

        # Score documents by keyword matches
        scored_docs = []
        for doc in self.documents[conversation_id]:
            doc_lower = doc.lower()
            doc_words = set(doc_lower.split())
            score = len(query_words.intersection(doc_words))
            scored_docs.append((score, doc))

        # Sort by score and get top_k
        scored_docs.sort(reverse=True, key=lambda x: x[0])
        top_docs = [doc for _, doc in scored_docs[:top_k] if _ > 0]

        if not top_docs:
            return ""

        context = "\n\n".join(top_docs)
        logger.debug(f"Retrieved {len(top_docs)} relevant chunks for query")

        return f"\n\nRelevant context from uploaded documents:\n{context}\n"

    def clear_documents(self, conversation_id: str):
        """
        Clear documents for a conversation.

        Args:
            conversation_id: Conversation identifier
        """
        if conversation_id in self.documents:
            del self.documents[conversation_id]
            logger.info(f"Cleared documents for conversation {conversation_id}")


# Global RAG pipeline instance
rag_pipeline = RAGPipeline()


