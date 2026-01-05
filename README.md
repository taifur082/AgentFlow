
# 🤖 AgentFlow

AgentFlow is a powerful AI agent chatbot platform that demonstrates the power of AI agents using LangGraph, Groq, OpenAI, and Tavily search integration. Users can interact with multi-provider AI agents via a modern UI built in Streamlit, and backend logic powered by FastAPI.

---

## 🚀 Features

### Core Features
- ⚡ **Multi-provider Support**: Choose between Groq (`llama-3.3-70b-versatile`, `mixtral-8x7b-32768`) and OpenAI (`gpt-4o-mini`) models.
- 🔎 **Optional Web Search**: Enable real-time search via the Tavily Search API.
- 🧠 **Custom AI Agent Personality**: Define your own system prompt to guide the chatbot's tone and behavior.
- 🌐 **FastAPI Backend**: Dynamically handles requests from the frontend UI and interfaces with LangGraph agents.
- 🎨 **Streamlit Frontend**: A clean, interactive UI for seamless conversations with AI agents.

### Enhanced Features
- 💬 **Conversation History**: Multi-turn conversations with persistent chat history
- ⚡ **Streaming Responses**: Real-time streaming of AI responses using Server-Sent Events
- 🎯 **Rate Limiting**: Built-in rate limiting to prevent abuse
- 📊 **Health Checks**: Comprehensive health and status monitoring endpoints
- 🔒 **Security**: Input validation, sanitization, and secure API key management
- 📝 **Logging**: Structured logging with request/response tracking
- 🚀 **Performance**: Response caching and LLM instance caching
- 🐳 **Docker Support**: Containerized deployment with Docker Compose
- ✅ **Testing**: Comprehensive test suite with pytest
- 🔧 **Code Quality**: Pre-commit hooks, linting, formatting, and type checking

---

## 🧰 Tech Stack Used

| Layer       | Technology                                                                 |
|-------------|-----------------------------------------------------------------------------|
| **Frontend**| `Streamlit` - for interactive UI                                            |
| **Backend** | `FastAPI` - for building RESTful API endpoints                              |
| **Agents**  | `LangGraph`, `LangChain` - for building multi-step AI agents               |
| **LLMs**    | `OpenAI GPT`, `Groq` - supports models like `llama-3`, `mixtral`, `gpt-4o`  |
| **Search**  | `Tavily API` - for real-time, web-augmented search                          |
| **Utilities** | `dotenv`, `requests`, `uvicorn`, `pydantic`, `pipenv`                    |

---

## 📁 Project Structure

```
.
├── app/                       # Backend application
│   ├── __init__.py
│   ├── main.py               # FastAPI application entry point
│   ├── config.py             # Configuration management
│   ├── models/               # Pydantic models
│   ├── routes/               # API routes
│   ├── services/             # Business logic
│   ├── utils/                # Utilities (cache, memory, tools)
│   ├── exceptions.py         # Custom exceptions
│   ├── validators.py         # Input validation
│   ├── logging_config.py     # Logging setup
│   ├── middleware.py         # FastAPI middleware
│   ├── security.py           # Security utilities
│   ├── health.py             # Health check logic
│   └── rate_limit.py         # Rate limiting
├── frontend/                 # Frontend application
│   └── frontend.py           # Streamlit UI
├── agents/                   # Agent modules (legacy)
├── tests/                    # Test suite
├── docs/                     # Documentation
├── .env.example              # Environment variables template
├── requirements.txt          # Python dependencies
├── docker-compose.yml        # Docker Compose configuration
├── Dockerfile.backend        # Backend Docker image
├── Dockerfile.frontend       # Frontend Docker image
└── README.md                 # Project documentation
```

---

## 📦 Requirements

See `requirements.txt` for the complete list of dependencies. Key dependencies include:

- `fastapi` - Web framework
- `streamlit` - Frontend UI
- `langchain` - LLM framework
- `langgraph` - Agent orchestration
- `langchain-groq` - Groq integration
- `langchain-openai` - OpenAI integration
- `pydantic` - Data validation
- `sse-starlette` - Server-Sent Events for streaming
- `pytest` - Testing framework

---

## 📘 Project Setup Guide

This guide provides step-by-step instructions to set up your project environment, including setting up a Python virtual environment using Pipenv, pip, or conda.

### 1. Setting Up a Python Virtual Environment

#### Using Pipenv
```bash
pip install pipenv
pipenv install
pipenv shell
```

---

#### Using `pip` and `venv`

```bash
python -m venv venv
# Activate the virtual environment:

# macOS/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate

# Then install dependencies
pip install -r requirements.txt
```

---

#### Using Conda

```bash
conda create --name myenv python=3.11
conda activate myenv
pip install -r requirements.txt
```

---

### 2. Environment Configuration

Create a `.env` file in the project root with your API keys:

```bash
GROQ_API_KEY=your_groq_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
ENVIRONMENT=development
```

See `.env.example` for all available configuration options.

### 3. Running the Application

#### Option A: Using Docker Compose (Recommended)

```bash
docker-compose up
```

This will start both backend and frontend services.

#### Option B: Manual Setup

**Start Backend:**
```bash
python -m app.main
# or
uvicorn app.main:app --host 127.0.0.1 --port 9999
```

✅ FastAPI will be hosted at: `http://127.0.0.1:9999`  
✅ Swagger UI available at: `http://127.0.0.1:9999/docs`  
✅ Health check: `http://127.0.0.1:9999/health`

**Start Frontend:**
```bash
streamlit run frontend/frontend.py
```

⚠️ **IMPORTANT:** Run the backend in a separate terminal window before launching the frontend.

---

## 📷 Screenshots

![Screenshot_1](1.png)
![Screenshot_2](2.png)


---

## 🙌 Credits

- [LangGraph](https://github.com/langchain-ai/langgraph)
- [LangChain](https://github.com/langchain-ai/langchain)
- [Groq](https://groq.com/)
- [OpenAI](https://openai.com/)
- [Tavily Search API](https://app.tavily.com/)

---

## 📄 License

This project is licensed under the MIT License.

---

## 🧪 Testing

Run the test suite:

```bash
pytest tests/ -v --cov=app
```

## 🔧 Development

### Code Quality

- **Formatting**: `black app/`
- **Linting**: `flake8 app/`
- **Type Checking**: `mypy app/`
- **Import Sorting**: `isort app/`

### Pre-commit Hooks

Install pre-commit hooks:

```bash
pre-commit install
```

## 📚 Documentation

- [Architecture Documentation](docs/ARCHITECTURE.md)
- [Contributing Guide](CONTRIBUTING.md)
- API Documentation: Available at `/docs` when running the backend

## 🐳 Docker Deployment

Build and run with Docker:

```bash
# Build images
docker-compose build

# Run services
docker-compose up -d

# View logs
docker-compose logs -f
```

## 🔐 Security

- API keys are validated on startup
- Input sanitization prevents injection attacks
- Rate limiting protects against abuse
- CORS configured for security
- All user inputs are validated and sanitized

## 📊 Monitoring

- Health check endpoint: `/health`
- Readiness check: `/health/ready`
- Liveness check: `/health/live`
- Structured logging with request/response tracking

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on contributing to this project.

## 📬 Contact

Created with ❤️ by [Chinmoy Mitra](https://github.com/Chinmoy17)  
Feel free to open issues or contribute!
