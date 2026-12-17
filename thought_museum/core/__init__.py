"""Core domain models and storage logic."""

from .manager import ThoughtManager
from .note import Note

__all__ = ["Note", "ThoughtManager"]
