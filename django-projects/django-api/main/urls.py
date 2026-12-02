from django.urls import path

from .views import task_create, tasks_view

urlpatterns = [
    path("tasks/list/", tasks_view, name="tasks"),
    path("tasks/create/", task_create, name="create"),
]
