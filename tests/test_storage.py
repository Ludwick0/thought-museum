import datetime
from concurrent.futures import ThreadPoolExecutor

import pytest

from thought_museum.core import (
    JsonThoughtStorage,
    Note,
    StorageError,
    ThoughtService,
    parse_timestamp,
)


def test_concurrent_creates_assign_unique_ids():
    storage = JsonThoughtStorage()
    service = ThoughtService(storage)

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [
            executor.submit(service.create_thought, f"Title {i}", f"Body {i}")
            for i in range(50)
        ]
        created = [future.result() for future in futures]

    assert sorted(thought["id"] for thought in created) == list(range(1, 51))
    assert storage.next_id == 51


def test_delete_renumbers_non_contiguous_ids(tmp_path):
    storage = JsonThoughtStorage(tmp_path / "thoughts.json")
    storage.thoughts = {
        1: Note(
            1,
            "First",
            "One",
        ),
        3: Note(
            3,
            "Third",
            "Three",
        ),
        7: Note(
            7,
            "Seventh",
            "Seven",
        ),
    }
    storage.next_id = 8

    assert storage.delete(3)

    assert [thought["id"] for thought in storage.list()] == [1, 2]
    assert [thought["title"] for thought in storage.list()] == [
        "First",
        "Seventh",
    ]
    assert storage.next_id == 3


def test_parse_timestamp_normalizes_utc():
    timestamp = parse_timestamp("2020-01-01T12:30:00Z")

    assert timestamp == datetime.datetime(
        2020,
        1,
        1,
        12,
        30,
        tzinfo=datetime.UTC,
    )


def test_invalid_edit_timestamp_is_rejected(tmp_path):
    storage_path = tmp_path / "thoughts.json"
    storage_path.write_text(
        '[{"id":1,"title":"Title","content":"Content",'
        '"created_at":"2020-01-02T00:00:00Z",'
        '"edited_at":"2020-01-01T00:00:00Z"}]',
        encoding="utf-8",
    )

    with pytest.raises(StorageError, match="precede"):
        JsonThoughtStorage(storage_path).load()
