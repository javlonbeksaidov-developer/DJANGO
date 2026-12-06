from django.urls import path

from .views import AuditView, ExpensesView, ReportsView

app_name = "reports"

urlpatterns = [
    path("", ReportsView.as_view(), name="report"),
    path("audits/", AuditView.as_view(), name="audit"),
    path("expenses/", ExpensesView.as_view(), name="expense"),
]
