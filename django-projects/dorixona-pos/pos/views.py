from django.shortcuts import render
from django.views.generic import TemplateView


class PosView(TemplateView):
    template_name = "pos/pos.html"


class SalesView(TemplateView):
    template_name = "pos/sales.html"


class ReturnsView(TemplateView):
    template_name = "pos/returns.html"
