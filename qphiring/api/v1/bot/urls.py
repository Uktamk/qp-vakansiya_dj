from django.urls import path
from api.v1.bot import views

urlpatterns = [
    path(
        "questionnaires/get/<int:ordering>/",
        views.GetQuestionnaireAPIView.as_view(),
    ),
    path(
        "questionnaires/answer/create/",
        views.CreateUserPollAnswerAPIView.as_view(),
    ),
    path(
        "questionnaires/answer/post_question_1/",
        views.AnswerForPostFirstQuestion.as_view(),
    ),
    path(
        "questionnaires/answer/post_question_2/",
        views.AnswerForPostSecondQuestion.as_view(),
    ),
]
