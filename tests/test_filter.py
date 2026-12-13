from fastapi.testclient import TestClient

from app.main import app
from app.models import ItemStatus
from app.storage import storage

client = TestClient(app)


def test_filter_items_by_status_in_memory():
    storage.clear()

    first = client.post(
        "/items",
        json={"title": "Консультація по Git", "status": ItemStatus.new.value},
    )
    second = client.post(
        "/items",
        json={"title": "Перевірка PR", "status": ItemStatus.in_progress.value},
    )
    third = client.post(
        "/items",
        json={"title": "Здача ЛР4", "status": ItemStatus.done.value},
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert third.status_code == 201

    items = client.get("/items").json()
    filtered_done = [item for item in items if item["status"] == "done"]
    filtered_title = [item for item in items if "Git" in item["title"]]

    assert len(filtered_done) == 1
    assert filtered_done[0]["title"] == "Здача ЛР4"
    assert len(filtered_title) == 1
    assert filtered_title[0]["id"] == first.json()["id"]
