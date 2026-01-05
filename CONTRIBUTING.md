# Contributing Guide

Thank you for your interest in contributing to the AgentFlow project!

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/agentflow.git`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
5. Install dependencies: `pip install -r requirements.txt`
6. Install development dependencies: `pip install pytest pytest-cov black flake8 isort mypy pre-commit`
7. Set up pre-commit hooks: `pre-commit install`

## Development Workflow

1. Create a new branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Run tests: `pytest`
4. Check code quality: `black .`, `flake8 app/`, `mypy app/`
5. Commit your changes: `git commit -m "Add feature: description"`
6. Push to your fork: `git push origin feature/your-feature-name`
7. Create a Pull Request

## Code Style

- Follow PEP 8 style guide
- Use Black for formatting (line length: 100)
- Use type hints for all functions
- Add docstrings to all public functions/classes
- Maximum line length: 100 characters

## Testing

- Write tests for all new features
- Aim for >80% code coverage
- Run tests before committing: `pytest tests/ -v --cov=app`

## Commit Messages

Use clear, descriptive commit messages:
- `feat: Add conversation history feature`
- `fix: Fix rate limiting bug`
- `docs: Update API documentation`
- `refactor: Improve agent service structure`

## Pull Request Process

1. Ensure all tests pass
2. Update documentation if needed
3. Add description of changes
4. Reference any related issues
5. Request review from maintainers

## Questions?

Feel free to open an issue for questions or discussions!


