from rest_framework import permissions
from django.conf import settings

class TelegramBotPermission(permissions.BasePermission):
    message = "Invalid Telegram Permission."

    def has_permission(self, request, view):
        tg_secret_token = request.META.get("HTTP_AUTHORIZATION", str())
        try:
            AUTH_HEADER_TYPE = tg_secret_token.split(" ")[0]
            if AUTH_HEADER_TYPE != "Token":
                return None
            return settings.TELEGRAM_SECRET_TOKEN == tg_secret_token.split(" ")[1]
        except Exception as e:
            return False