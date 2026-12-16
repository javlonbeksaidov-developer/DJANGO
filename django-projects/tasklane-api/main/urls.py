from django.urls import path

from .views import CategoryActionView, CategoryView, TaskActionView, TaskView

app_name = "main"

urlpatterns = [
    path("category/", CategoryView.as_view(), name="ctg-list-create"),
    path("category/action/<int:pk>/", CategoryActionView.as_view(), name="ctg-actions"),
    path("tasks/", TaskView.as_view(), name="task-list-create"),
    path("task/action/<int:pk>/", TaskActionView.as_view(), name="task-actions"),
]
