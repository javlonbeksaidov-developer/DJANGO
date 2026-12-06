from django.urls import path

from .views import CategoriesView, MedicinesView

app_name = "dorilar"

urlpatterns = [
    path("categories/", CategoriesView.as_view(), name="category"),
    path("medicines/", MedicinesView.as_view(), name="dori"),
]