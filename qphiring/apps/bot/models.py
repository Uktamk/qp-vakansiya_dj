from django.db import models


# Create your models here.
class Questionnaire(models.Model):
    ordering = models.PositiveSmallIntegerField(default=100, unique=True)
    name = models.CharField(max_length=100)
    question = models.TextField(max_length=5000)
    incorrect_answer_text = models.TextField(max_length=5000, blank=True, null=True)
    is_open_ended_question = models.BooleanField(default=False)
    url_needed = models.BooleanField(default=False)
    is_draft = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Опрос"
        verbose_name_plural = "Опросы"
        ordering = ["ordering"]

    def __str__(self):
        return self.name


class QuestionnaireAnswer(models.Model):
    questionnaire = models.ForeignKey(
        "Questionnaire", on_delete=models.CASCADE, related_name="answers"
    )
    ordering = models.PositiveSmallIntegerField(default=100)
    text = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)
    # is_open_ended_question = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
        ordering = ["ordering"]

    def __str__(self):
        return self.text


class UserQuestionnaireAnswer(models.Model):
    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="questionnaire_answers"
    )
    questionnaire_answers = models.TextField(
        verbose_name="Ответы", blank=True, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
