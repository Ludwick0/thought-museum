import datetime

from .storage import ThoughtStorage


class ThoughtService:
    def __init__(self, storage: ThoughtStorage):
        self.storage = storage

    def load(self, user_id: str | None = None) -> None:
        self.storage.load(user_id=user_id)

    def save(self, user_id: str | None = None) -> None:
        self.storage.save(user_id=user_id)

    def create_thought(
        self,
        title: str,
        content: str,
        user_id: str | None = None,
    ) -> dict:
        self._validate_text(title, content)
        now = datetime.datetime.now(datetime.UTC)
        return self.storage.create(
            title,
            content,
            now,
            now,
            user_id=user_id,
        )

    def view_thought(
        self,
        thought_id: int,
        user_id: str | None = None,
    ) -> dict | None:
        for thought in self.storage.list(user_id=user_id):
            if thought["id"] == thought_id:
                return thought
        return None

    def edit_thought(
        self,
        thought_id: int,
        title: str,
        content: str,
        user_id: str | None = None,
    ) -> dict | None:
        self._validate_text(title, content)
        return self.storage.update(
            thought_id,
            title,
            content,
            datetime.datetime.now(datetime.UTC),
            user_id=user_id,
        )

    def delete_thought(
        self,
        thought_id: int,
        user_id: str | None = None,
    ) -> bool:
        return self.storage.delete(thought_id, user_id=user_id)

    def list_thoughts(self, user_id: str | None = None) -> list[dict]:
        return self.storage.list(user_id=user_id)

    @staticmethod
    def _validate_text(title: str, content: str) -> None:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title cannot be blank.")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Content cannot be blank.")
