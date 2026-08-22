from services.app_service import AppService


apps = AppService()

success, message = apps.open_app("calculator")

print(message)