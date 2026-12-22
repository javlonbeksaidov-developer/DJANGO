from django.urls import path

from .views import (
    CategoryCreateView,
    CategoryDeleteView,
    CategoryDetailView,
    CategoryListView,
    CategoryUpdateView,
    TaskCreateView,
    TaskDeleteView,
    TaskDetailView,
    TaskListView,
    TaskUpdateView,
)

app_name = "main"


urlpatterns = [
    path("category/create", CategoryCreateView.as_view(), name="ctg-create"),
    path("category/list", CategoryListView.as_view(), name="ctg-list"),
    path("category/detail/<int:pk>", CategoryDetailView.as_view, name="ctg-detail"),
    path("category/update/<int:pk>", CategoryUpdateView.as_view(), name="ctg-update"),
    path("category/delete/<int:pk>", CategoryDeleteView.as_view(), name="ctg-delete"),
    path("task/create", TaskCreateView.as_view(), name="task-create"),
    path("task/list", TaskListView.as_view(), name="task-list"),
    path("task/detail/<int:pk>", TaskDetailView.as_view, name="task-detail"),
    path("task/update/<int:pk>", TaskUpdateView.as_view(), name="task-update"),
    path("task/delete/<int:pk>", TaskDeleteView.as_view(), name="task-delete"),
]
