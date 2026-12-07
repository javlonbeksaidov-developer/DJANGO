from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, TemplateView

from dorilar.models import Category, Dorilar

from .models import CheckItem, Receipt, Sale


def get_or_create_active_receipt(user):
    receipt = (
        Receipt.objects.filter(cashier=user, status=False)
        .order_by("-created_at")
        .first()
    )
    if not receipt:
        receipt = Receipt.objects.create(
            name=f"CH-{Receipt.objects.count() + 1001}",
            cashier=user,
        )
    return receipt


class PosView(LoginRequiredMixin, ListView):
    model = Dorilar
    template_name = "pos/pos.html"
    context_object_name = "dorilar"

    def get_queryset(self):
        queryset = super().get_queryset()

        cat_id = self.request.GET.get("cat", "").strip()
        search_query = self.request.GET.get("q", "").strip()

        if cat_id:
            queryset = queryset.filter(category_id=cat_id)

        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(generic_name__icontains=search_query)
                | Q(barcode__icontains=search_query)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["category"] = Category.objects.all()
        context["selected_cat"] = self.request.GET.get("cat", "")
        context["search_query"] = self.request.GET.get("q", "")

        receipt = get_or_create_active_receipt(self.request.user)
        context["receipt"] = receipt

        items = list(
            receipt.items.select_related("dori").annotate(
                line_total=F("amount") * F("unit_price")
            )
        )
        total_sum = sum((item.line_total for item in items), Decimal("0.00"))

        last_sale = (
            Sale.objects.filter(receipt__cashier=self.request.user)
            .select_related("receipt", "receipt__cashier")
            .prefetch_related("receipt__items__dori")
            .order_by("-created_at")
            .first()
        )
        last_sale_items = []
        if last_sale:
            for it in last_sale.receipt.items.all():
                last_sale_items.append({
                    "name": f"{it.dori.name} {it.dori.dosage}".strip(),
                    "amount": it.amount,
                    "unit_price": it.unit_price,
                    "line_total": it.amount * it.unit_price,
                })

        context["check_items"] = items
        context["total_sum"] = total_sum
        context["pay_types"] = Sale.PayType.choices
        context["last_sale"] = last_sale
        context["last_sale_items"] = last_sale_items
        return context


class PosAddItemView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, dori_id):
        dori = get_object_or_404(
            Dorilar.objects.select_for_update(), pk=dori_id, is_active=True
        )
        if dori.amount < 1:
            messages.warning(request, f"{dori.name} omborda qolmagan.")
            return redirect(request.META.get("HTTP_REFERER", "pos:pos"))

        receipt = get_or_create_active_receipt(request.user)

        dori.amount -= 1
        dori.save(update_fields=["amount"])

        item, created = CheckItem.objects.get_or_create(
            receipt=receipt,
            dori=dori,
            defaults={"amount": 1, "unit_price": dori.price},
        )
        if not created:
            item.amount += 1
            item.save(update_fields=["amount"])

        return redirect(request.META.get("HTTP_REFERER", "pos:pos"))


class PosItemActionView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, item_id, action):
        receipt = get_or_create_active_receipt(request.user)
        item = get_object_or_404(
            CheckItem.objects.select_related("dori"), pk=item_id, receipt=receipt
        )
        dori = Dorilar.objects.select_for_update().get(pk=item.dori_id)

        if action == "inc":
            if dori.amount < 1:
                messages.warning(request, f"Maksimal qoldiq tugadi ({dori.name}).")
            else:
                dori.amount -= 1
                dori.save(update_fields=["amount"])
                item.amount += 1
                item.save(update_fields=["amount"])

        elif action == "dec":
            dori.amount += 1
            dori.save(update_fields=["amount"])
            if item.amount > 1:
                item.amount -= 1
                item.save(update_fields=["amount"])
            else:
                item.delete()

        elif action == "del":
            dori.amount += item.amount
            dori.save(update_fields=["amount"])
            item.delete()

        return redirect(request.META.get("HTTP_REFERER", "pos:pos"))


class PosClearReceiptView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request):
        receipt = get_or_create_active_receipt(request.user)
        for item in receipt.items.select_related("dori"):
            dori = Dorilar.objects.select_for_update().get(pk=item.dori_id)
            dori.amount += item.amount
            dori.save(update_fields=["amount"])
        receipt.items.all().delete()
        return redirect("pos:pos")


class PosCheckoutView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request):
        receipt = get_or_create_active_receipt(request.user)
        items = list(receipt.items.select_related("dori"))

        if not items:
            messages.warning(request, "Chek bo‘sh, to‘lov amalga oshirilmadi.")
            return redirect("pos:pos")

        total_price = sum(
            (item.amount * item.unit_price for item in items), Decimal("0.00")
        )

        pay_type = request.POST.get("pay_type", Sale.PayType.CASH)
        if pay_type not in Sale.PayType.values:
            pay_type = Sale.PayType.CASH

        Sale.objects.create(
            receipt=receipt,
            total_price=total_price,
            pay_type=pay_type,
        )

        receipt.status = True
        receipt.sold = timezone.now()
        receipt.save(update_fields=["status", "sold"])

        return redirect(f"{redirect('pos:pos').url}#chek")


class SalesView(TemplateView):
    template_name = "pos/sales.html"


class ReturnsView(TemplateView):
    template_name = "pos/returns.html"