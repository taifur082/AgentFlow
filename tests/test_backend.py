"""Tests for backend API."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "environment" in data


def test_readiness_endpoint():
    """Test readiness endpoint."""
    response = client.get("/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert "ready" in data
    assert "checks" in data


def test_liveness_endpoint():
    """Test liveness endpoint."""
    response = client.get("/health/live")
    assert response.status_code == 200
    data = response.json()
    assert "alive" in data
    assert data["alive"] is True


def test_chat_endpoint_validation():
    """Test chat endpoint validation."""
    # Missing required fields
    response = client.post("/chat", json={})
    assert response.status_code == 422  # Validation error

    # Invalid provider
    response = client.post(
        "/chat",
        json={
            "model_name": "gpt-4o-mini",
            "model_provider": "InvalidProvider",
            "messages": ["test"],
            "allow_search": False,
        },
    )
    assert response.status_code == 422


def test_chat_endpoint_invalid_model():
    """Test chat endpoint with invalid model."""
    response = client.post(
        "/chat",
        json={
            "model_name": "invalid-model",
            "model_provider": "Groq",
            "messages": ["test"],
            "allow_search": False,
        },
    )
    # Should return validation error
    assert response.status_code in [400, 422]


