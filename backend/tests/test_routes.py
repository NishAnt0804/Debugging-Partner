"""
Integration tests for API routes.
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch, MagicMock
from bson import ObjectId
from datetime import datetime, timezone

from app.main import app


@pytest_asyncio.fixture
async def client():
    """Create test client with mocked database."""
    with patch("app.routes.Database") as mock_db:
        mock_collection = MagicMock()
        # Make async methods actually async
        mock_result = MagicMock()
        mock_result.inserted_id = ObjectId()
        mock_collection.insert_one = AsyncMock(return_value=mock_result)
        mock_collection.find_one = AsyncMock(return_value=None)
        mock_collection.delete_one = AsyncMock()

        mock_db.get_collection.return_value = mock_collection

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            ac._mock_collection = mock_collection
            yield ac


@pytest.mark.asyncio
async def test_debug_python_name_error(client):
    """Test debugging a Python NameError."""
    response = await client.post("/api/debug", json={
        "code": "print(x)",
        "error_message": "NameError: name 'x' is not defined",
        "language": "python",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["error_type"] == "NameError"
    assert data["language"] == "python"
    assert "x" in data["explanation"]
    assert len(data["suggestions"]) > 0
    assert data["fixed_code"] != ""
    assert data["confidence"] > 0


@pytest.mark.asyncio
async def test_debug_javascript_type_error(client):
    """Test debugging a JavaScript TypeError."""
    response = await client.post("/api/debug", json={
        "code": "const x = undefined;\nconsole.log(x.name);",
        "error_message": "TypeError: Cannot read properties of undefined",
        "language": "javascript",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["error_type"] == "TypeError"
    assert data["language"] == "javascript"


@pytest.mark.asyncio
async def test_debug_java_null_pointer(client):
    """Test debugging a Java NullPointerException."""
    response = await client.post("/api/debug", json={
        "code": "String s = null;\ns.length();",
        "error_message": "NullPointerException",
        "language": "java",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["error_type"] == "NullPointerException"


@pytest.mark.asyncio
async def test_debug_empty_code_rejected(client):
    """Test that empty code is rejected."""
    response = await client.post("/api/debug", json={
        "code": "",
        "error_message": "SomeError",
        "language": "python",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_debug_empty_error_rejected(client):
    """Test that empty error message is rejected."""
    response = await client.post("/api/debug", json={
        "code": "print('hello')",
        "error_message": "",
        "language": "python",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_debug_invalid_language_rejected(client):
    """Test that an unsupported language is rejected."""
    response = await client.post("/api/debug", json={
        "code": "code",
        "error_message": "error",
        "language": "brainfuck",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_history(client):
    """Test retrieving debug history."""
    mock_doc = {
        "_id": ObjectId(),
        "language": "python",
        "error_type": "NameError",
        "error_message": "NameError: name 'x' is not defined",
        "created_at": datetime.now(timezone.utc),
    }

    # find() returns a synchronous cursor, so use MagicMock for chaining
    mock_cursor = MagicMock()
    mock_cursor.sort.return_value = mock_cursor
    mock_cursor.skip.return_value = mock_cursor
    mock_cursor.limit.return_value = mock_cursor

    # But iteration is async
    async def async_iter():
        yield mock_doc

    mock_cursor.__aiter__ = lambda self: async_iter()

    client._mock_collection.find.return_value = mock_cursor

    response = await client.get("/api/history")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_get_session_not_found(client):
    """Test retrieving a non-existent session."""
    client._mock_collection.find_one.return_value = None
    session_id = str(ObjectId())

    response = await client.get(f"/api/history/{session_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_session_invalid_id(client):
    """Test retrieving with invalid session ID format."""
    response = await client.get("/api/history/invalid-id")
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_delete_session_not_found(client):
    """Test deleting a non-existent session."""
    mock_result = MagicMock()
    mock_result.deleted_count = 0
    client._mock_collection.delete_one.return_value = mock_result

    session_id = str(ObjectId())
    response = await client.delete(f"/api/history/{session_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_session_invalid_id(client):
    """Test deleting with invalid session ID format."""
    response = await client.delete("/api/history/invalid-id")
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_health_check():
    """Test health check endpoint."""
    with patch("app.main.Database") as mock_db:
        mock_client = AsyncMock()
        mock_db.client = mock_client

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            response = await ac.get("/api/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert data["version"] == "1.0.0"
