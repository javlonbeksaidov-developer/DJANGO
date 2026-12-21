from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import BasePermission, IsAdminUser

from .models import Category, Task
from .serializer import CategorySerializer, TaskSerailizer


class IsSuperUser(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_superuser)


class CategoryView(ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryActionView(RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class TaskListView(ListAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer
    filter_backends = [DjangoFilterBackend, SearchFilter]  # noqa: RUF012
    filter_fields = ["title", "status", "category"]  # noqa: RUF012
    search_fields = ["title"]  # noqa: RUF012


class TaskCreateView(CreateAPIView):
    permission_classes = [IsAdminUser]  # noqa: RUF012
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer


class TaskActionView(RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer
