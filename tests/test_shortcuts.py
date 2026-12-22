from services.shortcut_service import ShortcutService


def test_discover_shortcuts_missing_folder(tmp_path, monkeypatch):
    missing_dir = tmp_path / "does_not_exist"

    def fake_init(self):
        self.folder = str(missing_dir)
        self.shortcuts = {}
        self.discover_shortcuts()

    monkeypatch.setattr(ShortcutService, "__init__", fake_init)

    service = ShortcutService()

    assert service.shortcuts == {}


def test_discover_shortcuts_finds_lnk_and_url_only(tmp_path, monkeypatch):
    (tmp_path / "Marvel Rivals.url").write_text("[InternetShortcut]\nURL=steam://rungameid/1\n", encoding="utf-8")
    (tmp_path / "Cyberpunk 2077.lnk").write_text("dummy", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("ignore me", encoding="utf-8")
    (tmp_path / "subfolder").mkdir()

    def fake_init(self):
        self.folder = str(tmp_path)
        self.shortcuts = {}
        self.discover_shortcuts()

    monkeypatch.setattr(ShortcutService, "__init__", fake_init)

    service = ShortcutService()

    assert set(service.shortcuts.keys()) == {"marvel rivals", "cyberpunk 2077"}
    assert service.shortcuts["marvel rivals"]["type"] == ".url"
    assert service.shortcuts["cyberpunk 2077"]["type"] == ".lnk"


def test_open_shortcut_exact_partial_and_errors(tmp_path, monkeypatch):
    game_file = tmp_path / "Marvel Rivals.url"
    game_file.write_text("dummy", encoding="utf-8")

    def fake_init(self):
        self.folder = str(tmp_path)
        self.shortcuts = {}
        self.discover_shortcuts()

    monkeypatch.setattr(ShortcutService, "__init__", fake_init)

    started = []
    monkeypatch.setattr("services.shortcut_service.os.startfile", lambda path: started.append(path))

    service = ShortcutService()

    assert service.open_shortcut("Marvel Rivals") == (True, "Done. I've opened Marvel Rivals.")
    assert service.open_shortcut("marvel") == (True, "Done. I've opened Marvel Rivals.")
    assert len(started) == 2
    assert service.open_shortcut("unknown game") == (False, None)
    assert service.open_shortcut("") == (False, None)
    assert service.open_shortcut("   ") == (False, None)

    def fail_startfile(path):
        raise OSError("cannot launch")

    monkeypatch.setattr("services.shortcut_service.os.startfile", fail_startfile)
    success, message = service.open_shortcut("marvel")
    assert success is False
    assert "I couldn't open Marvel Rivals" in message
