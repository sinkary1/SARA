import ctypes
from ctypes import wintypes
import os
import psutil


class SystemService:

    GWL_EXSTYLE = -20
    WS_EX_TOOLWINDOW = 0x00000080
    GW_OWNER = 4

    def __init__(self):
        pass

    def _get_window_title(self, hwnd):
        user32 = ctypes.windll.user32

        length = user32.GetWindowTextLengthW(hwnd)

        if length <= 0:
            return ""

        buffer = ctypes.create_unicode_buffer(length + 1)

        user32.GetWindowTextW(
            hwnd,
            buffer,
            length + 1
        )

        return buffer.value.strip()

    def _get_process_id(self, hwnd):
        user32 = ctypes.windll.user32

        process_id = wintypes.DWORD()

        user32.GetWindowThreadProcessId(
            hwnd,
            ctypes.byref(process_id)
        )

        return process_id.value

    def _is_system_process(self, process):
        """
        Automatically filters Windows system processes.
        Does not require manually adding every application.
        """

        try:
            exe_path = process.exe()

            if not exe_path:
                return True

            exe_path = os.path.normcase(exe_path)

            windows_dir = os.path.normcase(
                os.environ.get(
                    "WINDIR",
                    r"C:\Windows"
                )
            )

            if exe_path.startswith(windows_dir + os.sep):

                # File Explorer is located inside C:\Windows,
                # but it is a real user-facing application.
                if os.path.basename(exe_path).lower() == "explorer.exe":
                    return False

                return True

            return False

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            return True

    def _is_real_application_window(self, hwnd, title):
        user32 = ctypes.windll.user32

        # Window must be visible
        if not user32.IsWindowVisible(hwnd):
            return False

        # Window must have a title
        if not title:
            return False

        # Ignore Windows desktop
        if title.lower() == "program manager":
            return False

        # Ignore tool/helper windows
        ex_style = user32.GetWindowLongW(
            hwnd,
            self.GWL_EXSTYLE
        )

        if ex_style & self.WS_EX_TOOLWINDOW:
            return False

        # Ignore child/helper windows
        owner = user32.GetWindow(
            hwnd,
            self.GW_OWNER
        )

        if owner:
            return False

        return True

    def get_running_apps(self):

        user32 = ctypes.windll.user32

        apps = []
        seen = set()

        EnumWindowsProc = ctypes.WINFUNCTYPE(
            wintypes.BOOL,
            wintypes.HWND,
            wintypes.LPARAM
        )

        def callback(hwnd, lParam):

            try:
                title = self._get_window_title(hwnd)

                if not self._is_real_application_window(
                    hwnd,
                    title
                ):
                    return True

                pid = self._get_process_id(hwnd)

                if not pid:
                    return True

                try:
                    process = psutil.Process(pid)

                    if self._is_system_process(process):
                        return True

                    process_name = process.name()

                except (
                    psutil.NoSuchProcess,
                    psutil.AccessDenied,
                    psutil.ZombieProcess
                ):
                    return True

                if not process_name:
                    return True

                clean_name = process_name

                if clean_name.lower().endswith(".exe"):
                    clean_name = clean_name[:-4]

                key = (
                    clean_name.lower(),
                    title
                )

                if key in seen:
                    return True

                seen.add(key)

                apps.append({
                    "process": clean_name.lower(),
                    "title": title,
                    "pid": pid
                })

            except Exception:
                pass

            return True

        callback_function = EnumWindowsProc(callback)

        user32.EnumWindows(
            callback_function,
            0
        )

        return apps

    def is_running(self, process_name):

        process_name = process_name.lower().strip()

        if process_name.endswith(".exe"):
            process_name = process_name[:-4]

        for process in psutil.process_iter(["name"]):

            try:
                name = process.info["name"]

                if not name:
                    continue

                name = name.lower()

                if name.endswith(".exe"):
                    name = name[:-4]

                if name == process_name:
                    return True

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess
            ):
                continue

        return False