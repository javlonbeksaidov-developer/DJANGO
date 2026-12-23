from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.generics import (
    CreateAPIView,
    DestroyAPIView,
    ListAPIView,
    ListCreateAPIView,
    RetrieveAPIView,
    RetrieveDestroyAPIView,
    RetrieveUpdateAPIView,
    RetrieveUpdateDestroyAPIView,
    UpdateAPIView,
)
from rest_framework.views import APIView  # noqa: F401

from .models import Task, TaskCategory
from .serilizers import TaskCategorySerilizer, TaskSerilizer


class TaskCategoryView(ListCreateAPIView):
    queryset = TaskCategory.objects.all()
    serializer_class = TaskCategorySerilizer


class CategoryActionsView(RetrieveUpdateDestroyAPIView):
    queryset = TaskCategory.objects.all()
    serializer_class = TaskCategorySerilizer


class TaskView(ListCreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerilizer
    filter_backends = [DjangoFilterBackend, SearchFilter]  # noqa: RUF012
    filterset_fields = ("category", "status")
    search_fields = ("title__icontains")


class TaskActionsView(RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerilizer
