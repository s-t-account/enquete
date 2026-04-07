from django.urls import path, include
from .views import (
    CreateMainView, 
    CreateNewQuestionView, 
    CreateEditView,
    CreateDetailAddView, 
    CreateChoiceAddView,
    CreateQuestionDeleteView,
    CreateDetailDeleteView,
    CreateChoiceDeleteView
)

app_name = "Create"

urlpatterns = [
    path('main/', CreateMainView.as_view(), name="create_main"),
    path('edit/new/question/', CreateNewQuestionView.as_view(), name="create_new"),
    path('edit/<str:url_token>/', CreateEditView.as_view(), name="create_edit"),
    path(
        'edit/<str:url_token>/<str:component_name>/add/detail/',
        CreateDetailAddView.as_view(),
        name='create_add_detail'
    ),
    path(
        'edit/<str:url_token>/<int:detail_id>/add/choice/',
        CreateChoiceAddView.as_view(),
        name='create_add_choice'
    ),
    path(
        'edit/<str:url_token>/delete/question/',
        CreateQuestionDeleteView.as_view(),
        name='create_delete_question'
    ),
    path(
        'edit/<str:url_token>/<int:detail_id>/delete/detail/',
        CreateDetailDeleteView.as_view(),
        name='create_delete_detail'
    ),
    path('edit/<str:url_token>/<int:choice_id>/delete/choice/',
        CreateChoiceDeleteView.as_view(),
        name='create_delete_choice'
    ),

    path('result/', include('Result.urls', namespace='Result')),
]