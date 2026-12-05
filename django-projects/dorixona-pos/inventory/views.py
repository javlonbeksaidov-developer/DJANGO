from django.shortcuts import render
from django.views.generic import TemplateView


class InventoryView(TemplateView):
    template_name = "inventory/inventory.html"


class MovesView(TemplateView):
    template_name = "inventory/moves.html"
