from django.contrib import admin
from . import models
from bot import models as bot_models
from django.utils.html import format_html
import threading
import telebot
import logging
from django.conf import settings
from django.db import transaction
from telebot.apihelper import ApiTelegramException, ApiException
import time

logger = logging.getLogger(__name__)


class UserQuestionnaireAnswerInline(admin.TabularInline):
    model = bot_models.UserQuestionnaireAnswer
    extra = 0
    # filter_horizontal = ("questionnaire_answers",)
    readonly_fields = (
        # "user",
        "questionnaire_answers",
        # "is_correct",
        "created_at",
    )
    # raw_id_fields = ("user",)

    # def is_correct_icon(self, obj):
    #     if obj.questionnaire_answer and obj.questionnaire_answer.is_correct:
    #         return format_html('<span style="color:green;">{}</span>', "✔")
    #     return format_html('<span style="color:red;">{}</span>', "✘")

    # is_correct_icon.boolean = True
    verbose_name = "Ответ"
    verbose_name_plural = "Ответы"

    has_add_permission = lambda self, request, obj: False
    has_change_permission = lambda self, request, obj: False
    has_delete_permission = lambda self, request, obj: False


class UserQuestionnaireSessionInline(admin.TabularInline):
    model = models.UserQuestionnaireSession
    extra = 0
    # raw_id_fields = ("user",)

    # def is_correct_icon(self, obj):
    #     if obj.questionnaire_answer and obj.questionnaire_answer.is_correct:
    #         return format_html('<span style="color:green;">{}</span>', "✔")
    #     return format_html('<span style="color:red;">{}</span>', "✘")

    # is_correct_icon.boolean = True
    verbose_name = "Сессия"
    verbose_name_plural = "Сессии"

    has_add_permission = lambda self, request, obj: False
    has_change_permission = lambda self, request, obj: False
    has_delete_permission = lambda self, request, obj: False


def _delete_user_by_telegram_id(telegram_id: str):
    try:
        with transaction.atomic():
            user = models.User.objects.select_for_update().get(telegram_id=telegram_id)
            user.delete()  # 🔥 CASCADE сработает автоматически
    except models.User.DoesNotExist:
        logger.warning("User not found for telegram_id=%s", telegram_id)
    except Exception as e:
        logger.exception(
            "Error deleting user telegram_id=%s: %s",
            telegram_id,
            e,
        )


def _send_broadcast_message(users):
    try:
        bot = telebot.TeleBot(
            token=settings.TELEGRAM_BOT_TOKEN,
            parse_mode="HTML",
        )

        for user in users:
            user_id = user["id"]
            telegram_id = user["telegram_id"]

            if not telegram_id:
                continue

            try:
                bot.send_message(
                    chat_id=int(telegram_id),
                    text="""
Botga bir vaqtning o‘zida ko‘p foydalanuvchi kirgani sababli serverda uzilish yuz berdi 😔

Sizdan iltimos, so‘rovnomadan qayta o‘ting ☺️🌸

Buning uchun pastdagi tugmani bosing 👇🏻                    
""",
                    reply_markup=telebot.util.quick_markup(
                        {"So'rovnomani boshlash": {"callback_data": "start"}}
                    ),
                )
                time.sleep(0.3)
                _delete_user_by_telegram_id(telegram_id)

            except (ApiException, ApiTelegramException) as e:
                logger.warning(
                    "Telegram user unreachable, deleting user telegram_id=%s",
                    telegram_id,
                )

            except Exception as e:
                logger.exception(
                    "Send error user_id=%s telegram_id=%s: %s",
                    user_id,
                    telegram_id,
                    e,
                )

    except Exception as e:
        logger.exception("Fatal error in broadcast thread: %s", e)


def _send_broadcast_message_2(users):
    try:
        bot = telebot.TeleBot(
            token=settings.TELEGRAM_BOT_TOKEN,
            parse_mode="HTML",
        )

        for user in users:
            user_id = user["id"]
            telegram_id = user["telegram_id"]

            if not telegram_id:
                continue

            try:
                bot.send_message(
                    chat_id=int(telegram_id),
                    text="""
<b>Хайрли кун </b>🕊
Сўровномани охиригача тўлдирганингиз учун раҳмат 🌸

Сизга батафсил маълумот беришимиз учун телефон рақамингизни қолдиришни унутибсиз ☺️

🫶🏻 <i>Агар сизга <b>"QALB HOUSE"</b> қизиқ бўлса, менеджеримиз билан +998977678822 рақами орқали боғланишингиз мумкин</i>   
""",
                    reply_markup=telebot.util.quick_markup(
                        {
                            "Tel raqam yuborish": {"callback_data": "start"},
                            "Qiziq emas": {"callback_data": "block_the_bot"},
                        },
                    ),
                )
                time.sleep(0.3)

            except (ApiException, ApiTelegramException) as e:
                logger.warning(
                    "Telegram user unreachable, deleting user telegram_id=%s",
                    telegram_id,
                )

            except Exception as e:
                logger.exception(
                    "Send error user_id=%s telegram_id=%s: %s",
                    user_id,
                    telegram_id,
                    e,
                )

    except Exception as e:
        logger.exception("Fatal error in broadcast thread: %s", e)


@admin.action(description="Выслать сообщение и удалить недоступных пользователей")
def mail_users_than_delete(modeladmin, request, queryset):
    users = list(queryset.values("id", "telegram_id"))

    if not users:
        modeladmin.message_user(request, "Выберите пользователей", level="error")
        return

    t = threading.Thread(
        target=_send_broadcast_message,
        args=(users,),
        daemon=True,
    )
    t.start()

    modeladmin.message_user(
        request,
        f"Фоновая рассылка запущена для {len(users)} пользователей.",
        level="info",
    )


@admin.action(description="Выслать сообщение waiting_for_contact пользователей")
def mail_users_waiting_for_contact(modeladmin, request, queryset):
    users = list(queryset.values("id", "telegram_id"))

    if not users:
        modeladmin.message_user(request, "Выберите пользователей", level="error")
        return

    t = threading.Thread(
        target=_send_broadcast_message_2,
        args=(users,),
        daemon=True,
    )
    t.start()

    modeladmin.message_user(
        request,
        f"Фоновая рассылка запущена для {len(users)} пользователей.",
        level="info",
    )


@admin.action(description="Заблокировать выбранных пользователей")
def block_users(modeladmin, request, queryset):
    queryset.update(is_blocked=True)


class HasSessionFilter(admin.SimpleListFilter):
    title = "Наличие сессии"
    parameter_name = "has_session"

    def lookups(self, request, model_admin):
        return (("yes", "Есть"), ("no", "Нет"))

    def queryset(self, request, qs):
        v = self.value()
        if v == "yes":
            return qs.filter(sessions__isnull=False).distinct()
        if v == "no":
            return qs.filter(sessions__isnull=True)
        return qs


class UserAdmin(admin.ModelAdmin):
    inlines = [UserQuestionnaireAnswerInline, UserQuestionnaireSessionInline]
    # model = models.User
    list_display = "pk", "first_name", "telegram_id", "is_blocked", "phone_number"
    list_filter = ("is_blocked", "is_interviewed", "sessions__status", HasSessionFilter)
    search_fields = (
        "telegram_username",
        "telegram_id",
        "first_name",
    )
    readonly_fields = ("password", "username", "last_login")
    actions = (
        mail_users_than_delete,
        block_users,
        mail_users_waiting_for_contact,
    )
    fieldsets = (
        (
            ("Telegram / Custom fields"),
            {
                "fields": (
                    "telegram_id",
                    "telegram_username",
                    "phone_number",
                    "is_interviewed",
                    "is_blocked",
                ),
            },
        ),
        (
            ("Personal info"),
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                ),
            },
        ),
        (
            ("Permissions"),
            {
                "classes": ("collapse",),
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            ("Important dates"),
            {
                "classes": ("collapse",),
                "fields": (
                    "last_login",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
        (
            ("AbstractUser fields"),
            {
                "classes": ("collapse",),  # 🔥 expandable
                "fields": (
                    "username",
                    "password",
                ),
            },
        ),
    )
    readonly_fields = ("created_at", "updated_at")


admin.site.register(models.User, UserAdmin)
