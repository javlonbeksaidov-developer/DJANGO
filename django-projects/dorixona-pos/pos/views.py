import csv
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import F, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views import View
from django.views.generic import ListView

from dorilar.models import Category, Dorilar

from .models import CheckItem, Receipt, Return, Sale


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
                last_sale_items.append(
                    {
                        "name": f"{it.dori.name} {it.dori.dosage}".strip(),
                        "amount": it.amount,
                        "unit_price": it.unit_price,
                        "line_total": it.amount * it.unit_price,
                    }
                )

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


class SalesView(LoginRequiredMixin, ListView):
    model = Sale
    template_name = "pos/sales.html"
    context_object_name = "sales"
    ordering = ["-created_at"]  # noqa: RUF012

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related("receipt", "receipt__cashier")
            .prefetch_related("receipt__items__dori")
        )

        receipt_query = self.request.GET.get("receipt", "").strip()
        pay_type = self.request.GET.get("pay_type", "").strip()

        if receipt_query:
            queryset = queryset.filter(receipt__name__icontains=receipt_query)

        if pay_type in Sale.PayType.values:
            queryset = queryset.filter(pay_type=pay_type)

        if self.request.GET.get("export") == "csv":
            return queryset

        return queryset

    def get(self, request, *args, **kwargs):
        if request.GET.get("export") == "csv":
            queryset = self.get_queryset()
            response = HttpResponse(content_type="text/csv; charset=utf-8")
            response["Content-Disposition"] = 'attachment; filename="sales.csv"'
            response.write("\ufeff")  # Excel uchun UTF-8 BOM

            writer = csv.writer(response)
            writer.writerow(["Chek", "Sana", "Kassir", "Summa", "To'lov"])
            for sale in queryset:
                cashier_name = (
                    getattr(
                        getattr(sale.receipt.cashier, "employee_profile", None),
                        "full_name",
                        None,
                    )
                    or sale.receipt.cashier.get_full_name()
                    or sale.receipt.cashier.username
                )
                writer.writerow(
                    [
                        sale.receipt.name,
                        sale.created_at.strftime("%Y-%m-%d %H:%M"),
                        cashier_name,
                        sale.total_price,
                        sale.get_pay_type_display(),
                    ]
                )
            return response

        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["receipt_query"] = self.request.GET.get("receipt", "").strip()
        context["selected_pay_type"] = self.request.GET.get("pay_type", "").strip()
        context["pay_types"] = Sale.PayType.choices
        return context


class SaleCancelView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, sale_id):
        sale = get_object_or_404(
            Sale.objects.select_related("receipt").prefetch_related(
                "receipt__items__dori"
            ),
            pk=sale_id,
        )
        receipt = sale.receipt

        if not receipt.status:
            messages.warning(request, f"{receipt.name} allaqachon bekor qilingan.")
            return redirect("pos:sale")

        for item in receipt.items.select_related("dori"):
            dori = Dorilar.objects.select_for_update().get(pk=item.dori_id)
            dori.amount += item.amount
            dori.save(update_fields=["amount"])

        receipt.status = False
        receipt.save(update_fields=["status"])
        sale.delete()

        messages.success(
            request, f"{receipt.name} sotuv bekor qilindi va dorilar qaytarildi."
        )
        return redirect("pos:sale")


class ReturnsView(LoginRequiredMixin, ListView):
    model = Return
    template_name = "pos/returns.html"
    context_object_name = "returns"

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related("receipt", "receipt__cashier", "dori", "return_cashier")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        receipt_code = self.request.GET.get("receipt", "").strip()
        context["receipt_query"] = receipt_code
        context["found_receipt"] = None
        context["found_items"] = []
        context["open_find_modal"] = False

        if receipt_code:
            receipt = (
                Receipt.objects.filter(name__iexact=receipt_code, status=True)
                .select_related("cashier")
                .prefetch_related("items__dori")
                .first()
            )
            if not receipt:
                messages.warning(
                    self.request,
                    f"'{receipt_code}' raqamli sotilgan chek topilmadi.",
                )
            else:
                context["found_receipt"] = receipt
                context["open_find_modal"] = True
                items_data = []
                for item in receipt.items.all():
                    returned_qty = (
                        Return.objects.filter(receipt=receipt, dori=item.dori).aggregate(
                            total=Sum("amount")
                        )["total"]
                        or 0
                    )
                    max_returnable = max(item.amount - returned_qty, 0)
                    items_data.append({
                        "check_item": item,
                        "sold_amount": item.amount,
                        "returned_amount": returned_qty,
                        "max_returnable": max_returnable,
                    })
                context["found_items"] = items_data

        context["reasons"] = [
            "Mijoz fikridan qaytdi",
            "Noto'g'ri dori berilgan",
            "Shikastlangan",
            "Muddati o'tgan",
        ]
        return context


class ReturnCreateView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request):
        receipt_id = request.POST.get("receipt_id")
        reason = request.POST.get("reason", "").strip() or "Mijoz fikridan qaytdi"
        receipt = get_object_or_404(Receipt, pk=receipt_id, status=True)

        created_count = 0
        for item in receipt.items.select_related("dori"):
            raw_qty = request.POST.get(f"qty_{item.id}", "0").strip()
            try:
                qty = int(raw_qty)
            except ValueError:
                qty = 0

            if qty <= 0:
                continue

            already_returned = (
                Return.objects.filter(receipt=receipt, dori=item.dori).aggregate(
                    total=Sum("amount")
                )["total"]
                or 0
            )
            max_returnable = item.amount - already_returned
            if qty > max_returnable:
                messages.error(
                    request,
                    f"{item.dori.name} uchun maksimal qaytarish soni {max_returnable} ta.",
                )
                return redirect(f"{redirect('pos:returns').url}?receipt={receipt.name}#find")

            dori = Dorilar.objects.select_for_update().get(pk=item.dori_id)
            dori.amount += qty
            dori.save(update_fields=["amount"])

            Return.objects.create(
                receipt=receipt,
                dori=dori,
                amount=qty,
                reason=reason,
                total_price=Decimal(qty) * item.unit_price,
                return_cashier=request.user,
            )
            created_count += 1

        if created_count == 0:
            messages.warning(request, "Qaytarish uchun kamida 1 ta dori sonini kiriting.")
            return redirect(f"{redirect('pos:returns').url}?receipt={receipt.name}#find")

        messages.success(request, f"{receipt.name} bo‘yicha qaytarish saqlandi.")
        return redirect("pos:returns")


class ReturnEditView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, return_id):
        ret_obj = get_object_or_404(
            Return.objects.select_related("receipt", "dori"), pk=return_id
        )
        reason = request.POST.get("reason", "").strip() or ret_obj.reason
        try:
            new_amount = int(request.POST.get("amount", ret_obj.amount))
        except ValueError:
            new_amount = ret_obj.amount

        if new_amount < 1:
            messages.warning(request, "Soni kamida 1 bo‘lishi kerak.")
            return redirect("pos:returns")

        check_item = CheckItem.objects.filter(
            receipt=ret_obj.receipt, dori=ret_obj.dori
        ).first()
        other_returned = (
            Return.objects.filter(receipt=ret_obj.receipt, dori=ret_obj.dori)
            .exclude(pk=ret_obj.pk)
            .aggregate(total=Sum("amount"))["total"]
            or 0
        )
        max_allowed = (check_item.amount if check_item else new_amount) - other_returned
        if new_amount > max_allowed:
            messages.error(
                request,
                f"Chekdagi sotilgan miqdordan oshib ketdi (maksimal: {max_allowed}).",
            )
            return redirect("pos:returns")

        diff = new_amount - ret_obj.amount
        dori = Dorilar.objects.select_for_update().get(pk=ret_obj.dori_id)
        if diff > 0:
            dori.amount += diff
            dori.save(update_fields=["amount"])
        elif diff < 0:
            if dori.amount < abs(diff):
                messages.error(request, "Omborda kamaytirish uchun yetarli qoldiq yo'q.")
                return redirect("pos:returns")
            dori.amount -= abs(diff)
            dori.save(update_fields=["amount"])

        unit_price = check_item.unit_price if check_item else (
            ret_obj.total_price / ret_obj.amount if ret_obj.amount else Decimal("0.00")
        )
        ret_obj.amount = new_amount
        ret_obj.reason = reason
        ret_obj.total_price = Decimal(new_amount) * unit_price
        ret_obj.save(update_fields=["amount", "reason", "total_price"])

        messages.success(request, "Qaytarish ma'lumotlari yangilandi.")
        return redirect("pos:returns")


class ReturnDeleteView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, return_id):
        ret_obj = get_object_or_404(
            Return.objects.select_related("dori"), pk=return_id
        )
        dori = Dorilar.objects.select_for_update().get(pk=ret_obj.dori_id)
        if dori.amount < ret_obj.amount:
            messages.error(
                request,
                f"O'chirish mumkin emas: {dori.name} qoldig'i qaytarilgan sondan kam.",
            )
            return redirect("pos:returns")

        dori.amount -= ret_obj.amount
        dori.save(update_fields=["amount"])
        ret_obj.delete()

        messages.success(request, "Qaytarish o'chirildi va ombor qoldig'i tiklandi.")
        return redirect("pos:returns")
