from django.db import models
from django.contrib.auth.models import AbstractUser
from typing import Iterable

from django.conf import settings
from django.contrib.auth.models import (
    AbstractBaseUser,
    AbstractUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.contrib.auth.validators import ASCIIUsernameValidator
from django.core.validators import MinLengthValidator
from django.db import models
from django.utils import timezone

from qalb_house.utils.utils import generate_random_username


# Create your models here.
class User(AbstractUser):
    username = models.CharField(
        max_length=150,
        unique=True,
        default=generate_random_username,
        validators=[ASCIIUsernameValidator(), MinLengthValidator(5)],
        help_text="Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.",
        error_messages={
            "unique": "A user with that username already exists.",
        },
    )
    telegram_id = models.CharField(
        "Telegram ID", max_length=60, blank=True, null=True, unique=True
    )
    first_name = models.CharField("Имя", max_length=150, blank=True)
    telegram_username = models.CharField(
        "Telegram username", max_length=150, blank=True, null=True
    )
    phone_number = models.CharField(max_length=50, blank=True, null=True)
    is_interviewed = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class UserQuestionnaireSession(models.Model):
    class STATUS_CHOICES(models.TextChoices):
        IN_PROGRESS = ("in_progress", "В процессе")
        waiting_for_answer_1 = ("waiting_for_answer_1", "Ожидаем ответа 1")
        waiting_for_answer_2 = ("waiting_for_answer_2", "Ожидаем ответа 2")
        FINISHED = ("finished", "Завершен")

    user = models.ForeignKey("User", on_delete=models.CASCADE, related_name="sessions")
    questionnaire = models.ForeignKey("bot.Questionnaire", on_delete=models.CASCADE)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES.choices, default=STATUS_CHOICES.IN_PROGRESS)
    current_ordering = models.PositiveSmallIntegerField(default=0)
    is_finished = models.BooleanField(default=False)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    reply_text = models.TextField(null=True, blank=True)
