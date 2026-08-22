from services.system_service import SystemService


system = SystemService()

print("Checking open applications...")
print()

apps = system.get_running_apps()

print(f"Found {len(apps)} open applications.")
print()

for app in apps:
    print(f"{app['process']}  →  {app['title']}")

print()
print("Checking Opera...")

if system.is_running("opera"):
    print("Opera is running.")
else:
    print("Opera is not running.")