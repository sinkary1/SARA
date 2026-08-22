import os
import subprocess


class ShortcutService:

    def __init__(self):
        self.folder = (
            r"C:\Users\sayoo\Documents\Rainmeter"
            r"\Skins\Droptop Folders\Games"
        )

        self.shortcuts = {}

        self.discover_shortcuts()

    def discover_shortcuts(self):
        """Discover .lnk and .url shortcuts in the Games folder."""

        if not os.path.exists(self.folder):
            print("⚠ Games shortcut folder not found.")
            return

        for filename in os.listdir(self.folder):

            full_path = os.path.join(self.folder, filename)

            if not os.path.isfile(full_path):
                continue

            name, extension = os.path.splitext(filename)

            extension = extension.lower()

            if extension not in [".lnk", ".url"]:
                continue

            self.shortcuts[name.lower()] = {
                "name": name,
                "path": full_path,
                "type": extension
            }

        print(f"✓ Discovered {len(self.shortcuts)} shortcuts")

    def open_shortcut(self, name):

        name = name.lower().strip()

        # Exact match
        if name in self.shortcuts:

            shortcut = self.shortcuts[name]

            try:
                os.startfile(shortcut["path"])

                return True, f"Done. I've opened {shortcut['name']}."

            except Exception as error:

                return False, (
                    f"I couldn't open "
                    f"{shortcut['name']}: {error}"
                )

        # Partial match
        for key, shortcut in self.shortcuts.items():

            if name in key:

                try:

                    os.startfile(shortcut["path"])

                    return True, (
                        f"Done. I've opened "
                        f"{shortcut['name']}."
                    )

                except Exception as error:

                    return False, (
                        f"I couldn't open "
                        f"{shortcut['name']}: {error}"
                    )

        return False, None