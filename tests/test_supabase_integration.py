import datetime
import os

import httpx
import pytest

from thought_museum.api import SupabaseAuthVerifier
from thought_museum.core import SupabaseThoughtStorage


pytestmark = pytest.mark.integration


def _require_env(name):
    value = os.getenv(name)
    if not value:
        pytest.skip(f"Set {name} (or add it to .env) to run the Supabase integration test.")
    return value


def _sign_in(supabase_url, supabase_key, email, password, user_label):
    with httpx.Client(
        base_url=supabase_url.rstrip("/"),
        headers={"apikey": supabase_key},
        timeout=10.0,
    ) as client:
        response = client.post(
            "/auth/v1/token",
            params={"grant_type": "password"},
            json={"email": email, "password": password},
        )
        if not response.is_success:
            try:
                details = response.json()
            except ValueError:
                details = {"message": response.text}
            message = (
                details.get("msg")
                or details.get("error_description")
                or details.get("message")
                or str(details)
            )
            pytest.fail(
                f"Supabase sign-in failed for {user_label}: "
                f"{response.status_code} {message}. "
                "Check the test user's email, password, confirmation status, "
                "and whether email/password authentication is enabled."
            )
        payload = response.json()
        return payload["access_token"], payload["user"]["id"]


def test_supabase_rls_isolates_users():
    supabase_url = _require_env("SUPABASE_URL")
    supabase_key = _require_env("SUPABASE_ANON_KEY")
    user_a_email = _require_env("SUPABASE_TEST_USER_A_EMAIL")
    user_a_password = _require_env("SUPABASE_TEST_USER_A_PASSWORD")
    user_b_email = _require_env("SUPABASE_TEST_USER_B_EMAIL")
    user_b_password = _require_env("SUPABASE_TEST_USER_B_PASSWORD")

    token_a, user_a = _sign_in(
        supabase_url,
        supabase_key,
        user_a_email,
        user_a_password,
        "test user A",
    )
    token_b, user_b = _sign_in(
        supabase_url,
        supabase_key,
        user_b_email,
        user_b_password,
        "test user B",
    )
    verifier = SupabaseAuthVerifier(supabase_url, supabase_key)
    try:
        assert verifier.verify(token_a).id == user_a
        assert verifier.verify(token_b).id == user_b
    finally:
        verifier.close()
    storage_a = SupabaseThoughtStorage(
        supabase_url,
        supabase_key,
        token_a,
    )
    storage_b = SupabaseThoughtStorage(
        supabase_url,
        supabase_key,
        token_b,
    )

    created = None
    try:
        created = storage_a.create(
            "User A thought",
            "Private content",
            datetime.datetime.now(datetime.UTC),
            datetime.datetime.now(datetime.UTC),
            user_id=user_a,
        )

        assert created["id"] not in [
            thought["id"] for thought in storage_b.list(user_id=user_b)
        ]
        assert (
            storage_b.update(
                created["id"],
                "Changed",
                "Changed",
                datetime.datetime.now(datetime.UTC),
                user_id=user_b,
            )
            is None
        )
        assert storage_b.delete(created["id"], user_id=user_b) is False
        assert created["id"] in [
            thought["id"] for thought in storage_a.list(user_id=user_a)
        ]
    finally:
        if created is not None:
            storage_a.delete(created["id"], user_id=user_a)
        storage_a.close()
        storage_b.close()
