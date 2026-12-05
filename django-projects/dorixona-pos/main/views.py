from django.shortcuts import render
from django.views.generic import TemplateView


class DashboardView(TemplateView):
    template_name = "main/dashboard.html"


class SettingsView(TemplateView):
    template_name = "main/settings.html"
