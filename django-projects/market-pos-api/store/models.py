from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    barcode = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)

    sell_price = models.FloatField(default=0.0)
    original_price = models.FloatField(default=0.0)
    store_amount = models.IntegerField(default=0)

    is_archived = models.BooleanField(default=False)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="product",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.barcode} - {self.name}"
