from django import forms
from django.contrib import admin
from . import models
from django.db import models as django_models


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
    list_filter = [
        "is_draft",
        "is_open_ended_question",
    ]
    list_editable = [
        "ordering",
        "is_draft",
        "is_open_ended_question",
    ]
    list_display = (
        "name",
        "ordering",
        "is_draft",
        "is_open_ended_question",
        "created_at",
        "updated_at",
    )
    formfield_overrides = {
        django_models.IntegerField: {
            "widget": forms.NumberInput(attrs={"style": "width:80px;"})
        },
    }


admin.site.register(models.Questionnaire, QuestionnaireModelAdmin)
# admin.site.register(models.QuestionnaireAnswer, QuestionnaireAnswerModelAdmin)
