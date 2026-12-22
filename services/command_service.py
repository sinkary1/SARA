import ctypes
from ctypes import wintypes
import psutil
import shutil
import socket
import platform
from datetime import datetime

from services.app_service import AppService
from services.shortcut_service import ShortcutService


class CommandService:

    def __init__(self):
        self.apps = AppService()
        self.shortcuts = ShortcutService()

        # --------------------------------------------------------
        # V0.2
        # Remember the last application SARA opened.
        # --------------------------------------------------------

        self.last_opened_app = None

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

                    title = ctypes.create_unicode_buffer(
                        length + 1
                    )

                    user32.GetWindowTextW(
                        hwnd,
                        title,
                        length + 1
                    )

                    if title.value.strip():

                        windows.append(
                            (
                                hwnd,
                                title.value.strip()
                            )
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

        if not target:
            return (
                False,
                "Please specify which application to close."
            )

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

        return (
            False,
            f"I couldn't find an open window for {target}."
        )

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

            return (
                "I couldn't detect a battery "
                "on this computer."
            )

        percentage = battery.percent

        if battery.power_plugged:

            return (
                f"Your battery is at "
                f"{percentage:.0f}% "
                f"and the charger is connected."
            )

        return (
            f"Your battery is at "
            f"{percentage:.0f}%."
        )

    # ------------------------------------------------------------
    # CURRENT TIME
    # ------------------------------------------------------------

    def _get_time(self):

        current_time = datetime.now().strftime("%I:%M %p")

        return f"The current time is {current_time}."

    # ------------------------------------------------------------
    # CURRENT DATE
    # ------------------------------------------------------------

    def _get_date(self):

        current_date = datetime.now().strftime(
            "%A, %d %B %Y"
        )

        return f"Today is {current_date}."

    # ------------------------------------------------------------
    # OPERATING SYSTEM
    # ------------------------------------------------------------

    def _get_os(self):

        operating_system = platform.system()
        version = platform.version()

        if operating_system == "Windows":

            return (
                f"You're running Microsoft Windows. "
                f"System version: {version}."
            )

        return (
            f"You're running {operating_system}. "
            f"System version: {version}."
        )

    # ------------------------------------------------------------
    # LOCAL IP ADDRESS
    # ------------------------------------------------------------

    def _get_ip_address(self):

        try:

            hostname = socket.gethostname()

            local_ip = socket.gethostbyname(
                hostname
            )

            return (
                f"Your local IP address is "
                f"{local_ip}."
            )

        except Exception:

            return (
                "I couldn't determine your "
                "local IP address."
            )

    # ------------------------------------------------------------
    # SYSTEM INFORMATION COMMANDS
    # ------------------------------------------------------------

    def _system_command(self, command):

        command = command.rstrip("?!.").strip()

        # --------------------------------------------------------
        # TIME
        # --------------------------------------------------------

        if (
            command in [
                "time",
                "what time is it",
                "what is the time",
                "tell me the time",
                "current time"
            ]
            or "what time is it" in command
        ):

            return self._get_time()

        # --------------------------------------------------------
        # DATE
        # --------------------------------------------------------

        if (
            command in [
                "date",
                "what is today's date",
                "what is todays date",
                "what date is it",
                "tell me the date",
                "today's date",
                "todays date",
                "current date"
            ]
            or "what date is it" in command
        ):

            return self._get_date()

        # --------------------------------------------------------
        # OPERATING SYSTEM
        # --------------------------------------------------------

        if (
            command in [
                "os",
                "operating system",
                "what os am i using",
                "what operating system am i using",
                "what operating system is this",
                "what windows am i using"
            ]
            or "operating system" in command
        ):

            return self._get_os()

        # --------------------------------------------------------
        # IP ADDRESS
        # --------------------------------------------------------

        if (
            command in [
                "ip",
                "ip address",
                "my ip",
                "my ip address",
                "what is my ip",
                "what is my ip address",
                "what's my ip",
                "what's my ip address",
                "local ip",
                "local ip address"
            ]
            or "what is my ip" in command
            or "what's my ip" in command
        ):

            return self._get_ip_address()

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
    # RESOLVE REFERENCES
    # ------------------------------------------------------------

    def _resolve_close_target(self, target):

        reference_words = [
            "it",
            "that",
            "this",
            "the app",
            "the application",
            "the program"
        ]

        target = target.lower().strip()

        if target.rstrip("?!.").strip() in reference_words:

            if self.last_opened_app:

                return self.last_opened_app

            return None

        return target

    # ------------------------------------------------------------
    # COMMAND EXECUTION
    # ------------------------------------------------------------

    def execute(self, command):

        if not command:
            return None

        command = command.lower().strip()

        if not command:
            return None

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

            if not target:
                return None

            # ----------------------------------------------------
            # Try normal Windows applications
            # ----------------------------------------------------

            success, app_message = self.apps.open_app(target)

            if success:

                self.last_opened_app = app_message

                prefix = "Done. I've opened "

                if app_message.startswith(prefix):

                    self.last_opened_app = (
                        app_message[len(prefix):]
                        .rstrip(".")
                        .strip()
                    )

                return app_message

            # ----------------------------------------------------
            # Try user's shortcuts
            # ----------------------------------------------------

            success, shortcut_message = self.shortcuts.open_shortcut(
                target
            )

            if success:

                self.last_opened_app = target

                return shortcut_message

            if app_message:
                return app_message

            if shortcut_message:
                return shortcut_message

            return None

        # --------------------------------------------------------
        # CLOSE COMMAND
        # --------------------------------------------------------

        if command.startswith("close "):

            target = command[6:].strip()

            resolved_target = self._resolve_close_target(
                target
            )

            if resolved_target is None:

                return (
                    "I don't know which application "
                    "you want me to close."
                )

            success, message = self._close_app(
                resolved_target
            )

            if success:

                self.last_opened_app = None

                return message

            return message

        # --------------------------------------------------------
        # UNKNOWN COMMAND
        # --------------------------------------------------------

        return None