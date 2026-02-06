from django.contrib import admin
from . import models


class QuestionnaireAnswerModelAdmin(admin.ModelAdmin):
    list_display = ["questionnaire", "text", "is_correct"]


class QuestionnaireAnswerInline(admin.TabularInline):
    model = models.QuestionnaireAnswer
    extra = 0
    readonly_fields = ("created_at", "updated_at")
    # fields = ("questionnaire")


# Register your models here.
class QuestionnaireModelAdmin(admin.ModelAdmin):
    inlines = [
        QuestionnaireAnswerInline,
    ]
    list_display = ["name", "is_draft", "created_at", "updated_at"]


admin.site.register(models.Questionnaire, QuestionnaireModelAdmin)
# admin.site.register(models.QuestionnaireAnswer, QuestionnaireAnswerModelAdmin)
