from thought_museum.ui.interactive import ThoughtApp
from thought_museum.ui.editor import prefilled_input
from thought_museum.ui.views import generate_thought_view


def test_invalid_terminal_id_does_not_crash_menu(monkeypatch, tmp_path, capsys):
    app = ThoughtApp(storage_path=tmp_path / "thoughts.json")
    responses = iter(["2", "not-a-number", "B", "3"])
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    monkeypatch.setattr("os.system", lambda _: 0)

    app.run()

    output = capsys.readouterr().out
    assert "Invalid thought ID" in output
    assert "Exiting..." in output


def test_thought_view_displays_created_and_edited_timestamps():
    thought = {
        "title": "Title",
        "content": "Content",
        "created_at": "2020-01-01 00:00:00",
        "edited_at": "2020-01-02 00:00:00",
    }

    output = generate_thought_view(thought)

    assert "Created At: 2020-01-01 00:00:00" in output
    assert "Edited At: 2020-01-02 00:00:00" in output


def test_prefilled_input_inserts_existing_text_and_clears_hook(monkeypatch):
    hooks = []
    inserted = []
    redisplays = []
    monkeypatch.setattr(
        "thought_museum.ui.editor.readline.set_pre_input_hook",
        hooks.append,
    )
    monkeypatch.setattr(
        "thought_museum.ui.editor.readline.insert_text",
        inserted.append,
    )
    monkeypatch.setattr(
        "thought_museum.ui.editor.readline.redisplay",
        lambda: redisplays.append(True),
    )
    monkeypatch.setattr("builtins.input", lambda _: "Changed")

    result = prefilled_input("Prompt: ", "Existing")

    assert result == "Changed"
    hooks[0]()
    assert inserted == ["Existing"]
    assert redisplays == [True]
    assert hooks[-1] is None


def test_interactive_edit_prefills_existing_text(monkeypatch, tmp_path):
    app = ThoughtApp(storage_path=tmp_path / "thoughts.json")
    app.manager.create_thought("Existing title", "Existing content")
    prompts = []

    def prefilled(prompt, initial):
        prompts.append((prompt, initial))
        return "Changed"

    monkeypatch.setattr("thought_museum.ui.interactive.prefilled_input", prefilled)

    app.edit_thought(1)

    assert prompts == [
        ("Enter new title: ", "Existing title"),
        ("Enter new content: ", "Existing content"),
    ]
