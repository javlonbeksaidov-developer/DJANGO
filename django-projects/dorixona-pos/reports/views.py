import csv
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import DecimalField, ExpressionWrapper, F, Q, Sum
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    TemplateView,
    UpdateView,
)

from pos.models import CheckItem, Sale

from .models import Reports

REPORT_FIELDS = ["name", "summa", "date", "description"]


class ReportsView(LoginRequiredMixin, TemplateView):
    template_name = "reports/reports.html"

    def get_date_range(self):
        today = timezone.localdate()
        default_start = today - timedelta(days=6)

        start_date = (
            parse_date(self.request.GET.get("start", "").strip()) or default_start
        )
        end_date = parse_date(self.request.GET.get("end", "").strip()) or today

        if start_date > end_date:
            start_date, end_date = end_date, start_date
        return start_date, end_date

    def build_report_data(self, start_date, end_date):
        sales_by_day = {}
        for s in (
            Sale.objects.filter(created_at__date__range=(start_date, end_date))
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(revenue=Sum("total_price"))
        ):
            sales_by_day[s["day"]] = {
                "revenue": s["revenue"] or Decimal("0.00"),
                "receipts": 0,
            }

        for s in Sale.objects.filter(created_at__date__range=(start_date, end_date)):
            day = timezone.localtime(s.created_at).date()
            if day in sales_by_day:
                sales_by_day[day]["receipts"] += 1

        cost_by_day = {}
        sold_items = (
            CheckItem.objects.filter(
                receipt__status=True,
                receipt__sold__date__range=(start_date, end_date),
            )
            .select_related("dori", "receipt")
            .annotate(
                cost=ExpressionWrapper(
                    F("amount") * F("dori__original_price"),
                    output_field=DecimalField(max_digits=12, decimal_places=2),
                )
            )
        )
        for item in sold_items:
            day = (
                timezone.localtime(item.receipt.sold).date()
                if item.receipt.sold
                else None
            )
            if day:
                cost_by_day[day] = cost_by_day.get(day, Decimal("0.00")) + (
                    item.cost or Decimal("0.00")
                )

        expense_by_day = {}
        for exp in (
            Reports.objects.filter(date__range=(start_date, end_date))
            .values("date")
            .annotate(total=Sum("summa"))
        ):
            expense_by_day[exp["date"]] = exp["total"] or Decimal("0.00")

        rows = []
        total_revenue = Decimal("0.00")
        total_cost = Decimal("0.00")
        total_expense = Decimal("0.00")

        current = end_date
        while current >= start_date:
            rev = sales_by_day.get(current, {}).get("revenue", Decimal("0.00"))
            rcpts = sales_by_day.get(current, {}).get("receipts", 0)
            cst = cost_by_day.get(current, Decimal("0.00"))
            exp = expense_by_day.get(current, Decimal("0.00"))
            profit = rev - cst - exp

            rows.append(
                {
                    "date": current,
                    "receipts": rcpts,
                    "revenue": rev,
                    "cost": cst,
                    "expense": exp,
                    "profit": profit,
                }
            )

            total_revenue += rev
            total_cost += cst
            total_expense += exp
            current -= timedelta(days=1)

        return {
            "rows": rows,
            "total_revenue": total_revenue,
            "total_cost": total_cost,
            "total_expense": total_expense,
            "net_profit": total_revenue - total_cost - total_expense,
        }

    def get(self, request, *args, **kwargs):
        start_date, end_date = self.get_date_range()
        data = self.build_report_data(start_date, end_date)

        if request.GET.get("export") == "csv":
            response = HttpResponse(content_type="text/csv; charset=utf-8")
            response["Content-Disposition"] = (
                f'attachment; filename="report_{start_date}_{end_date}.csv"'
            )
            response.write("\ufeff")

            writer = csv.writer(response)
            writer.writerow(
                ["Sana", "Cheklar", "Tushum", "Tannarx", "Xarajat", "Foyda"]
            )
            for r in data["rows"]:
                writer.writerow(
                    [
                        r["date"].strftime("%Y-%m-%d"),
                        r["receipts"],
                        r["revenue"],
                        r["cost"],
                        r["expense"],
                        r["profit"],
                    ]
                )
            return response

        context = self.get_context_data(
            start_date=start_date,
            end_date=end_date,
            report_data=data,
        )
        return self.render_to_response(context)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = kwargs.get("start_date")
        end_date = kwargs.get("end_date")
        if not start_date or not end_date:
            start_date, end_date = self.get_date_range()

        data = kwargs.get("report_data") or self.build_report_data(start_date, end_date)
        context["start_date"] = start_date.strftime("%Y-%m-%d")
        context["end_date"] = end_date.strftime("%Y-%m-%d")
        context.update(data)
        return context


class ExpensesView(LoginRequiredMixin, ListView):
    model = Reports
    template_name = "reports/expenses.html"
    context_object_name = "expenses"

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) | Q(description__icontains=q)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "").strip()
        context["today"] = timezone.localdate().strftime("%Y-%m-%d")
        return context


class ReportCreate(LoginRequiredMixin, CreateView):
    model = Reports
    fields = REPORT_FIELDS
    success_url = reverse_lazy("reports:expense")


class ReportUpdate(LoginRequiredMixin, UpdateView):
    model = Reports
    fields = REPORT_FIELDS
    success_url = reverse_lazy("reports:expense")


class ReportDelete(LoginRequiredMixin, DeleteView):
    model = Reports
    success_url = reverse_lazy("reports:expense")
