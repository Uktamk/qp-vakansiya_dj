from django.urls import path
from api.v1.users import views

urlpatterns = [
    path(
        "user/create/",
        views.CreateUserAPIView.as_view(),
    )
]
