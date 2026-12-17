import datetime
import tempfile
import unittest
from pathlib import Path

from thought_museum.core import Note, ThoughtManager


class ThoughtManagerTests(unittest.TestCase):
    def test_create_and_view_thought(self):
        manager = ThoughtManager()

        created = manager.create_thought("Title", "Content")

        self.assertEqual(created["id"], 1)
        self.assertEqual(manager.view_thought(1)["title"], "Title")

    def test_save_and_load_thoughts(self):
        manager = ThoughtManager()
        manager.create_thought("Title", "Content")

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "thoughts.txt"
            manager.save_thoughts(path)

            loaded = ThoughtManager()
            loaded.load_thoughts(path)

        self.assertEqual(loaded.list_thoughts()[0]["title"], "Title")
        self.assertEqual(loaded.next_id, 2)

    def test_note_uses_supplied_creation_time(self):
        created_at = datetime.datetime(2020, 1, 2, 3, 4, 5)

        note = Note(1, "Title", "Content", created_at)

        self.assertEqual(note.to_dict()["created_at"], "2020-01-02 03:04:05")


if __name__ == "__main__":
    unittest.main()
