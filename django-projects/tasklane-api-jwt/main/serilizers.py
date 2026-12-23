from rest_framework import serializers

from .models import Task, TaskCategory


class TaskCategorySerilizer(serializers.ModelSerializer):
    class Meta:
        model = TaskCategory
        fields = ("id", "name", "created_at")
        read_only_fields = ("id", "created_at")


class TaskSerilizer(serializers.ModelSerializer):
    category = TaskCategorySerilizer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=TaskCategory.objects.all(), source="category", write_only=True
    )

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "status",
            "created_at",
            "category",
            "category_id",
        )
        read_only_fields = ("id", "created_at")
