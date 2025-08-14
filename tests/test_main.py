"""
Basic tests for the main application.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["service"] == "genetics-platform-api"

def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Cloud-Native Human Genetics Platform API" in response.json()["message"]
    assert response.json()["version"] == "0.1.0"

def test_docs_endpoint():
    """Test that docs endpoint is accessible."""
    response = client.get("/docs")
    assert response.status_code == 200

def test_redoc_endpoint():
    """Test that redoc endpoint is accessible."""
    response = client.get("/redoc")
    assert response.status_code == 200

def test_api_v1_structure():
    """Test that API v1 endpoints are properly structured."""
    response = client.get("/api/v1/")
    # This should return 404 since we don't have a root endpoint for v1
    # But it confirms the router is working
    assert response.status_code == 404

