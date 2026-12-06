from django.urls import path

from .views import (
    CategoriesView,
    CategoryCreate,
    CategoryDelete,
    CategoryUpdate,
    MedicineCreate,
    MedicineDelete,
    MedicinesView,
    MedicineUpdate,
)

app_name = "dorilar"

urlpatterns = [
    path("categories/", CategoriesView.as_view(), name="category"),
    path("categories/create/", CategoryCreate.as_view(), name="category_create"),
    path(
        "categories/<int:pk>/update/", CategoryUpdate.as_view(), name="category_update"
    ),
    path(
        "categories/<int:pk>/delete/", CategoryDelete.as_view(), name="category_delete"
    ),
    path("medicines/", MedicinesView.as_view(), name="dori"),
    path("medicines/create/", MedicineCreate.as_view(), name="medicine_create"),
    path(
        "medicines/<int:pk>/update/", MedicineUpdate.as_view(), name="medicine_update"
    ),
    path(
        "medicines/<int:pk>/delete/", MedicineDelete.as_view(), name="medicine_delete"
    ),
]
