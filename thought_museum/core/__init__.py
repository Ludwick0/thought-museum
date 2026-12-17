"""Core domain models and storage logic."""

from .manager import DEFAULT_STORAGE_PATH, StorageError, ThoughtManager
from .note import Note

__all__ = [
    "DEFAULT_STORAGE_PATH",
    "Note",
    "StorageError",
    "ThoughtManager",
]
