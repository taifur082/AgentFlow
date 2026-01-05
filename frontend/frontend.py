"""Enhanced Streamlit frontend with conversation history and improved UI."""

import streamlit as st
import requests
import json
import time
from datetime import datetime
from typing import List, Dict, Optional
import uuid

# Page configuration
st.set_page_config(
    page_title="AgentFlow",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Configuration
API_URL = "http://127.0.0.1:9999/chat"
API_STREAM_URL = "http://127.0.0.1:9999/chat/stream"
API_UPLOAD_URL = "http://127.0.0.1:9999/upload"

# Model configurations
MODEL_NAMES_GROQ = ["llama-3.3-70b-versatile", "mixtral-8x7b-32768"]
MODEL_NAMES_OPENAI = ["gpt-4o-mini"]


def initialize_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = str(uuid.uuid4())
    if "system_prompt" not in st.session_state:
        st.session_state.system_prompt = "Act as an AI chatbot who is smart and friendly"
    if "selected_provider" not in st.session_state:
        st.session_state.selected_provider = "Groq"
    if "selected_model" not in st.session_state:
        st.session_state.selected_model = MODEL_NAMES_GROQ[0]
    if "allow_search" not in st.session_state:
        st.session_state.allow_search = False
    if "use_streaming" not in st.session_state:
        st.session_state.use_streaming = False
    if "use_rag" not in st.session_state:
        st.session_state.use_rag = False
    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = []


def display_message(message: Dict, is_user: bool = False):
    """
    Display a chat message with proper formatting.

    Args:
        message: Message dictionary with content, timestamp, etc.
        is_user: Whether this is a user message
    """
    with st.chat_message("user" if is_user else "assistant"):
        st.markdown(message["content"])
        if "timestamp" in message:
            st.caption(f"_{message['timestamp']}_")
        if "model_used" in message:
            st.caption(f"Model: {message.get('model_used', 'N/A')}")


def send_message(
    user_input: str,
    use_streaming: bool = False,
) -> Optional[Dict]:
    """
    Send message to API and get response.

    Args:
        user_input: User's message
        use_streaming: Whether to use streaming

    Returns:
        Response dictionary or None if error
    """
    payload = {
        "model_name": st.session_state.selected_model,
        "model_provider": st.session_state.selected_provider,
        "system_prompt": st.session_state.system_prompt,
        "messages": [user_input],
        "allow_search": st.session_state.allow_search,
        "conversation_id": st.session_state.conversation_id,
        "use_rag": st.session_state.use_rag,
    }

    try:
        if use_streaming:
            return send_streaming_message(payload)
        else:
            response = requests.post(API_URL, json=payload, timeout=300)
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Error: {response.status_code} - {response.text}")
                return None
    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {str(e)}")
        return None


def send_streaming_message(payload: Dict) -> Optional[Dict]:
    """
    Send message with streaming response.

    Args:
        payload: Request payload

    Returns:
        Complete response dictionary
    """
    try:
        response = requests.post(API_STREAM_URL, json=payload, stream=True, timeout=300)
        if response.status_code != 200:
            st.error(f"Error: {response.status_code} - {response.text}")
            return None

        # Create placeholder for streaming response
        message_placeholder = st.empty()
        full_response = ""

        # Process streaming chunks
        for line in response.iter_lines():
            if line:
                line_str = line.decode("utf-8")
                if line_str.startswith("data: "):
                    data_str = line_str[6:]  # Remove "data: " prefix
                    try:
                        data = json.loads(data_str)
                        if "chunk" in data:
                            full_response += data["chunk"]
                            # Update placeholder with current response
                            message_placeholder.markdown(full_response + "▌")
                        if data.get("done", False):
                            # Final response
                            return {
                                "response": full_response,
                                "conversation_id": data.get("conversation_id"),
                                "model_used": data.get("model_used"),
                                "search_used": data.get("search_used", False),
                            }
                        if "error" in data:
                            st.error(f"Error: {data['error']}")
                            return None
                    except json.JSONDecodeError:
                        continue

        return {"response": full_response}

    except requests.exceptions.RequestException as e:
        st.error(f"Streaming request failed: {str(e)}")
        return None


def new_conversation():
    """Start a new conversation."""
    st.session_state.messages = []
    st.session_state.conversation_id = str(uuid.uuid4())


def export_conversation() -> str:
    """
    Export conversation to JSON format.

    Returns:
        JSON string of conversation
    """
    export_data = {
        "conversation_id": st.session_state.conversation_id,
        "timestamp": datetime.now().isoformat(),
        "messages": st.session_state.messages,
        "settings": {
            "provider": st.session_state.selected_provider,
            "model": st.session_state.selected_model,
            "system_prompt": st.session_state.system_prompt,
            "allow_search": st.session_state.allow_search,
        },
    }
    return json.dumps(export_data, indent=2)


# Initialize session state
initialize_session_state()

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")

    # System prompt
    system_prompt = st.text_area(
        "System Prompt",
        value=st.session_state.system_prompt,
        height=100,
        help="Define the AI agent's personality and behavior",
    )
    st.session_state.system_prompt = system_prompt

    # Provider selection
    provider = st.radio(
        "Provider",
        ("Groq", "OpenAI"),
        index=0 if st.session_state.selected_provider == "Groq" else 1,
    )
    st.session_state.selected_provider = provider

    # Model selection
    if provider == "Groq":
        selected_model = st.selectbox(
            "Groq Model",
            MODEL_NAMES_GROQ,
            index=MODEL_NAMES_GROQ.index(st.session_state.selected_model)
            if st.session_state.selected_model in MODEL_NAMES_GROQ
            else 0,
        )
    else:
        selected_model = st.selectbox(
            "OpenAI Model",
            MODEL_NAMES_OPENAI,
            index=MODEL_NAMES_OPENAI.index(st.session_state.selected_model)
            if st.session_state.selected_model in MODEL_NAMES_OPENAI
            else 0,
        )
    st.session_state.selected_model = selected_model

    # Options
    st.session_state.allow_search = st.checkbox(
        "Enable Web Search",
        value=st.session_state.allow_search,
        help="Allow the agent to search the web for information",
    )

    st.session_state.use_streaming = st.checkbox(
        "Use Streaming",
        value=st.session_state.use_streaming,
        help="Stream responses in real-time",
    )

    st.session_state.use_rag = st.checkbox(
        "Use RAG (Document Context)",
        value=st.session_state.use_rag,
        help="Use uploaded documents for context",
    )

    st.divider()

    # File upload
    st.subheader("📄 Document Upload")
    uploaded_file = st.file_uploader(
        "Upload Document",
        type=["pdf", "txt", "docx"],
        help="Upload PDF, TXT, or DOCX files for RAG",
    )

    if uploaded_file is not None:
        if st.button("Upload & Process", use_container_width=True):
            with st.spinner("Processing document..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                data = {"conversation_id": st.session_state.conversation_id}

                try:
                    response = requests.post(API_UPLOAD_URL, files=files, data=data)
                    if response.status_code == 200:
                        result = response.json()
                        st.success(
                            f"✅ {result['message']} ({result['chunks']} chunks created)"
                        )
                        st.session_state.uploaded_files.append(uploaded_file.name)
                        st.rerun()
                    else:
                        st.error(f"Upload failed: {response.text}")
                except Exception as e:
                    st.error(f"Upload error: {str(e)}")

    if st.session_state.uploaded_files:
        st.caption("Uploaded files:")
        for fname in st.session_state.uploaded_files:
            st.caption(f"  • {fname}")

    st.divider()

    # Conversation management
    st.subheader("💬 Conversation")
    if st.button("🆕 New Conversation", use_container_width=True):
        new_conversation()
        st.rerun()

    if st.session_state.messages:
        if st.button("📥 Export Conversation", use_container_width=True):
            export_json = export_conversation()
            st.download_button(
                label="Download JSON",
                data=export_json,
                file_name=f"conversation_{st.session_state.conversation_id[:8]}.json",
                mime="application/json",
            )

    st.divider()

    # Info
    st.info(
        f"**Conversation ID:**\n`{st.session_state.conversation_id[:8]}...`\n\n"
        f"**Messages:** {len(st.session_state.messages) // 2}"
    )

# Main chat interface
st.title("🤖 AgentFlow")
st.caption("Create and interact with AI agents powered by LangGraph")

# Display chat history
for message in st.session_state.messages:
    display_message(message, is_user=message.get("role") == "user")

# Chat input
if user_input := st.chat_input("Ask anything..."):
    # Add user message to history
    user_message = {
        "role": "user",
        "content": user_input,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    st.session_state.messages.append(user_message)
    display_message(user_message, is_user=True)

    # Get response
    with st.spinner("Thinking..."):
        response_data = send_message(
            user_input,
            use_streaming=st.session_state.use_streaming,
        )

        if response_data:
            # Add assistant response to history
            assistant_message = {
                "role": "assistant",
                "content": response_data.get("response", ""),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "model_used": response_data.get("model_used", "N/A"),
                "search_used": response_data.get("search_used", False),
            }
            st.session_state.messages.append(assistant_message)

            # Display response (if not streaming)
            if not st.session_state.use_streaming:
                display_message(assistant_message, is_user=False)

            # Update conversation ID if provided
            if "conversation_id" in response_data:
                st.session_state.conversation_id = response_data["conversation_id"]

            st.rerun()

