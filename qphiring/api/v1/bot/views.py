from rest_framework import views, generics, response, status, serializers
from bot import models as m
from users import models as users_m
from api.v1 import permissions as p
from django.shortcuts import get_object_or_404
import api.v1.bot.serializers as s
from django.utils import timezone


class GetQuestionnaireAPIView(generics.RetrieveAPIView):
    permission_classes = [p.TelegramBotPermission]
    queryset = m.Questionnaire.objects.filter(is_draft=False)
    serializer_class = s.QuestionnaireSerializer
    lookup_field = "ordering"


class CreateUserPollAnswerAPIView(views.APIView):
    permission_classes = [p.TelegramBotPermission]

    def post(
        self,
        request,
    ):
        print(request.data)
        serializer = s.ValidateUserPollAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data
        try:
            questionnaire = m.Questionnaire.objects.get(
                ordering=validated_data["questionnaire_id"]
            )
            user = users_m.User.objects.get(telegram_id=validated_data["telegram_id"])
            session = user.sessions.all().first()
            if not session:
                raise serializers.ValidationError("Сессия не найдена")
            if session.questionnaire.ordering != questionnaire.ordering:
                raise serializers.ValidationError("Это не текущий вопрос сессии")
            if (
                validated_data["answer_id"] is None
                and validated_data["open_ended_answer"] is None
            ):
                return response.Response(
                    data={
                        "message": "answer_id or open_ended_answer is required",
                        "ok": False,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if (
                not questionnaire.is_open_ended_question
                and validated_data["answer_id"] is None
            ):
                return response.Response(
                    data={
                        "message": "answer_id is required",
                        "ok": False,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if questionnaire.is_open_ended_question:
                is_correct = True
                answer = validated_data["open_ended_answer"]
                m.UserQuestionnaireAnswer.objects.create(
                    user=user,
                    questionnaire_answers=answer,
                    # questionnaire_answer=answer,
                )
            else:
                answers = list(questionnaire.answers.order_by("ordering"))
                idx = validated_data["answer_id"]
                if idx < 0 or idx >= len(answers):
                    raise serializers.ValidationError("Некорректный индекс ответа")
                answer = answers[idx]
                m.UserQuestionnaireAnswer.objects.create(
                    user=user,
                    questionnaire_answers=answer.text,
                    # questionnaire_answer=answer,
                )
                is_correct = answer.is_correct
            if is_correct:
                next_questionnaire = (
                    m.Questionnaire.objects.filter(
                        ordering__gt=questionnaire.ordering, is_draft=False
                    )
                    .order_by("ordering")
                    .first()
                )
                if next_questionnaire:
                    session.questionnaire = next_questionnaire
                    session.current_ordering = next_questionnaire.ordering
                    session.save()
                    return response.Response(
                        data={
                            "message": "Answer is correct, moving to next question",
                            "ok": True,
                            "status_code": "moving_to_next_question",
                            "next_questionnaire": next_questionnaire.ordering,
                        },
                        status=status.HTTP_200_OK,
                    )
                else:
                    session.is_finished = True
                    session.finished_at = timezone.now()
                    session.status = users_m.UserQuestionnaireSession.STATUS_CHOICES.waiting_for_answer_1
                    user.is_interviewed = True
                    session.save()
                    user.save()
                    return response.Response(
                        data={
                            "message": "Answer is correct, questionnaire is finished",
                            "ok": True,
                            "status_code": "finished",
                        },
                        status=status.HTTP_200_OK,
                    )
            else:
                session.is_finished = True
                session.finished_at = timezone.now()
                session.status = (
                    users_m.UserQuestionnaireSession.STATUS_CHOICES.FINISHED
                )
                user.is_interviewed = True
                user.is_blocked = True
                session.reply_text = (
                    questionnaire.incorrect_answer_text
                    if questionnaire.incorrect_answer_text
                    else "Вы заблокированы"
                )
                user.save()
                session.save()
                return response.Response(
                    data={
                        "message": "Answer is incorrect, questionnaire is finished",
                        "ok": True,
                        "status_code": "finished_incorrect",
                        "reply_text": session.reply_text,
                    },
                    status=status.HTTP_200_OK,
                )
        except m.Questionnaire.DoesNotExist:
            return response.Response(
                data={
                    "message": "Questionnaire does not exist",
                    "ok": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        except users_m.User.DoesNotExist:
            return response.Response(
                data={
                    "message": "User does not exist",
                    "ok": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )


class AnswerForPostFirstQuestion(views.APIView):
    permission_classes = [p.TelegramBotPermission]

    def post(self, request):
        telegram_id = request.data.get("telegram_id")
        s_status = request.data.get("status")
        if not telegram_id:
            return response.Response(
                data={
                    "message": "telegram_id is required",
                    "ok": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not s_status:
            return response.Response(
                data={
                    "message": "status is required",
                    "ok": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        if str(s_status).lower() in {"t", "y", "yes", "true", "on", "1", 1, True}:
            s_status = True
        elif str(s_status).lower() in {
            "f",
            "n",
            "no",
            "false",
            "off",
            "0",
            0,
            0.0,
            False,
        }:
            s_status = False
        else:
            return response.Response(
                {"message": "Invalid status", "ok": False}, status=400
            )
        try:
            user = users_m.User.objects.get(telegram_id=telegram_id)
            session = user.sessions.all().first()
            if (
                session.status
                != users_m.UserQuestionnaireSession.STATUS_CHOICES.waiting_for_answer_1
            ):
                return response.Response(
                    data={
                        "message": "Session is not waiting for answer 1",
                        "ok": False,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if s_status:
                session.status = (
                    users_m.UserQuestionnaireSession.STATUS_CHOICES.waiting_for_answer_2
                )
                session.save()
                return response.Response(
                    data={
                        "message": "Session status updated",
                        "ok": True,
                    }
                )
            else:
                session.status = (
                    users_m.UserQuestionnaireSession.STATUS_CHOICES.FINISHED
                )
                session.is_finished = True
                session.finished_at = timezone.now()
                user.is_interviewed = True
                user.is_blocked = True
                session.reply_text = """
Маълумотларингизни сақлаб олдик

Вакансияга қизиқиш билдирганингиз учун раҳмат!😊
"""
                session.save()
                user.save()
                return response.Response(
                    data={
                        "message": "Session status updated",
                        "ok": True,
                    },
                    status=status.HTTP_200_OK,
                )
        except users_m.User.DoesNotExist:
            return response.Response(
                data={
                    "message": "User does not exist",
                    "ok": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )


def parse_bool(v):
    if isinstance(v, bool):
        return v
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return bool(v)
    if isinstance(v, str):
        s = v.strip().lower()
        if s in ("true", "1", "yes", "y", "ok", "да"):
            return True
        if s in ("false", "0", "no", "n", "cancel", "нет"):
            return False
    return None


class AnswerForPostSecondQuestion(views.APIView):
    permission_classes = [p.TelegramBotPermission]

    def post(self, request):
        telegram_id = request.data.get("telegram_id")
        phone_number = request.data.get("phone_number")
        raw_status = request.data.get("status")
        is_ok = parse_bool(raw_status)

        if not telegram_id:
            return response.Response(
                {"message": "telegram_id is required", "ok": False},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if is_ok is None:
            return response.Response(
                {"message": "status must be boolean (true/false)", "ok": False},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if is_ok and not phone_number:
            return response.Response(
                {"message": "phone_number is required when status=true", "ok": False},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = users_m.User.objects.get(telegram_id=telegram_id)
        except users_m.User.DoesNotExist:
            return response.Response(
                {"message": "User does not exist", "ok": False},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # берем активную сессию, если нет — последнюю
        session = (
            user.sessions.filter(is_finished=False).order_by("-started_at").first()
            or user.sessions.order_by("-started_at").first()
        )
        if not session:
            return response.Response(
                {"message": "Session not found", "ok": False},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            session.status
            != users_m.UserQuestionnaireSession.STATUS_CHOICES.waiting_for_answer_2
        ):
            return response.Response(
                data={
                    "message": "Session is not waiting for answer 2",
                    "ok": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_interviewed = True

        session.status = users_m.UserQuestionnaireSession.STATUS_CHOICES.FINISHED
        session.is_finished = True
        session.finished_at = timezone.now()

        if is_ok:
            user.phone_number = phone_number
            session.reply_text = (
                "✅ Контактларингиз қабул қилинди.\n\n🥰 Сизга тез орада боғланамиз."
            )
            user.save()
            session.save()
            return response.Response(
                {"message": "User phone number updated", "ok": True},
                status=status.HTTP_200_OK,
            )
        else:
            user.phone_number = None
            user.is_blocked = True
            session.reply_text = "Маълумотларингизни сақлаб олдик\n\nВакансияга қизиқиш билдирганингиз учун раҳмат!😊"
            user.save()
            session.save()
            # это не ошибка запроса, просто отказ
            return response.Response(
                {"message": "User blocked", "ok": True},
                status=status.HTTP_200_OK,
            )
