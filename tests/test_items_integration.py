from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_nonexistent_item_returns_404():
    storage.clear()

    response = client.get("/items/999999")
    assert response.status_code == 404


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})
    assert response.status_code == 422


def test_items_list_reflects_created_items():
    storage.clear()

    first = client.post("/items", json={"title": "Перший запис"})
    second = client.post("/items", json={"title": "Другий запис"})
    assert first.status_code == 201
    assert second.status_code == 201

    items = client.get("/items").json()
    titles = [item["title"] for item in items]
    assert titles == ["Перший запис", "Другий запис"]
