from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    UpdateView,
)

from .models import Category, Dorilar


class CategoriesView(LoginRequiredMixin, ListView):
    model = Category
    template_name = "dorilar/categories.html"
    context_object_name = "category"


class CategoryCreate(LoginRequiredMixin, CreateView):
    model = Category
    template_name = "dorilar/categories.html"
    fields = ["name"]  # noqa: RUF012
    success_url = reverse_lazy("dorilar:category")


class CategoryUpdate(LoginRequiredMixin, UpdateView):
    model = Category
    template_name = "dorilar/categories.html"
    fields = ["name"]  # noqa: RUF012
    success_url = reverse_lazy("dorilar:category")


class CategoryDelete(LoginRequiredMixin, DeleteView):
    model = Category
    success_url = reverse_lazy("dorilar:category")


class MedicinesView(LoginRequiredMixin, ListView):
    model = Dorilar
    template_name = "dorilar/medicines.html"
    context_object_name = "dorilar"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.order_by("name")
        context["dosage_forms"] = Dorilar.DosageForm.choices
        return context


class MedicineCreate(LoginRequiredMixin, CreateView):
    model = Dorilar
    template_name = "dorilar/medicines.html"
    success_url = reverse_lazy("dorilar:dori")
    fields = [  # noqa: RUF012
        "name",
        "category",
        "dosage_form",
        "price",
        "amount",
        "barcode",
    ]


class MedicineUpdate(LoginRequiredMixin, UpdateView):
    model = Dorilar
    template_name = "dorilar/medicines.html"
    success_url = reverse_lazy("dorilar:dori")
    fields = [  # noqa: RUF012
        "name",
        "category",
        "dosage_form",
        "price",
        "amount",
        "barcode",
    ]


class MedicineDelete(LoginRequiredMixin, DeleteView):
    model = Dorilar
    success_url = reverse_lazy("dorilar:dori")
