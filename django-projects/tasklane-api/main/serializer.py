from rest_framework import serializers

from .models import Category, Task


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "created_at"]  # noqa: RUF012
        read_only_fields = ["id", "created_at"]  # noqa: RUF012


class TaskSerailizer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset = Category.objects.all(),
        source = "category",
        write_only = True
    )

    class Meta:
        model = Task
        fields = ["id", "title", "description", "status", "category", "created_at"]  # noqa: RUF012
        read_only_fields = ["id", "created_at"]  # noqa: RUF012
