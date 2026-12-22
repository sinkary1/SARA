import json

from config import ConfigManager


def test_config_load_success(tmp_path, monkeypatch):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    config_file = config_dir / "assistant.json"
    config_file.write_text(
        json.dumps({"name": "SARA", "version": "0.2.0", "language": "English"}),
        encoding="utf-8",
    )

    monkeypatch.chdir(tmp_path)

    manager = ConfigManager()
    assert manager.load() is True
    assert manager.get("name") == "SARA"
    assert manager.get("version") == "0.2.0"
    assert manager.get("missing_key") is None


def test_config_load_missing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    manager = ConfigManager()
    assert manager.load() is False


def test_config_load_invalid_json(tmp_path, monkeypatch):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "assistant.json").write_text("{invalid json", encoding="utf-8")

    monkeypatch.chdir(tmp_path)

    manager = ConfigManager()
    assert manager.load() is False
