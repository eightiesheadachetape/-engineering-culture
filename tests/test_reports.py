from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.reports import EXPORT_DIR
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_endpoint_returns_csv_with_created_item():
    storage.clear()
    created = client.post("/items", json={"title": "Звітний запис"}).json()

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert created["title"] in response.text


def test_export_rejects_path_traversal(tmp_path: Path):
    storage.clear()
    client.post("/items", json={"title": "Безпечний запис"})
    escaped_target = tmp_path / "escaped.csv"
    traversal_name = Path("../" * 8 + escaped_target.relative_to(escaped_target.anchor).as_posix())

    response = client.get("/reports/export.csv", params={"filename": str(traversal_name)})

    assert response.status_code in (400, 422)
    assert not escaped_target.exists()
    assert not (EXPORT_DIR.resolve().parent / "escaped.csv").exists()