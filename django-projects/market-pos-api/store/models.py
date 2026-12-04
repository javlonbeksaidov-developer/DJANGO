from django.db import models


class Product(models.Model):
    barcode = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)

    sell_price = models.FloatField(default=0.0)
    original_price = models.FloatField(default=0.0)
    store_amount = models.IntegerField(default=0)

    is_archived = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.barcode} - {self.name}"

