from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView

from dorilar.models import Dorilar

from .models import Inventory


class InventoryView(LoginRequiredMixin, ListView):
    model = Inventory
    template_name = "inventory/inventory.html"
    context_object_name = "batches"

    def get_queryset(self):
        today = date.today()
        soon = today + timedelta(days=30)
        qs = Inventory.objects.select_related("dori").order_by("-created_at")
        for item in qs:
            if item.is_written_off or item.quantity == 0:
                item.status_label = "Hisobdan chiqarilgan"
                item.status_badge = "secondary"
            elif item.expiration_date and item.expiration_date < today:
                item.status_label = "Muddati o'tgan"
                item.status_badge = "danger"
            elif item.expiration_date and item.expiration_date <= soon:
                item.status_label = "30 kun ichida"
                item.status_badge = "warning"
            else:
                item.status_label = "Yaroqli"
                item.status_badge = "success"
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["dorilar"] = Dorilar.objects.filter(is_active=True).order_by("name")
        context["suppliers"] = [
            "Dori-Darmon",
            "Pharmsintez",
            "Nika Pharm",
            "Zdorovie Trade",
        ]
        return context


class InventoryCreate(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request):
        dori_id = request.POST.get("dori")
        part = request.POST.get("part", "").strip()
        quantity_raw = request.POST.get("quantity", "0").strip()
        exp_date = request.POST.get("expiration_date") or None
        price_raw = request.POST.get("purchase_price", "0").strip()

        dori = get_object_or_404(Dorilar, pk=dori_id)

        try:
            quantity = int(quantity_raw)
            if quantity <= 0:
                raise ValueError
        except ValueError:
            messages.error(request, "Miqdor 0 dan katta son bo'lishi kerak.")
            return redirect("inventory:inventory")

        if not part:
            messages.error(request, "Partiya raqamini kiriting.")
            return redirect("inventory:inventory")

        if Inventory.objects.filter(part__iexact=part).exists():
            messages.error(request, "Bu partiya raqami allaqachon mavjud.")
            return redirect("inventory:inventory")

        try:
            purchase_price = Decimal(price_raw) if price_raw else Decimal(0)
        except InvalidOperation:
            purchase_price = Decimal(0)

        Inventory.objects.create(
            dori=dori,
            part=part,
            quantity=quantity,
            expiration_date=exp_date,
            purchase_price=purchase_price,
        )

        dori.amount += quantity
        if purchase_price > 0:
            dori.original_price = purchase_price
        dori.save(update_fields=["amount", "original_price", "updated_at"])

        messages.success(
            request, f"{dori.name} ({part}) partiyasi omborga kirim qilindi."
        )
        return redirect("inventory:inventory")


class InventoryDelete(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, pk):
        batch = get_object_or_404(Inventory, pk=pk)
        if not batch.is_written_off and batch.quantity > 0:
            if batch.dori:
                batch.dori.amount = max(0, batch.dori.amount - batch.quantity)
                batch.dori.save(update_fields=["amount", "updated_at"])
            batch.quantity = 0
            batch.is_written_off = True
            batch.save(update_fields=["quantity", "is_written_off"])
            messages.success(request, f"{batch.part} partiyasi hisobdan chiqarildi.")
        else:
            messages.info(request, "Bu partiya allaqachon hisobdan chiqarilgan.")
        return redirect("inventory:inventory")
