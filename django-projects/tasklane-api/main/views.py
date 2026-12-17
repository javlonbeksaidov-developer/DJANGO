from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView

from .models import Category, Task
from .serializer import CategorySerializer, TaskSerailizer


class CategoryView(ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryActionView(RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class TaskView(ListCreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer
    filter_backends = [DjangoFilterBackend, SearchFilter]  # noqa: RUF012
    filter_fields = ["title", "status", "category"]  # noqa: RUF012
    search_fields = ["title"]  # noqa: RUF012


class TaskActionView(RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerailizer
