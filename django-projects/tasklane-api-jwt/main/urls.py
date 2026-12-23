from django.urls import path

from .views import *

urlpatterns = [
    path("tasks/", TaskView.as_view()),
    path(
        "task-actions/<int:pk>",
        TaskActionsView.as_view(),
    ),
    # Category APIs
    path("category/", TaskCategoryView.as_view()),
    path("category-actions/<int:pk>", CategoryActionsView.as_view()),
]
