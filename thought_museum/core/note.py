import datetime


class Note:
    def __init__(
        self,
        id,
        title,
        content,
        created_at=None,
        edited_at=None,
    ):
        self.id = id
        self.title = title
        self.content = content
        self.created_at = (
            datetime.datetime.now() if created_at is None else created_at
        )
        self.edited_at = (
            self.created_at if edited_at is None else edited_at
        )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "edited_at": self.edited_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
