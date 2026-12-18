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


def test_cli_edit_prefills_existing_text(monkeypatch, tmp_path):
    cli = ThoughtCLI(storage_path=tmp_path / "thoughts.json")
    cli.manager.create_thought("Existing title", "Existing content")
    prompts = []

    def prefilled(prompt, initial):
        prompts.append((prompt, initial))
        return "Changed"

    monkeypatch.setattr("thought_museum.cli.prefilled_input", prefilled)

    cli.edit_thought(Namespace(edit=1))

    assert prompts == [
        ("Enter new title: ", "Existing title"),
        ("Enter new content: ", "Existing content"),
    ]


def test_cli_list_uses_renumbered_ids(tmp_path, capsys):
    storage_path = tmp_path / "thoughts.json"
    cli = ThoughtCLI(storage_path=storage_path)
    cli.manager.create_thought("First", "One")
    cli.manager.create_thought("Second", "Two")
    cli.manager.create_thought("Third", "Three")

    cli.delete_thought(Namespace(delete=2))
    cli.list_thoughts(Namespace())

    output = capsys.readouterr().out
    assert "1. First" in output
    assert "2. Third" in output
    assert "3." not in output
