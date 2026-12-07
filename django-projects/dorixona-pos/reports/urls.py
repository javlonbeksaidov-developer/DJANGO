from django.urls import path

from .views import (
    ExpensesView,
    ReportCreate,
    ReportDelete,
    ReportsView,
    ReportUpdate,
)

app_name = "reports"

urlpatterns = [
    path("", ReportsView.as_view(), name="report"),
    path("expenses/", ExpensesView.as_view(), name="expense"),
    path("expenses/create/", ReportCreate.as_view(), name="create"),
    path("expenses/<int:pk>/edit/", ReportUpdate.as_view(), name="update"),
    path("expenses/<int:pk>/delete/", ReportDelete.as_view(), name="delete"),
]