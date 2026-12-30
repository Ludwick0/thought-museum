import datetime

import httpx

from .storage import StorageError


class SupabaseThoughtStorage:
    def __init__(
        self,
        supabase_url: str,
        supabase_key: str,
        access_token: str,
    ):
        self._client = httpx.Client(
            base_url=supabase_url.rstrip("/"),
            headers={
                "apikey": supabase_key,
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            timeout=10.0,
        )

    def load(self, user_id: str | None = None) -> None:
        return None

    def save(self, user_id: str | None = None) -> None:
        return None

    def list(self, user_id: str | None = None) -> list[dict]:
        self._require_user(user_id)
        response = self._request(
            "GET",
            "/rest/v1/thoughts",
            params={
                "select": "*",
                "user_id": f"eq.{user_id}",
                "order": "id.asc",
            },
        )
        records = self._json(response)
        if not isinstance(records, list):
            raise StorageError("Supabase returned an invalid thought list.")
        return records

    def create(
        self,
        title: str,
        content: str,
        created_at: datetime.datetime,
        edited_at: datetime.datetime,
        user_id: str | None = None,
    ) -> dict:
        self._require_user(user_id)
        response = self._request(
            "POST",
            "/rest/v1/thoughts",
            json={
                "user_id": user_id,
                "title": title,
                "content": content,
                "created_at": created_at.isoformat(),
                "edited_at": edited_at.isoformat(),
            },
            headers={"Prefer": "return=representation"},
        )
        records = self._json(response)
        if not isinstance(records, list) or len(records) != 1:
            raise StorageError("Supabase returned an invalid created thought.")
        return records[0]

    def update(
        self,
        thought_id: int,
        title: str,
        content: str,
        edited_at: datetime.datetime,
        user_id: str | None = None,
    ) -> dict | None:
        self._require_user(user_id)
        response = self._request(
            "PATCH",
            "/rest/v1/thoughts",
            params={
                "id": f"eq.{thought_id}",
                "user_id": f"eq.{user_id}",
            },
            json={
                "title": title,
                "content": content,
                "edited_at": edited_at.isoformat(),
            },
            headers={"Prefer": "return=representation"},
        )
        records = self._json(response)
        if not records:
            return None
        if not isinstance(records, list) or len(records) != 1:
            raise StorageError("Supabase returned an invalid updated thought.")
        return records[0]

    def delete(
        self,
        thought_id: int,
        user_id: str | None = None,
    ) -> bool:
        self._require_user(user_id)
        response = self._request(
            "DELETE",
            "/rest/v1/thoughts",
            params={
                "id": f"eq.{thought_id}",
                "user_id": f"eq.{user_id}",
            },
            headers={"Prefer": "return=representation"},
        )
        records = self._json(response)
        if not isinstance(records, list):
            raise StorageError("Supabase returned an invalid delete response.")
        return bool(records)

    def close(self) -> None:
        self._client.close()

    def _request(self, method: str, url: str, **kwargs) -> httpx.Response:
        try:
            response = self._client.request(method, url, **kwargs)
            response.raise_for_status()
            return response
        except httpx.HTTPStatusError as error:
            if error.response.status_code == 404:
                raise StorageError(
                    "Could not find the Supabase 'thoughts' table. "
                    "Apply supabase/migrations/20261226120000_create_thoughts.sql "
                    "to this project."
                ) from error
            raise StorageError(
                f"Could not communicate with Supabase: {error}"
            ) from error
        except httpx.HTTPError as error:
            raise StorageError(
                f"Could not communicate with Supabase: {error}"
            ) from error

    @staticmethod
    def _json(response: httpx.Response):
        try:
            return response.json()
        except ValueError as error:
            raise StorageError(
                "Supabase returned an invalid JSON response."
            ) from error

    @staticmethod
    def _require_user(user_id: str | None) -> None:
        if not user_id:
            raise ValueError("A user ID is required for Supabase storage.")
