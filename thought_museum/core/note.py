import datetime


def parse_timestamp(value):
    if isinstance(value, datetime.datetime):
        parsed = value
    elif isinstance(value, str):
        normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
        parsed = datetime.datetime.fromisoformat(normalized)
    else:
        raise ValueError("Timestamp must be a datetime or ISO-8601 string.")

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=datetime.UTC)
    return parsed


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
            datetime.datetime.now(datetime.UTC)
            if created_at is None
            else parse_timestamp(created_at)
        )
        self.edited_at = (
            self.created_at
            if edited_at is None
            else parse_timestamp(edited_at)
        )

        if self.edited_at < self.created_at:
            raise ValueError("Edit timestamp cannot precede creation timestamp.")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "created_at": self.created_at.isoformat(),
            "edited_at": self.edited_at.isoformat(),
        }
