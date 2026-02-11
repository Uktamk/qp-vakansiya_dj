from rest_framework import serializers
from users import models as m
from ..bot import serializers as bot_serializers


class UserQuestionnaireSessionSerializer(serializers.ModelSerializer):
    # questionnaire = serializers.StringRelatedField()
    questionnaire = bot_serializers.QuestionnaireSerializer()

    class Meta:
        model = m.UserQuestionnaireSession
        fields = [
            "id",
            "questionnaire",
            "status",
            "current_ordering",
            "is_finished",
            "started_at",
            "reply_text",
            "finished_at",
        ]


class UserSerializer(serializers.ModelSerializer):
    session = serializers.SerializerMethodField()

    class Meta:
        model = m.User
        fields = [
            "telegram_id",
            "telegram_username",
            "session",
            "first_name",
            "phone_number",
            "is_interviewed",
            "is_blocked",
            "created_at",
            "updated_at",
        ]

    def get_session(self, obj):
        session = obj.sessions.order_by("-started_at").first()
        return UserQuestionnaireSessionSerializer(session).data if session else None


class ValidateUserCreating(serializers.Serializer):
    telegram_id = serializers.CharField()
    telegram_username = serializers.CharField()
    first_name = serializers.CharField()
