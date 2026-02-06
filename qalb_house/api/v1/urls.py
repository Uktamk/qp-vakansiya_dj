from django.urls import path, include

urlpatterns = [
    path("users/", include("api.v1.users.urls")),
    path("bot/", include("api.v1.bot.urls")),
]
