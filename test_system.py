from types import SimpleNamespace
import os
import psutil

from services.system_service import SystemService


def test_is_running_matches_with_or_without_exe(monkeypatch):
    processes = [
        SimpleNamespace(info={"name": "opera.exe"}),
        SimpleNamespace(info={"name": "Code.exe"}),
        SimpleNamespace(info={"name": None}),
    ]

    monkeypatch.setattr("services.system_service.psutil.process_iter", lambda attrs: processes)

    system = SystemService()

    assert system.is_running("opera") is True
    assert system.is_running("Opera.exe") is True
    assert system.is_running("code") is True
    assert system.is_running("notepad") is False


def test_is_running_handles_psutil_exceptions(monkeypatch):
    class BrokenProcess:
        @property
        def info(self):
            raise psutil.AccessDenied(pid=999)

    monkeypatch.setattr(
        "services.system_service.psutil.process_iter",
        lambda attrs: [BrokenProcess()],
    )

    system = SystemService()

    assert system.is_running("anything") is False


def test_is_system_process_filters_windows_but_allows_explorer(monkeypatch):
    monkeypatch.setenv("WINDIR", r"C:\Windows")
    system = SystemService()

    svchost = SimpleNamespace(exe=lambda: r"C:\Windows\System32\svchost.exe")
    explorer = SimpleNamespace(exe=lambda: r"C:\Windows\explorer.exe")
    user_app = SimpleNamespace(exe=lambda: r"C:\Program Files\App\app.exe")
    empty_exe = SimpleNamespace(exe=lambda: "")

    assert system._is_system_process(svchost) is True
    assert system._is_system_process(explorer) is False
    assert system._is_system_process(user_app) is False
    assert system._is_system_process(empty_exe) is True


def test_is_real_application_window_filters(monkeypatch):
    system = SystemService()

    class FakeUser32:
        def __init__(self, visible=1, ex_style=0, owner=0):
            self.visible = visible
            self.ex_style = ex_style
            self.owner = owner

        def IsWindowVisible(self, hwnd):
            return self.visible

        def GetWindowLongW(self, hwnd, index):
            return self.ex_style

        def GetWindow(self, hwnd, cmd):
            return self.owner

    monkeypatch.setattr("services.system_service.ctypes.windll", SimpleNamespace(user32=FakeUser32()))
    assert system._is_real_application_window(1, "Visual Studio Code") is True
    assert system._is_real_application_window(1, "") is False
    assert system._is_real_application_window(1, "Program Manager") is False

    monkeypatch.setattr("services.system_service.ctypes.windll", SimpleNamespace(user32=FakeUser32(visible=0)))
    assert system._is_real_application_window(1, "Notepad") is False

    monkeypatch.setattr(
        "services.system_service.ctypes.windll",
        SimpleNamespace(user32=FakeUser32(ex_style=SystemService.WS_EX_TOOLWINDOW)),
    )
    assert system._is_real_application_window(1, "Tooltip") is False

    monkeypatch.setattr("services.system_service.ctypes.windll", SimpleNamespace(user32=FakeUser32(owner=123)))
    assert system._is_real_application_window(1, "Dialog") is False
