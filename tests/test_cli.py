from argparse import Namespace

from thought_museum.cli import ThoughtCLI
from thought_museum.core import ThoughtManager


def test_cli_create_edit_delete_persist(monkeypatch, tmp_path):
    storage_path = tmp_path / "thoughts.json"
    cli = ThoughtCLI(storage_path=storage_path)
    responses = iter(["Title", "Content", "New title", "New content"])
    monkeypatch.setattr("builtins.input", lambda _: next(responses))

    cli.create_thought(Namespace())

    loaded = ThoughtManager()
    loaded.load_thoughts(storage_path)
    assert loaded.view_thought(1)["title"] == "Title"

    cli.edit_thought(Namespace(edit=1))

    loaded = ThoughtManager()
    loaded.load_thoughts(storage_path)
    assert loaded.view_thought(1)["title"] == "New title"
    assert loaded.view_thought(1)["content"] == "New content"

    cli.delete_thought(Namespace(delete=1))

    loaded = ThoughtManager()
    loaded.load_thoughts(storage_path)
    assert loaded.view_thought(1) is None
