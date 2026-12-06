from datetime import time

from django.contrib.auth.models import User
from django.db import models


class RoleChoices(models.TextChoices):
    CASHIER = "cashier", "Kassir"
    ADMIN = "admin", "Admin"


class WeekdayChoices(models.TextChoices):
    MON = "mon", "Dushanba"
    TUE = "tue", "Seshanba"
    WED = "wed", "Chorshanba"
    THU = "thu", "Payshanba"
    FRI = "fri", "Juma"
    SAT = "sat", "Shanba"
    SUN = "sun", "Yakshanba"


class WorkDay(models.Model):
    code = models.CharField(max_length=10, choices=WeekdayChoices.choices, unique=True)
    name = models.CharField(max_length=20)

    def __str__(self):
        return self.name


class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="employee_profile",
    )
    full_name = models.CharField(max_length=150)
    role = models.CharField(
        max_length=20,
        choices=RoleChoices.choices,
        default=RoleChoices.CASHIER,
    )
    is_active = models.BooleanField(default=True)
    shift_start = models.TimeField(default=time(9, 0))
    shift_end = models.TimeField(default=time(18, 0))
    work_days = models.ManyToManyField(WorkDay, blank=True, related_name="employees")

    def __str__(self):
        return f"{self.full_name} ({self.get_role_display()})"

    def get_work_days_and_times(self):
        days = [day.name for day in self.work_days.all()]
        days_str = ", ".join(days) if days else "Kun belgilanmagan"

        start = self.shift_start.strftime("%H:%M") if self.shift_start else ""
        end = self.shift_end.strftime("%H:%M") if self.shift_end else ""

        if start and end:
            return f"{days_str} · {start}-{end}"
        return days_str
