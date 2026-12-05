from django.shortcuts import render
from django.views.generic import TemplateView


class ReportsView(TemplateView):
    template_name = "reports/reports.html"


class AuditView(TemplateView):
    template_name = "reports/audit.html"


class ExpensesView(TemplateView):
    template_name = "reports/expenses.html"
