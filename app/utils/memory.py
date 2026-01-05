"""Conversation memory management."""

from typing import Dict, List, Optional
from langchain.memory import ConversationBufferMemory, ConversationSummaryMemory
from langchain_core.messages import HumanMessage, AIMessage
from app.logging_config import get_logger

logger = get_logger(__name__)


class ConversationMemory:
    """Manages conversation memory for agents."""

    def __init__(self, memory_type: str = "buffer"):
        """
        Initialize conversation memory.

        Args:
            memory_type: Type of memory ("buffer" or "summary")
        """
        self.memory_type = memory_type
        self.memories: Dict[str, any] = {}

    def get_memory(self, conversation_id: str):
        """
        Get or create memory for a conversation.

        Args:
            conversation_id: Unique conversation identifier

        Returns:
            Memory instance
        """
        if conversation_id not in self.memories:
            if self.memory_type == "summary":
                self.memories[conversation_id] = ConversationSummaryMemory(
                    llm=None,  # Will be set when needed
                    return_messages=True,
                )
            else:
                self.memories[conversation_id] = ConversationBufferMemory(
                    return_messages=True
                )

        return self.memories[conversation_id]

    def add_message(self, conversation_id: str, human_message: str, ai_message: str):
        """
        Add messages to conversation memory.

        Args:
            conversation_id: Conversation identifier
            human_message: Human message
            ai_message: AI response
        """
        memory = self.get_memory(conversation_id)
        memory.chat_memory.add_user_message(human_message)
        memory.chat_memory.add_ai_message(ai_message)

    def get_messages(self, conversation_id: str) -> List:
        """
        Get conversation messages.

        Args:
            conversation_id: Conversation identifier

        Returns:
            List of messages
        """
        if conversation_id not in self.memories:
            return []

        memory = self.memories[conversation_id]
        return memory.chat_memory.messages

    def clear_memory(self, conversation_id: str):
        """
        Clear memory for a conversation.

        Args:
            conversation_id: Conversation identifier
        """
        if conversation_id in self.memories:
            del self.memories[conversation_id]
            logger.info(f"Cleared memory for conversation: {conversation_id}")


# Global memory manager
conversation_memory = ConversationMemory()


