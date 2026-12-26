from dataclasses import dataclass
from typing import Protocol

import httpx


class AuthenticationError(Exception):
    def __init__(self, detail: str, status_code: int = 401):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


@dataclass(frozen=True)
class AuthenticatedUser:
    id: str
    access_token: str


class AuthVerifier(Protocol):
    def verify(self, access_token: str) -> AuthenticatedUser: ...


class SupabaseAuthVerifier:
    def __init__(self, supabase_url: str, supabase_key: str):
        self._client = httpx.Client(
            base_url=supabase_url.rstrip("/"),
            headers={
                "apikey": supabase_key,
                "Authorization": f"Bearer {supabase_key}",
            },
            timeout=10.0,
        )

    def verify(self, access_token: str) -> AuthenticatedUser:
        try:
            response = self._client.get(
                "/auth/v1/user",
                headers={"Authorization": f"Bearer {access_token}"},
            )
        except httpx.HTTPError as error:
            raise AuthenticationError(
                "Authentication service is unavailable.",
                status_code=503,
            ) from error

        if response.status_code in (401, 403):
            raise AuthenticationError("Invalid or expired access token.")
        if response.status_code >= 500:
            raise AuthenticationError(
                "Authentication service is unavailable.",
                status_code=503,
            )
        if response.status_code != 200:
            raise AuthenticationError(
                "Authentication service returned an unexpected response.",
                status_code=502,
            )

        try:
            user_id = response.json()["id"]
        except (KeyError, TypeError, ValueError) as error:
            raise AuthenticationError(
                "Authentication service returned an invalid response.",
                status_code=502,
            ) from error

        if not isinstance(user_id, str) or not user_id:
            raise AuthenticationError(
                "Authentication service returned an invalid response.",
                status_code=502,
            )

        return AuthenticatedUser(id=user_id, access_token=access_token)

    def close(self) -> None:
        self._client.close()
