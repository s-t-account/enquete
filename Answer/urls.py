from django.urls import path
from .views import (
    AnswerMainView,
    AnswerSuccessView
)

app_name = "Answer"

urlpatterns = [
    path('<str:url_token>/', AnswerMainView.as_view(), name="answer_main"),
    path('<str:url_token>/success', AnswerSuccessView.as_view(), name="answer_success"),
]