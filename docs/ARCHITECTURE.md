# Architecture Documentation

## Overview

AgentFlow is built with a modular architecture following separation of concerns principles.

## System Architecture

```
┌─────────────┐
│  Frontend   │  Streamlit UI
│ (Streamlit) │
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────┐
│   Backend   │  FastAPI Server
│  (FastAPI)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Service   │  Agent Service Layer
│   Layer     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Agents    │  LangGraph Agents
│  (LangGraph)│
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   LLMs      │  Groq / OpenAI
│   & Tools   │  Tavily Search
└─────────────┘
```

## Directory Structure

```
project/
├── app/                    # Backend application
│   ├── __init__.py
│   ├── main.py            # FastAPI application entry point
│   ├── config.py          # Configuration management
│   ├── models/            # Pydantic models
│   │   ├── request.py
│   │   └── health.py
│   ├── routes/            # API routes
│   │   ├── chat.py
│   │   ├── stream.py
│   │   └── health.py
│   ├── services/          # Business logic
│   │   └── agent_service.py
│   ├── utils/             # Utilities
│   │   ├── cache.py
│   │   ├── memory.py
│   │   └── tools.py
│   ├── exceptions.py      # Custom exceptions
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # Logging setup
│   ├── middleware.py      # FastAPI middleware
│   ├── security.py        # Security utilities
│   ├── health.py          # Health check logic
│   └── rate_limit.py      # Rate limiting
├── frontend/              # Frontend application
│   └── frontend.py        # Streamlit UI
├── agents/                # Agent modules (legacy)
│   └── __init__.py
├── tests/                 # Test suite
│   ├── test_agent.py
│   ├── test_backend.py
│   └── test_validators.py
├── docs/                  # Documentation
├── config/                # Configuration files
└── scripts/               # Utility scripts
```

## Components

### Frontend (Streamlit)

- **Purpose**: User interface for interacting with AI agents
- **Features**:
  - Conversation history management
  - Real-time streaming support
  - Model and provider selection
  - System prompt configuration
  - Export/import conversations

### Backend (FastAPI)

- **Purpose**: REST API server handling requests
- **Features**:
  - Request validation
  - Rate limiting
  - Error handling
  - Logging and monitoring
  - Health checks

### Service Layer

- **Purpose**: Business logic and agent management
- **Features**:
  - LLM instance caching
  - Response caching
  - Agent creation and invocation
  - Tool management

### Agent Layer (LangGraph)

- **Purpose**: AI agent orchestration
- **Features**:
  - ReAct agent pattern
  - Tool integration (Tavily Search)
  - Multi-provider support (Groq, OpenAI)

## Data Flow

1. **User Input** → Frontend receives user message
2. **API Request** → Frontend sends POST to `/chat` endpoint
3. **Validation** → Backend validates request (model, messages, etc.)
4. **Rate Limiting** → Check rate limits per IP
5. **Agent Service** → Service layer creates/invokes agent
6. **LLM Processing** → Agent processes with LangGraph
7. **Response** → Response sent back through layers
8. **Display** → Frontend displays response to user

## Configuration

Configuration is managed through:
- Environment variables (`.env` file)
- Pydantic Settings (`app/config.py`)
- Supports multiple environments (dev, prod, test)

## Security

- API key validation
- Input sanitization
- Rate limiting
- CORS configuration
- Security headers

## Performance

- LLM instance caching
- Response caching (TTL-based)
- Async request handling
- Connection pooling

## Monitoring

- Structured logging
- Health check endpoints
- Request/response logging
- Performance metrics


