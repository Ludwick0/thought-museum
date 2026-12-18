from fastapi.testclient import TestClient

from thought_museum.api import create_app


def test_api_crud_and_persistence(tmp_path):
    app = create_app(tmp_path / "thoughts.json")

    with TestClient(app) as client:
        created = client.post(
            "/thoughts",
            json={"title": "Title", "content": "Content"},
        )
        assert created.status_code == 201
        assert created.json()["id"] == 1
        assert created.json()["created_at"] == created.json()["edited_at"]

        listed = client.get("/thoughts")
        assert listed.status_code == 200
        assert listed.json()[0]["title"] == "Title"

        viewed = client.get("/thoughts/1")
        assert viewed.status_code == 200
        assert viewed.json()["content"] == "Content"

        edited = client.put(
            "/thoughts/1",
            json={"title": "New title", "content": "New content"},
        )
        assert edited.status_code == 200
        assert edited.json()["title"] == "New title"
        assert edited.json()["created_at"] == created.json()["created_at"]

        deleted = client.delete("/thoughts/1")
        assert deleted.status_code == 204
        assert client.get("/thoughts").json() == []


def test_api_loads_existing_storage(tmp_path):
    storage_path = tmp_path / "thoughts.json"
    first_app = create_app(storage_path)

    with TestClient(first_app) as client:
        client.post(
            "/thoughts",
            json={"title": "Persisted", "content": "Saved"},
        )

    second_app = create_app(storage_path)
    with TestClient(second_app) as client:
        response = client.get("/thoughts")

    assert response.status_code == 200
    assert response.json()[0]["title"] == "Persisted"


def test_api_reports_validation_and_missing_records(tmp_path):
    app = create_app(tmp_path / "thoughts.json")

    with TestClient(app) as client:
        invalid = client.post(
            "/thoughts",
            json={"title": " ", "content": "Content"},
        )
        assert invalid.status_code == 422
        assert "Title cannot be blank" in invalid.json()["detail"]

        missing = client.get("/thoughts/99")
        assert missing.status_code == 404

        missing_edit = client.put(
            "/thoughts/99",
            json={"title": "Title", "content": "Content"},
        )
        assert missing_edit.status_code == 404

        missing_delete = client.delete("/thoughts/99")
        assert missing_delete.status_code == 404
