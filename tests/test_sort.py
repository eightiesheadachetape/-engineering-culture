from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_sort_items_by_id_and_title():
    storage.clear()

    r1 = client.post("/items", json={"title": "Тема В"})
    r2 = client.post("/items", json={"title": "Тема А"})
    r3 = client.post("/items", json={"title": "Тема Б"})

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r3.status_code == 201

    items = client.get("/items").json()
    by_id_desc = sorted(items, key=lambda x: x["id"], reverse=True)
    by_title_asc = sorted(items, key=lambda x: x["title"])

    assert [x["id"] for x in by_id_desc] == [
        r3.json()["id"],
        r2.json()["id"],
        r1.json()["id"],
    ]
    assert [x["title"] for x in by_title_asc] == ["Тема А", "Тема Б", "Тема В"]
