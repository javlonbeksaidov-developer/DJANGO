from django.shortcuts import render
from django.views.generic import TemplateView


class CategoriesView(TemplateView):
    template_name = "dorilar/categories.html"


class MedicinesView(TemplateView):
    template_name = "dorilar/medicines.html"
