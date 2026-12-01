import pytest
from fastapi.testclient import TestClient
from app import app, reset_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_todos():
    reset_db()
    yield
    reset_db()

def test_root_returns_html():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "<!DOCTYPE html>" in response.text
    assert "Todo App" in response.text

def test_create_todo():
    response = client.post("/todos/", json={"title": "Buy groceries", "description": "Milk and Eggs"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Buy groceries"
    assert data["description"] == "Milk and Eggs"
    assert data["completed"] is False

def test_list_todos():
    client.post("/todos/", json={"title": "Task 1"})
    client.post("/todos/", json={"title": "Task 2"})
    
    response = client.get("/todos/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"

def test_get_todo():
    response = client.post("/todos/", json={"title": "Read a book"})
    todo_id = response.json()["id"]

    response = client.get(f"/todos/{todo_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Read a book"

    response = client.get("/todos/999")
    assert response.status_code == 404

def test_update_todo():
    response = client.post("/todos/", json={"title": "Initial title", "completed": False})
    todo_id = response.json()["id"]

    response = client.put(f"/todos/{todo_id}", json={"title": "Updated title", "completed": True})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated title"
    assert data["completed"] is True

    response = client.put("/todos/999", json={"title": "Does not exist"})
    assert response.status_code == 404

def test_toggle_todo():
    response = client.post("/todos/", json={"title": "Toggle me", "completed": False})
    todo_id = response.json()["id"]

    # Toggle to True
    response = client.patch(f"/todos/{todo_id}/toggle")
    assert response.status_code == 200
    assert response.json()["completed"] is True

    # Toggle back to False
    response = client.patch(f"/todos/{todo_id}/toggle")
    assert response.status_code == 200
    assert response.json()["completed"] is False

    # Test POST method support for toggle
    response = client.post(f"/todos/{todo_id}/toggle")
    assert response.status_code == 200
    assert response.json()["completed"] is True

    # Toggle non-existent todo
    response = client.patch("/todos/999/toggle")
    assert response.status_code == 404

def test_delete_todo():
    response = client.post("/todos/", json={"title": "To be deleted"})
    todo_id = response.json()["id"]

    response = client.delete(f"/todos/{todo_id}")
    assert response.status_code == 204

    response = client.get(f"/todos/{todo_id}")
    assert response.status_code == 404

    response = client.delete("/todos/999")
    assert response.status_code == 404
