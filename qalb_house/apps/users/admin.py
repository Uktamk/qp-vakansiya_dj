from django.contrib import admin
from . import models
from bot import models as bot_models
from django.utils.html import format_html


class UserQuestionnaireAnswerInline(admin.TabularInline):
    model = bot_models.UserQuestionnaireAnswer
    extra = 0
    readonly_fields = (
        # "user",
        "questionnaire_answer",
        # "is_correct",
        "created_at",
    )
    # raw_id_fields = ("user",)

    # def is_correct_icon(self, obj):
    #     if obj.questionnaire_answer and obj.questionnaire_answer.is_correct:
    #         return format_html('<span style="color:green;">{}</span>', "✔")
    #     return format_html('<span style="color:red;">{}</span>', "✘")

    # is_correct_icon.boolean = True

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

    has_add_permission = lambda self, request, obj: False
    has_change_permission = lambda self, request, obj: False
    has_delete_permission = lambda self, request, obj: False


class UserAdmin(admin.ModelAdmin):
    inlines = [UserQuestionnaireAnswerInline, UserQuestionnaireSessionInline]
    # model = models.User
    list_display = "pk", "first_name", "telegram_id", "is_blocked", "phone_number"
    list_filter = (
        "is_blocked",
        "is_interviewed",
        "sessions__status"
    )
    search_fields = ("telegram_username", "telegram_id", "first_name",)
    readonly_fields = ("password", "username", "last_login")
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
