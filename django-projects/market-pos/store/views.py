from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect, render
from django.views.generic import ListView, TemplateView

from .forms import DiscountAddForm, ProductAddForm
from .models import Categories, Products


class StorePage(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "store.html"

    def test_func(self):
        return self.request.user.is_superuser

    def handle_no_permission(self):
        messages.error(self.request, "Sizning bu bo'limga kirishga ruxsatingiz yo'q!")
        return redirect("/auth/login")


class ProductsPage(LoginRequiredMixin, UserPassesTestMixin, ListView):
    template_name = "products.html"
    model = Products
    context_object_name = "products"

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        data["categories"] = Categories.objects.all()
        data["product_form"] = ProductAddForm()
        data["discount_form"] = DiscountAddForm()
        return data

    def post(self, request):

        if "product_add" in request.POST:
            form = ProductAddForm(request.POST)
            if form.is_valid():
                form.save()
                form = ProductAddForm()

                return redirect("store:products")

            messages.error(request, "There has been error during product creation !")
            return redirect("store:products")

        if "discount_add" in request.POST:
            form = DiscountAddForm(request.POST)
            if form.is_valid():
                discount = form.save(commit=False)
                discount.product_id = request.POST.get("product")
                discount.save()
                messages.success(request, "New Discount is created !")
                return redirect("store:products")

            messages.error(request, "Something went bad !")
            return redirect("store:products")

        if "product_delete" in request.POST:
            product = Products.objects.get(id=request.POST.get("product"))
            product.delete()
            messages.success(request, "Product is deleted !")
            return redirect("store:products")

        if "product_edit" in request.POST:
            product = Products.objects.get(id=request.POST.get("product"))

            product.barcode = request.POST.get("barcode")
            product.name = request.POST.get("name")
            product.sell_price = request.POST.get("sell_price")
            product.original_price = request.POST.get("original_price")
            product.store_amount = request.POST.get("store_amount")
            product.category_id = request.POST.get("category")

            product.save()

            messages.success(request, "Product successfully updated!")
            return redirect("store:products")

    def test_func(self):
        return self.request.user.is_superuser

    def handle_no_permission(self):
        messages.error(self.request, "Sizning bu bo'limga kirishga ruxsatingiz yo'q!")
        return redirect("/auth/login")
