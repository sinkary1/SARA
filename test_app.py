import json
import subprocess

from services.app_service import AppService


def test_discover_apps_list(monkeypatch):
    apps_json = json.dumps([
        {"Name": "Calculator", "AppID": "Microsoft.WindowsCalculator_8wekyb3d8bbwe!App"},
        {"Name": "Notepad", "AppID": "Microsoft.WindowsNotepad_8wekyb3d8bbwe!App"},
    ])

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args=args[0], returncode=0, stdout=apps_json, stderr="")

    monkeypatch.setattr("services.app_service.subprocess.run", fake_run)

    service = AppService()

    assert "calculator" in service.apps
    assert "notepad" in service.apps
    assert service.apps["calculator"]["name"] == "Calculator"


def test_discover_apps_single_dict(monkeypatch):
    apps_json = json.dumps({"Name": "Calculator", "AppID": "CalcAppID"})

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args=args[0], returncode=0, stdout=apps_json, stderr="")

    monkeypatch.setattr("services.app_service.subprocess.run", fake_run)

    service = AppService()

    assert len(service.apps) == 1
    assert service.apps["calculator"]["app_id"] == "CalcAppID"


def test_discover_apps_handles_error(monkeypatch):
    def fake_run(*args, **kwargs):
        raise OSError("powershell failed")

    monkeypatch.setattr("services.app_service.subprocess.run", fake_run)

    service = AppService()

    assert service.apps == {}


def test_open_app_exact_and_partial_match(monkeypatch):
    launched = []

    monkeypatch.setattr(AppService, "discover_apps", lambda self: None)
    monkeypatch.setattr(
        "services.app_service.subprocess.Popen",
        lambda cmd: launched.append(cmd),
    )

    service = AppService()
    service.apps = {
        "windows calculator": {
            "name": "Windows Calculator",
            "app_id": "CalcId",
        }
    }

    success, message = service.open_app("Windows Calculator")
    assert success is True
    assert message == "Done. I've opened Windows Calculator."

    success_partial, message_partial = service.open_app("calc")
    assert success_partial is True
    assert message_partial == "Done. I've opened Windows Calculator."
    assert len(launched) == 2
    assert launched[0] == ["explorer.exe", "shell:AppsFolder\\CalcId"]


def test_open_app_unknown_and_popen_error(monkeypatch):
    monkeypatch.setattr(AppService, "discover_apps", lambda self: None)

    service = AppService()
    service.apps = {
        "notepad": {"name": "Notepad", "app_id": "NotepadId"}
    }

    assert service.open_app("nonexistent") == (False, None)
    assert service.open_app("") == (False, None)
    assert service.open_app("   ") == (False, None)

    def fail_popen(cmd):
        raise OSError("launch failed")

    monkeypatch.setattr("services.app_service.subprocess.Popen", fail_popen)

    success, message = service.open_app("notepad")
    assert success is False
    assert "I couldn't open Notepad" in message
