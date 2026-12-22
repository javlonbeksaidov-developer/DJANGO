from django_filters.rest_framework import DjangoFilterBackend  # noqa: F401
from rest_framework.filters import SearchFilter  # noqa: F401
from rest_framework.generics import (
    CreateAPIView,
    DestroyAPIView,
    ListAPIView,
    RetrieveAPIView,
    UpdateAPIView,
)

from .models import Category, Task
from .permissions import (
    IsAuthenticated,
    IsSuperAdminOrCashier,
    IsSuperUser,
)
from .serializer import CategorySerializer, TaskSerailizer


class CategoryCreateView(CreateAPIView):
    permission_classes = (IsSuperAdminOrCashier,)
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryListView(ListAPIView):
    # permission_classes = [IsAuthenticated]
    permission_classes = (IsAuthenticated,)
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryDetailView(RetrieveAPIView):
    permission_classes = (IsAuthenticated,)
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryUpdateView(UpdateAPIView):
    permission_classes = (IsSuperAdminOrCashier,)
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryDeleteView(DestroyAPIView):
    permission_classes = (IsSuperUser,)
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


# class TaskListView(ListAPIView):
#     queryset = Task.objects.all()
#     serializer_class = TaskSerailizer
#     filter_backends = [DjangoFilterBackend, SearchFilter]
#     filter_fields = ["title", "status", "category"]
#     search_fields = ["title"]


class TaskCreateView(CreateAPIView):
    permission_classes = (IsSuperAdminOrCashier,)
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer


class TaskListView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer


class TaskDetailView(RetrieveAPIView):
    permission_classes = (IsAuthenticated,)
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer


class TaskUpdateView(UpdateAPIView):
    permission_classes = (IsSuperAdminOrCashier,)
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer


class TaskDeleteView(DestroyAPIView):
    permission_classes = (IsSuperUser,)
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer
