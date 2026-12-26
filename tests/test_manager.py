import datetime
import json

import pytest

from thought_museum.core import StorageError, ThoughtManager


def test_create_returns_id_and_expected_fields():
    manager = ThoughtManager()

    created = manager.create_thought("Title", "Content")

    assert created["id"] == 1
    assert created["title"] == "Title"
    assert created["content"] == "Content"
    assert "created_at" in created
    assert created["edited_at"] == created["created_at"]


def test_list_returns_created_thoughts():
    manager = ThoughtManager()
    manager.create_thought("First", "One")
    manager.create_thought("Second", "Two")

    assert [thought["title"] for thought in manager.list_thoughts()] == [
        "First",
        "Second",
    ]


def test_view_valid_and_missing_ids():
    manager = ThoughtManager()
    manager.create_thought("Title", "Content")

    assert manager.view_thought(1)["title"] == "Title"
    assert manager.view_thought(99) is None


def test_edit_changes_text_and_preserves_identity_and_timestamp():
    manager = ThoughtManager()
    created = manager.create_thought("Old", "Old content")
    manager.thoughts[1].edited_at = datetime.datetime(2000, 1, 1)

    edited = manager.edit_thought(1, "New", "New content")

    assert edited["id"] == created["id"]
    assert edited["created_at"] == created["created_at"]
    assert edited["title"] == "New"
    assert edited["content"] == "New content"
    assert edited["edited_at"] != "2000-01-01 00:00:00"


def test_edit_missing_id_returns_none():
    manager = ThoughtManager()

    assert manager.edit_thought(99, "New", "New content") is None


def test_delete_existing_and_missing_ids():
    manager = ThoughtManager()
    manager.create_thought("Title", "Content")

    assert manager.delete_thought(1) is True
    assert manager.delete_thought(1) is False


def test_delete_renumbers_remaining_thoughts():
    manager = ThoughtManager()
    manager.create_thought("First", "One")
    manager.create_thought("Second", "Two")
    manager.create_thought("Third", "Three")

    assert manager.delete_thought(2) is True

    assert [thought["id"] for thought in manager.list_thoughts()] == [1, 2]
    assert [thought["title"] for thought in manager.list_thoughts()] == [
        "First",
        "Third",
    ]
    assert manager.view_thought(2)["title"] == "Third"
    assert manager.next_id == 3


@pytest.mark.parametrize(
    ("title", "content"),
    [("", "Content"), ("Title", ""), ("   ", "Content"), ("Title", "   ")],
)
def test_blank_text_is_rejected(title, content):
    manager = ThoughtManager()

    with pytest.raises(ValueError):
        manager.create_thought(title, content)

    manager.create_thought("Existing", "Content")
    with pytest.raises(ValueError):
        manager.edit_thought(1, title, content)


def test_save_load_preserves_special_characters(tmp_path):
    manager = ThoughtManager()
    title = 'A | "quoted" title\nwith Unicode: café'
    content = "First line\nSecond | 'quoted' line\n雪"
    manager.create_thought(title, content)
    storage_path = tmp_path / "thoughts.json"

    manager.save_thoughts(storage_path)
    loaded = ThoughtManager()
    loaded.load_thoughts(storage_path)

    assert loaded.view_thought(1)["title"] == title
    assert loaded.view_thought(1)["content"] == content
    assert loaded.view_thought(1)["edited_at"] == loaded.view_thought(1)[
        "created_at"
    ]
    assert loaded.next_id == 2


def test_load_old_storage_defaults_edited_at_to_created_at(tmp_path):
    storage_path = tmp_path / "thoughts.json"
    storage_path.write_text(
        json.dumps(
            [
                {
                    "id": 1,
                    "title": "Old",
                    "content": "Old format",
                    "created_at": "2020-01-01 00:00:00",
                }
            ]
        ),
        encoding="utf-8",
    )

    loaded = ThoughtManager()
    loaded.load_thoughts(storage_path)

    assert loaded.view_thought(1)["edited_at"] == "2020-01-01T00:00:00+00:00"


def test_malformed_storage_does_not_replace_current_state(tmp_path):
    manager = ThoughtManager()
    manager.create_thought("Existing", "Keep me")
    storage_path = tmp_path / "thoughts.json"
    storage_path.write_text(
        json.dumps(
            [
                {
                    "id": 1,
                    "title": "New",
                    "content": "Could be partial",
                    "created_at": "2020-01-01 00:00:00",
                },
                {
                    "id": "bad",
                    "title": "Invalid",
                    "content": "Invalid",
                    "created_at": "2020-01-01 00:00:00",
                },
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(StorageError):
        manager.load_thoughts(storage_path)

    assert manager.view_thought(1)["title"] == "Existing"
    assert manager.next_id == 2


def test_malformed_json_reports_error(tmp_path):
    storage_path = tmp_path / "thoughts.json"
    storage_path.write_text("[", encoding="utf-8")

    with pytest.raises(StorageError, match="malformed JSON"):
        ThoughtManager().load_thoughts(storage_path)
