from types import SimpleNamespace
import pytest

from services.command_service import CommandService


@pytest.fixture
def command_service(monkeypatch):
    monkeypatch.setattr("services.command_service.AppService.discover_apps", lambda self: None)
    monkeypatch.setattr("services.command_service.ShortcutService.discover_shortcuts", lambda self: None)
    service = CommandService()
    return service


def test_time_and_date_commands(command_service):
    time_response = command_service.execute("what time is it")
    assert time_response.startswith("The current time is ")

    date_response = command_service.execute("tell me the date")
    assert date_response.startswith("Today is ")


def test_os_and_ip_commands(command_service, monkeypatch):
    os_response = command_service.execute("what operating system am i using")
    assert "You're running " in os_response

    monkeypatch.setattr("services.command_service.socket.gethostname", lambda: "TEST-PC")
    monkeypatch.setattr("services.command_service.socket.gethostbyname", lambda host: "192.168.1.50")

    ip_response = command_service.execute("what's my ip")
    assert ip_response == "Your local IP address is 192.168.1.50."

    def fail_hostname():
        raise OSError("no network")

    monkeypatch.setattr("services.command_service.socket.gethostname", fail_hostname)
    assert command_service.execute("local ip") == "I couldn't determine your local IP address."


def test_cpu_ram_storage_and_battery_commands(command_service, monkeypatch):
    monkeypatch.setattr("services.command_service.psutil.cpu_percent", lambda interval=0.5: 17.5)
    assert command_service.execute("cpu usage") == "Your CPU usage is 17.5%."

    gib = 1024 ** 3
    monkeypatch.setattr(
        "services.command_service.psutil.virtual_memory",
        lambda: SimpleNamespace(used=8 * gib, total=16 * gib, percent=50.0),
    )
    assert command_service.execute("how much ram am i using") == "You're using 8.0 GB of 16.0 GB RAM (50.0%)."

    monkeypatch.setattr(
        "services.command_service.shutil.disk_usage",
        lambda drive: (500 * gib, 200 * gib, 300 * gib),
    )
    assert command_service.execute("storage") == (
        "Your C drive has 300.0 GB free out of 500.0 GB. 200.0 GB is currently used."
    )

    monkeypatch.setattr(
        "services.command_service.psutil.sensors_battery",
        lambda: SimpleNamespace(percent=85, power_plugged=True),
    )
    assert command_service.execute("battery") == "Your battery is at 85% and the charger is connected."

    monkeypatch.setattr(
        "services.command_service.psutil.sensors_battery",
        lambda: SimpleNamespace(percent=42, power_plugged=False),
    )
    assert command_service.execute("battery level") == "Your battery is at 42%."

    monkeypatch.setattr("services.command_service.psutil.sensors_battery", lambda: None)
    assert command_service.execute("battery status") == "I couldn't detect a battery on this computer."


def test_open_app_and_shortcut_sets_last_opened_app(command_service, monkeypatch):
    monkeypatch.setattr(
        command_service.apps,
        "open_app",
        lambda target: (True, "Done. I've opened Calculator.") if target == "calculator" else (False, None),
    )
    monkeypatch.setattr(
        command_service.shortcuts,
        "open_shortcut",
        lambda target: (True, "Done. I've opened Marvel Rivals.") if target == "marvel rivals" else (False, None),
    )

    assert command_service.execute("open calculator") == "Done. I've opened Calculator."
    assert command_service.last_opened_app == "Calculator"

    assert command_service.execute("open marvel rivals") == "Done. I've opened Marvel Rivals."
    assert command_service.last_opened_app == "marvel rivals"

    assert command_service.execute("open unknownthing") is None


def test_close_command_and_reference_resolution(command_service, monkeypatch):
    closed_hwnds = []

    monkeypatch.setattr(
        command_service,
        "_get_visible_windows",
        lambda: [(101, "Calculator"), (202, "Notepad")],
    )
    monkeypatch.setattr(
        "services.command_service.ctypes.windll",
        SimpleNamespace(
            user32=SimpleNamespace(
                PostMessageW=lambda hwnd, msg, wparam, lparam: closed_hwnds.append((hwnd, msg))
            )
        ),
    )

    assert command_service.execute("close it") == "I don't know which application you want me to close."

    command_service.last_opened_app = "Calculator"
    assert command_service.execute("close it") == "I've closed Calculator."
    assert closed_hwnds == [(101, 0x0010)]
    assert command_service.last_opened_app is None

    assert command_service.execute("close spotify") == "I couldn't find an open window for spotify."


def test_unknown_command_returns_none(command_service):
    assert command_service.execute("tell me a joke") is None
    assert command_service.execute("") is None
    assert command_service.execute("   ") is None


def test_punctuation_and_empty_close_guards(command_service, monkeypatch):
    monkeypatch.setattr("services.command_service.psutil.cpu_percent", lambda interval=0.5: 12.0)

    assert command_service.execute("what is the time?").startswith("The current time is ")
    assert command_service.execute("cpu?") == "Your CPU usage is 12.0%."
    assert command_service._close_app("") == (False, "Please specify which application to close.")

    monkeypatch.setattr(
        command_service,
        "_get_visible_windows",
        lambda: [(101, "Calculator")],
    )
    monkeypatch.setattr(
        "services.command_service.ctypes.windll",
        SimpleNamespace(
            user32=SimpleNamespace(PostMessageW=lambda hwnd, msg, wparam, lparam: None)
        ),
    )
    command_service.last_opened_app = "Calculator"
    assert command_service.execute("close it.") == "I've closed Calculator."
