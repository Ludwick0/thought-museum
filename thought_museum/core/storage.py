import datetime
import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Protocol

from .note import Note, parse_timestamp


DEFAULT_STORAGE_PATH = "thoughts.json"


class StorageError(Exception):
    """Raised when thoughts cannot be safely loaded or saved."""


class ThoughtStorage(Protocol):
    def load(self, user_id: str | None = None) -> None: ...

    def save(self, user_id: str | None = None) -> None: ...

    def list(self, user_id: str | None = None) -> list[dict]: ...

    def create(
        self,
        title: str,
        content: str,
        created_at: datetime.datetime,
        edited_at: datetime.datetime,
        user_id: str | None = None,
    ) -> dict: ...

    def update(
        self,
        thought_id: int,
        title: str,
        content: str,
        edited_at: datetime.datetime,
        user_id: str | None = None,
    ) -> dict | None: ...

    def delete(
        self,
        thought_id: int,
        user_id: str | None = None,
    ) -> bool: ...


class JsonThoughtStorage:
    def __init__(self, path=DEFAULT_STORAGE_PATH):
        self.path = Path(path)
        self.thoughts: dict[int, Note] = {}
        self.next_id = 1
        self._lock = threading.RLock()

    def load(self, path=None, user_id: str | None = None) -> None:
        source = Path(path) if path is not None else self.path
        self.path = source

        try:
            with source.open("r", encoding="utf-8") as file:
                records = json.load(file)
        except FileNotFoundError:
            with self._lock:
                self.thoughts = {}
                self.next_id = 1
            return
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise StorageError(
                f"Could not load thoughts from '{source}': malformed JSON."
            ) from error
        except OSError as error:
            raise StorageError(
                f"Could not load thoughts from '{source}': {error}"
            ) from error

        loaded_thoughts = {}
        next_id = 1

        try:
            if not isinstance(records, list):
                raise ValueError("The JSON document must contain a list.")

            for record in records:
                if not isinstance(record, dict):
                    raise ValueError("Every thought record must be an object.")

                required_fields = {"id", "title", "content", "created_at"}
                optional_fields = {"edited_at"}
                fields = set(record)
                if not required_fields.issubset(fields) or not fields.issubset(
                    required_fields | optional_fields
                ):
                    raise ValueError("A thought record has invalid fields.")

                thought_id = record["id"]
                title = record["title"]
                content = record["content"]
                created_at = record["created_at"]
                edited_at = record.get("edited_at", created_at)

                if isinstance(thought_id, bool) or not isinstance(thought_id, int):
                    raise ValueError("Thought IDs must be integers.")
                if thought_id < 1:
                    raise ValueError("Thought IDs must be positive.")
                if thought_id in loaded_thoughts:
                    raise ValueError("Thought IDs must be unique.")

                self._validate_text(title, content)
                if not isinstance(created_at, str):
                    raise ValueError("Creation timestamps must be strings.")
                if not isinstance(edited_at, str):
                    raise ValueError("Edit timestamps must be strings.")

                created_at_value = parse_timestamp(created_at)
                edited_at_value = parse_timestamp(edited_at)
                if edited_at_value < created_at_value:
                    raise ValueError(
                        "Edit timestamp cannot precede creation timestamp."
                    )
                loaded_thoughts[thought_id] = Note(
                    thought_id,
                    title,
                    content,
                    created_at_value,
                    edited_at_value,
                )
                next_id = max(next_id, thought_id + 1)
        except (TypeError, ValueError) as error:
            raise StorageError(
                f"Could not load thoughts from '{source}': {error}"
            ) from error

        with self._lock:
            self.thoughts = loaded_thoughts
            self.next_id = next_id

    def save(self, path=None, user_id: str | None = None) -> None:
        target = Path(path) if path is not None else self.path
        self.path = target
        temporary_path = None

        with self._lock:
            records = [thought.to_dict() for thought in self.thoughts.values()]

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=target.parent,
                prefix=f".{target.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                json.dump(
                    records,
                    temporary_file,
                    ensure_ascii=False,
                    indent=2,
                )
                temporary_file.write("\n")
                temporary_file.flush()
                os.fsync(temporary_file.fileno())

            os.replace(temporary_path, target)
        except OSError as error:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
            raise StorageError(
                f"Could not save thoughts to '{target}': {error}"
            ) from error

    def list(self, user_id: str | None = None) -> list[dict]:
        with self._lock:
            return [
                thought.to_dict()
                for thought in sorted(
                    self.thoughts.values(),
                    key=lambda item: item.id,
                )
            ]

    def create(
        self,
        title: str,
        content: str,
        created_at: datetime.datetime,
        edited_at: datetime.datetime,
        user_id: str | None = None,
    ) -> dict:
        with self._lock:
            thought = Note(
                self.next_id,
                title,
                content,
                created_at,
                edited_at,
            )
            self.thoughts[self.next_id] = thought
            self.next_id += 1
            return thought.to_dict()

    def update(
        self,
        thought_id: int,
        title: str,
        content: str,
        edited_at: datetime.datetime,
        user_id: str | None = None,
    ) -> dict | None:
        with self._lock:
            thought = self.thoughts.get(thought_id)
            if thought is None:
                return None
            thought.title = title
            thought.content = content
            thought.edited_at = edited_at
            return thought.to_dict()

    def delete(
        self,
        thought_id: int,
        user_id: str | None = None,
    ) -> bool:
        with self._lock:
            if thought_id not in self.thoughts:
                return False
            del self.thoughts[thought_id]
            self._renumber_thoughts()
            return True

    def _renumber_thoughts(self) -> None:
        renumbered = {}
        for new_id, thought in enumerate(
            sorted(self.thoughts.values(), key=lambda item: item.id),
            start=1,
        ):
            thought.id = new_id
            renumbered[new_id] = thought
        self.thoughts = renumbered
        self.next_id = len(renumbered) + 1

    @staticmethod
    def _validate_text(title: str, content: str) -> None:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title cannot be blank.")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Content cannot be blank.")
