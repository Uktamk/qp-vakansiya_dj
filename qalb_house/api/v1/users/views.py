from rest_framework import views, generics, response, status
from users import models as m
from bot import models as bot_models
from api.v1 import permissions as p
from django.shortcuts import get_object_or_404
import api.v1.users.serializers as s


class CreateUserAPIView(views.APIView):
    permission_classes = [p.TelegramBotPermission]

    def get(self, request):
        telegram_id = request.query_params.get("telegram_id")
        if not telegram_id:
            return response.Response(
                data={
                    "message": "telegram_id is required",
                    "ok": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = get_object_or_404(m.User, telegram_id=telegram_id)
        return response.Response(
            data=s.UserSerializer(user).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        data = request.data
        serializer = s.ValidateUserCreating(data=data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data
        telegram_id = validated_data["telegram_id"]
        user, created = m.User.objects.update_or_create(
            telegram_id=telegram_id,
            defaults={
                "first_name": validated_data["first_name"],
                "telegram_username": validated_data["telegram_username"],
            },
        )
        if created:
            try:
                questionnaire = (
                    bot_models.Questionnaire.objects.filter(is_draft=False)
                    .order_by("ordering")
                    .first()
                )
            except bot_models.Questionnaire.DoesNotExist:
                return response.Response(
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            m.UserQuestionnaireSession.objects.create(
                user=user,
                questionnaire=questionnaire,
                current_ordering=questionnaire.ordering,
            )
            # session.save()
        user_serializer = s.UserSerializer(user)
        return response.Response(
            data={
                "message": "User created" if created else "User updated",
                "ok": True,
                "user": user_serializer.data,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )
