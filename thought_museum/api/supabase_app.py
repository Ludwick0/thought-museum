import os

from .app import create_supabase_app


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} must be configured.")
    return value


app = create_supabase_app(
    _required("SUPABASE_URL"),
    _required("SUPABASE_ANON_KEY"),
)
