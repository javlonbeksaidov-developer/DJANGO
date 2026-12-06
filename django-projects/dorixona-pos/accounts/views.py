from datetime import datetime, time

from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import (
    DeleteView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import SimpleLoginForm
from .models import EmployeeProfile, RoleChoices, WorkDay


class Employees(LoginRequiredMixin, ListView):
    template_name = "accounts/employees.html"
    model = EmployeeProfile
    context_object_name = "employees"

    def get_queryset(self):
        return (
            EmployeeProfile.objects.select_related("user")
            .prefetch_related("work_days")
            .order_by("id")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["roles"] = RoleChoices.choices
        context["work_days"] = WorkDay.objects.all()
        return context


def _parse_time(value: str | None, default: time) -> time:
    if not value:
        return default
    for fmt in ("%H:%M", "%H:%M:%S"):
        try:
            return datetime.strptime(value.strip(), fmt).time()
        except ValueError:
            continue
    return default


class EmployeeCreate(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request):
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        role = request.POST.get("role", RoleChoices.CASHIER)
        is_active = request.POST.get("is_active") in ("true", "True", "1", "on", "ha")
        shift_start = _parse_time(request.POST.get("shift_start"), time(9, 0))
        shift_end = _parse_time(request.POST.get("shift_end"), time(18, 0))
        work_day_codes = request.POST.getlist("work_days")

        if not full_name or not email:
            messages.error(request, "Ism-familiya va email kiritilishi shart.")
            return redirect("accounts:employee")

        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, "Bu email bilan foydalanuvchi allaqachon mavjud.")
            return redirect("accounts:employee")

        if len(password) < 6:
            messages.error(request, "Parol kamida 6 belgidan iborat bo'lishi kerak.")
            return redirect("accounts:employee")

        if role not in RoleChoices.values:
            role = RoleChoices.CASHIER

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            is_active=is_active,
        )

        profile = EmployeeProfile.objects.create(
            user=user,
            full_name=full_name,
            role=role,
            shift_start=shift_start,
            shift_end=shift_end,
        )

        if work_day_codes:
            profile.work_days.set(WorkDay.objects.filter(code__in=work_day_codes))

        messages.success(request, f"{full_name} muvaffaqiyatli qo'shildi.")
        return redirect("accounts:employee")


class EmployeeUpdate(LoginRequiredMixin, UpdateView):
    model = EmployeeProfile
    template_name = "accounts/employees.html"
    fields = ["full_name", "role", "shift_start", "shift_end", "work_days"]  # noqa: RUF012
    success_url = reverse_lazy("accounts:employee")

    def get_queryset(self):
        return EmployeeProfile.objects.select_related("user").prefetch_related(
            "work_days"
        )

    @transaction.atomic
    def form_valid(self, form):
        email = self.request.POST.get("email", "").strip().lower()
        password = self.request.POST.get("password", "")
        is_active = self.request.POST.get("is_active") in (
            "true",
            "True",
            "1",
            "on",
            "ha",
        )

        user = form.instance.user
        if email:
            if User.objects.filter(email__iexact=email).exclude(pk=user.pk).exists():
                messages.error(self.request, "Bu email boshqa xodimda ishlatilmoqda.")
                return self.form_invalid(form)
            user.email = email
            if (
                user.username != email
                and not User.objects.filter(username=email).exclude(pk=user.pk).exists()
            ):
                user.username = email

        if password:
            if len(password) < 6:
                messages.error(
                    self.request, "Yangi parol kamida 6 belgidan iborat bo'lishi kerak."
                )
                return self.form_invalid(form)
            user.set_password(password)

        user.is_active = is_active
        user.save()

        response = super().form_valid(form)
        messages.success(self.request, "Xodim ma'lumotlari yangilandi.")
        return response

    def form_invalid(self, form):
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(self.request, f"{field}: {error}")
        context = self.get_context_data(form=form)
        context["employees"] = (
            EmployeeProfile.objects.select_related("user")
            .prefetch_related("work_days")
            .order_by("id")
        )
        context["roles"] = RoleChoices.choices
        context["work_days"] = WorkDay.objects.all()
        return self.render_to_response(context)


class EmployeeDelete(LoginRequiredMixin, DeleteView):
    model = EmployeeProfile
    success_url = reverse_lazy("accounts:employee")

    @transaction.atomic
    def form_valid(self, form):
        user = self.object.user
        response = super().form_valid(form)
        if user:
            user.delete()
        messages.success(self.request, "Xodim o'chirildi.")
        return response


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/profile.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["employee_profile"] = (
            EmployeeProfile.objects.select_related("user")
            .prefetch_related("work_days")
            .filter(user=self.request.user)
            .first()
        )
        return context


def login_view(request):
    if request.user.is_authenticated:
        return redirect("main:dashboard")

    if request.method == "POST":
        form = SimpleLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]

            user = authenticate(request=request, username=username, password=password)
            if user is not None:
                login(request=request, user=user)
                return redirect("main:dashboard")

            messages.error(request, "Email yoki parol noto'g'ri!")
            return redirect("accounts:login")
    else:
        form = SimpleLoginForm()

    return render(request, "accounts/login.html", {"form": form})
