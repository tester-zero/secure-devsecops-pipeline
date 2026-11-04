"""Unit tests for the SecureCloud Flask REST API."""

import json
import os
import sys
from pathlib import Path
import pytest

# Ensure app package is importable from repository root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.app import create_app, validate_environment


@pytest.fixture
def app():
    """Create and configure a Flask app instance for testing."""
    app_instance = create_app({
        "TESTING": True,
        "APP_NAME": "SecureCloud",
        "APP_VERSION": "1.0.0",
        "APP_ENV": "testing",
    })
    return app_instance


@pytest.fixture
def client(app):
    """Create a test client for the Flask app."""
    return app.test_client()


def test_root_endpoint_status_code(client):
    """Test that GET / returns HTTP 200."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.is_json


def test_root_endpoint_payload_structure(client):
    """Test that GET / returns the expected JSON fields."""
    response = client.get("/")
    data = response.get_json()
    assert "application" in data
    assert "description" in data
    assert "version" in data
    assert "status" in data
    assert data["application"] == "SecureCloud"
    assert data["status"] == "running"
    assert data["version"] == "1.0.0"


def test_health_endpoint_status_code(client):
    """Test that GET /health returns HTTP 200."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.is_json


def test_health_endpoint_payload(client):
    """Test that GET /health returns status 'healthy' and application 'SecureCloud'."""
    response = client.get("/health")
    data = response.get_json()
    expected = {
        "status": "healthy",
        "application": "SecureCloud",
    }
    assert data == expected


def test_version_endpoint_status_code(client):
    """Test that GET /version returns HTTP 200."""
    response = client.get("/version")
    assert response.status_code == 200
    assert response.is_json


def test_version_endpoint_payload(client):
    """Test that GET /version returns expected version and environment info."""
    response = client.get("/version")
    data = response.get_json()
    assert data["application"] == "SecureCloud"
    assert data["version"] == "1.0.0"
    assert data["environment"] == "testing"


def test_version_configurable_via_environment(monkeypatch):
    """Test that version and environment are configurable via environment variables."""
    monkeypatch.setenv("APP_VERSION", "2.5.0")
    monkeypatch.setenv("APP_ENV", "production")
    custom_app = create_app({"TESTING": True})
    custom_client = custom_app.test_client()

    response = custom_client.get("/version")
    assert response.status_code == 200
    data = response.get_json()
    assert data["version"] == "2.5.0"
    assert data["environment"] == "production"


def test_unknown_endpoint_returns_404(client):
    """Test that unknown endpoints return HTTP 404."""
    response = client.get("/nonexistent-endpoint")
    assert response.status_code == 404
    assert response.is_json


def test_404_error_response_structure(client):
    """Test that 404 error responses follow the consistent JSON schema."""
    response = client.get("/api/unknown/path")
    assert response.status_code == 404
    data = response.get_json()
    assert "error" in data
    assert "message" in data
    assert data["error"] == "Not Found"
    assert "not found" in data["message"].lower()


def test_500_error_response_structure():
    """Test that 500 error responses return consistent JSON without leaking stack traces."""
    app_instance = create_app({"TESTING": True, "PROPAGATE_EXCEPTIONS": False})

    # Add a route that triggers an unhandled exception
    @app_instance.route("/test-error")
    def trigger_error():
        raise RuntimeError("Simulated internal error")

    test_client = app_instance.test_client()
    response = test_client.get("/test-error")
    assert response.status_code == 500
    assert response.is_json
    data = response.get_json()
    assert data["error"] == "Internal Server Error"
    assert "unexpected error" in data["message"].lower()
    # Ensure sensitive error details or traceback are not exposed
    assert "Simulated internal error" not in json.dumps(data)


def test_validate_environment():
    """Test environment name validation and fallback."""
    assert validate_environment("production") == "production"
    assert validate_environment("development") == "development"
    assert validate_environment("staging") == "staging"
    assert validate_environment("testing") == "testing"
    assert validate_environment("PRODUCTION") == "production"
    assert validate_environment("invalid_env") == "development"
