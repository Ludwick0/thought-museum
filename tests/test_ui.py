from thought_museum.ui.interactive import ThoughtApp


def test_invalid_terminal_id_does_not_crash_menu(monkeypatch, tmp_path, capsys):
    app = ThoughtApp(storage_path=tmp_path / "thoughts.json")
    responses = iter(["2", "not-a-number", "B", "3"])
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    monkeypatch.setattr("os.system", lambda _: 0)

    app.run()

    output = capsys.readouterr().out
    assert "Invalid thought ID" in output
    assert "Exiting..." in output
