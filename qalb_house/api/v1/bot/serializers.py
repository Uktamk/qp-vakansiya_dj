from rest_framework import serializers
from bot import models as m


class QuestionnaireAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = m.QuestionnaireAnswer
        fields = [
            "ordering",
            "text",
            "is_correct",
        ]


class QuestionnaireSerializer(serializers.ModelSerializer):
    answers = QuestionnaireAnswerSerializer(
        many=True,
    )

    class Meta:
        model = m.Questionnaire
        fields = ["id", "ordering", "question", "incorrect_answer_text", "answers"]


class ValidateUserPollAnswerSerializer(serializers.Serializer):
    telegram_id = serializers.CharField()
    questionnaire_id = serializers.IntegerField()
    answer_id = serializers.IntegerField()
