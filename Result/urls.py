from django.urls import path
from .views import (
    ResultMainView,
    ResultDashboardView
)

app_name = "Result"

urlpatterns = [
    path('<str:url_token>/<int:session_id>', ResultMainView.as_view(), name="result_main"),
    path('<str:url_token>/dashboard/', ResultDashboardView.as_view(), name="result_dashboard"),
]