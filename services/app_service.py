import json
import subprocess


class AppService:

    def __init__(self):
        self.apps = {}
        self.discover_apps()

    def discover_apps(self):
        """Read the applications registered with Windows once."""

        command = (
            "Get-StartApps | "
            "Select-Object Name, AppID | "
            "ConvertTo-Json -Compress"
        )

        try:
            result = subprocess.run(
                ["powershell", "-Command", command],
                capture_output=True,
                text=True,
                check=True
            )

            data = json.loads(result.stdout)

            # If Windows returns only one application,
            # PowerShell gives us a dictionary instead of a list.
            if isinstance(data, dict):
                data = [data]

            for app in data:
                name = app.get("Name", "").strip()
                app_id = app.get("AppID", "").strip()

                if name and app_id:
                    self.apps[name.lower()] = {
                        "name": name,
                        "app_id": app_id
                    }

            print(f"✓ Discovered {len(self.apps)} applications")

        except Exception as error:
            print(f"Could not discover applications: {error}")

    def open_app(self, app_name):

        app_name = app_name.lower().strip()

        # Exact match
        if app_name in self.apps:
            app = self.apps[app_name]

            try:
                subprocess.Popen([
                    "explorer.exe",
                    f"shell:AppsFolder\\{app['app_id']}"
                ])

                return True, f"Done. I've opened {app['name']}."

            except Exception as error:
                return False, f"I couldn't open {app['name']}: {error}"

        # Partial match
        for key, app in self.apps.items():

            if app_name in key:

                try:
                    subprocess.Popen([
                        "explorer.exe",
                        f"shell:AppsFolder\\{app['app_id']}"
                    ])

                    return True, f"Done. I've opened {app['name']}."

                except Exception as error:
                    return False, f"I couldn't open {app['name']}: {error}"

        return False, None