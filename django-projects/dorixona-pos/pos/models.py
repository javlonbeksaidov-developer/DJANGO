from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models

from dorilar.models import Dorilar


class Receipt(models.Model):
    name = models.CharField(max_length=255, unique=True)
    status = models.BooleanField(default=False)
    sold = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    cashier = models.ForeignKey(User, on_delete=models.PROTECT, related_name="receipts")

    def __str__(self):
        return self.name


class CheckItem(models.Model):
    receipt = models.ForeignKey(Receipt, on_delete=models.CASCADE, related_name="items")
    dori = models.ForeignKey(
        Dorilar, on_delete=models.PROTECT, related_name="check_items"
    )
    amount = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.receipt.name} - {self.dori} ({self.amount})"


class Sale(models.Model):
    class PayType(models.TextChoices):
        CASH = "cash", "Naqd pul"
        CARD = "card", "Karta"

    receipt = models.ForeignKey(Receipt, on_delete=models.PROTECT, related_name="sales")
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    pay_type = models.CharField(
        max_length=10, choices=PayType.choices, default=PayType.CASH
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Sale #{self.pk} - {self.total_price}"


class Return(models.Model):
    date = models.DateTimeField(auto_now_add=True)
    receipt = models.ForeignKey(
        Receipt, on_delete=models.PROTECT, related_name="returns"
    )
    dori = models.ForeignKey(Dorilar, on_delete=models.PROTECT, related_name="returns")
    amount = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    reason = models.TextField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    return_cashier = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="returns"
    )

    def __str__(self):
        return f"Return #{self.pk} - {self.dori} ({self.amount})"
