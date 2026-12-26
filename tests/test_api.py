from fastapi.testclient import TestClient

from thought_museum.api import (
    AuthenticatedUser,
    AuthenticationError,
    create_app,
)
from thought_museum.core import JsonThoughtStorage, StorageError


class FakeAuthVerifier:
    def verify(self, access_token):
        if access_token != "valid":
            raise AuthenticationError("Invalid or expired access token.")
        return AuthenticatedUser(id="user-1", access_token=access_token)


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


def test_api_requires_and_accepts_bearer_auth(tmp_path):
    app = create_app(
        tmp_path / "thoughts.json",
        auth_verifier=FakeAuthVerifier(),
    )

    with TestClient(app) as client:
        unauthorized = client.post(
            "/thoughts",
            json={"title": "Title", "content": "Content"},
        )
        assert unauthorized.status_code == 401

        invalid = client.post(
            "/thoughts",
            headers={"Authorization": "Bearer invalid"},
            json={"title": "Title", "content": "Content"},
        )
        assert invalid.status_code == 401

        authorized = client.post(
            "/thoughts",
            headers={"Authorization": "Bearer valid"},
            json={"title": "Title", "content": "Content"},
        )
        assert authorized.status_code == 201


def test_api_reports_storage_errors_consistently(monkeypatch, tmp_path):
    def fail_save(self, path=None, user_id=None):
        raise StorageError("Disk is unavailable.")

    monkeypatch.setattr(JsonThoughtStorage, "save", fail_save)
    app = create_app(tmp_path / "thoughts.json")

    with TestClient(app) as client:
        response = client.post(
            "/thoughts",
            json={"title": "Title", "content": "Content"},
        )

    assert response.status_code == 503
    assert response.json() == {"detail": "Disk is unavailable."}
