from django.urls import path

from .views import (
    CategoryActionView,
    CategoryView,
    TaskActionView,
    TaskCreateView,
    TaskListView,
)

app_name = "main"

urlpatterns = [
    path("category/", CategoryView.as_view(), name="ctg-list-create"),
    path("category/action/<int:pk>/", CategoryActionView.as_view(), name="ctg-actions"),
    path("tasks/", TaskListView.as_view(), name="task-list"),
    path("task-create/", TaskCreateView.as_view(), name="task-create"),
    path("task/action/<int:pk>/", TaskActionView.as_view(), name="task-actions"),
]
