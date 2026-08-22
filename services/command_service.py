import ctypes
from ctypes import wintypes
import psutil
import shutil

from services.app_service import AppService
from services.shortcut_service import ShortcutService


class CommandService:

    def __init__(self):
        self.apps = AppService()
        self.shortcuts = ShortcutService()

    # ------------------------------------------------------------
    # FIND VISIBLE WINDOWS
    # ------------------------------------------------------------

    def _get_visible_windows(self):

        windows = []

        user32 = ctypes.windll.user32

        EnumWindowsProc = ctypes.WINFUNCTYPE(
            wintypes.BOOL,
            wintypes.HWND,
            wintypes.LPARAM
        )

        def callback(hwnd, lParam):

            if user32.IsWindowVisible(hwnd):

                length = user32.GetWindowTextLengthW(hwnd)

                if length > 0:

                    title = ctypes.create_unicode_buffer(length + 1)

                    user32.GetWindowTextW(
                        hwnd,
                        title,
                        length + 1
                    )

                    if title.value.strip():

                        windows.append(
                            (hwnd, title.value.strip())
                        )

            return True

        user32.EnumWindows(
            EnumWindowsProc(callback),
            0
        )

        return windows

    # ------------------------------------------------------------
    # CLOSE VISIBLE APPLICATION
    # ------------------------------------------------------------

    def _close_app(self, target):

        target = target.lower().strip()

        user32 = ctypes.windll.user32

        windows = self._get_visible_windows()

        for hwnd, title in windows:

            if target in title.lower():

                WM_CLOSE = 0x0010

                user32.PostMessageW(
                    hwnd,
                    WM_CLOSE,
                    0,
                    0
                )

                return True, f"I've closed {title}."

        return False, f"I couldn't find an open window for {target}."

    # ------------------------------------------------------------
    # CPU USAGE
    # ------------------------------------------------------------

    def _get_cpu_usage(self):

        cpu = psutil.cpu_percent(interval=0.5)

        return f"Your CPU usage is {cpu}%."

    # ------------------------------------------------------------
    # RAM USAGE
    # ------------------------------------------------------------

    def _get_ram_usage(self):

        memory = psutil.virtual_memory()

        used_gb = memory.used / (1024 ** 3)
        total_gb = memory.total / (1024 ** 3)
        percent = memory.percent

        return (
            f"You're using {used_gb:.1f} GB of "
            f"{total_gb:.1f} GB RAM ({percent}%)."
        )

    # ------------------------------------------------------------
    # STORAGE
    # ------------------------------------------------------------

    def _get_storage(self):

        drive = "C:\\"

        total, used, free = shutil.disk_usage(drive)

        total_gb = total / (1024 ** 3)
        used_gb = used / (1024 ** 3)
        free_gb = free / (1024 ** 3)

        return (
            f"Your C drive has {free_gb:.1f} GB free "
            f"out of {total_gb:.1f} GB. "
            f"{used_gb:.1f} GB is currently used."
        )

    # ------------------------------------------------------------
    # BATTERY
    # ------------------------------------------------------------

    def _get_battery(self):

        battery = psutil.sensors_battery()

        if battery is None:

            return "I couldn't detect a battery on this computer."

        percentage = battery.percent

        if battery.power_plugged:

            return (
                f"Your battery is at {percentage:.0f}% "
                f"and the charger is connected."
            )

        return f"Your battery is at {percentage:.0f}%."

    # ------------------------------------------------------------
    # SYSTEM INFORMATION COMMANDS
    # ------------------------------------------------------------

    def _system_command(self, command):

        # --------------------------------------------------------
        # CPU
        # --------------------------------------------------------

        if (
            "cpu usage" in command
            or "cpu utilization" in command
            or command == "cpu"
            or "how much cpu" in command
            or "how is my cpu" in command
            or "cpu working" in command
        ):

            return self._get_cpu_usage()

        # --------------------------------------------------------
        # RAM / MEMORY
        # --------------------------------------------------------

        if (
            "ram usage" in command
            or "memory usage" in command
            or command == "ram"
            or command == "memory"
            or "how much ram" in command
            or "how much memory" in command
            or "ram am i using" in command
            or "memory am i using" in command
        ):

            return self._get_ram_usage()

        # --------------------------------------------------------
        # STORAGE
        # --------------------------------------------------------

        if (
            "storage" in command
            or "disk space" in command
            or "free space" in command
            or "disk usage" in command
            or "how much storage" in command
            or "how much space" in command
            or "free space left" in command
            or "storage left" in command
        ):

            return self._get_storage()

        # --------------------------------------------------------
        # BATTERY
        # --------------------------------------------------------

        if (
            "battery percentage" in command
            or "battery level" in command
            or command == "battery"
            or "battery status" in command
            or "how much battery" in command
            or "battery left" in command
        ):

            return self._get_battery()

        return None

    # ------------------------------------------------------------
    # COMMAND EXECUTION
    # ------------------------------------------------------------

    def execute(self, command):

        command = command.lower().strip()

        # --------------------------------------------------------
        # SYSTEM INFORMATION
        # --------------------------------------------------------

        system_response = self._system_command(command)

        if system_response:

            return system_response

        # --------------------------------------------------------
        # OPEN COMMAND
        # --------------------------------------------------------

        if command.startswith("open "):

            target = command[5:].strip()

            # First check normal Windows applications
            success, message = self.apps.open_app(target)

            if success:

                return message

            # If not found, check user's shortcuts
            success, message = self.shortcuts.open_shortcut(target)

            if success:

                return message

            return None

        # --------------------------------------------------------
        # CLOSE COMMAND
        # --------------------------------------------------------

        if command.startswith("close "):

            target = command[6:].strip()

            success, message = self._close_app(target)

            if success:

                return message

            return message

        # --------------------------------------------------------
        # UNKNOWN COMMAND
        # --------------------------------------------------------

        return None