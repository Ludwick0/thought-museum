import datetime
import json
import os
import tempfile
from pathlib import Path

from .note import Note


DEFAULT_STORAGE_PATH = "thoughts.json"


class StorageError(Exception):
    """Raised when thoughts cannot be safely loaded or saved."""


class ThoughtManager:
    def __init__(self):
        self.thoughts = {}
        self.next_id = 1

    @staticmethod
    def _validate_text(title, content):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title cannot be blank.")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Content cannot be blank.")

    def create_thought(self, title, content):
        self._validate_text(title, content)
        thought = Note(self.next_id, title, content)
        self.thoughts[self.next_id] = thought
        self.next_id += 1
        return thought.to_dict()

    def view_thought(self, thought_id):
        thought = self.thoughts.get(thought_id)
        if thought:
            return thought.to_dict()
        return None

    def edit_thought(self, thought_id, title, content):
        thought = self.thoughts.get(thought_id)
        if thought is None:
            return None

        self._validate_text(title, content)
        thought.title = title
        thought.content = content
        thought.edited_at = datetime.datetime.now()
        return thought.to_dict()

    def delete_thought(self, thought_id):
        if thought_id in self.thoughts:
            del self.thoughts[thought_id]
            self._renumber_thoughts()
            return True
        return False

    def _renumber_thoughts(self):
        renumbered = {}

        for new_id, thought in enumerate(
            sorted(self.thoughts.values(), key=lambda item: item.id),
            start=1,
        ):
            thought.id = new_id
            renumbered[new_id] = thought

        self.thoughts = renumbered
        self.next_id = len(renumbered) + 1

    def list_thoughts(self):
        return [thought.to_dict() for thought in self.thoughts.values()]

    def save_thoughts(self, filename):
        target = Path(filename)
        temporary_path = None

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
                    [thought.to_dict() for thought in self.thoughts.values()],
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
            raise StorageError(f"Could not save thoughts to '{target}': {error}") from error

    def load_thoughts(self, filename):
        source = Path(filename)

        try:
            with source.open("r", encoding="utf-8") as file:
                records = json.load(file)
        except FileNotFoundError:
            self._replace_store({}, 1)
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

                created_at_value = datetime.datetime.fromisoformat(created_at)
                edited_at_value = datetime.datetime.fromisoformat(edited_at)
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

        self._replace_store(loaded_thoughts, next_id)

    def _replace_store(self, thoughts, next_id):
        self.thoughts = thoughts
        self.next_id = next_id
