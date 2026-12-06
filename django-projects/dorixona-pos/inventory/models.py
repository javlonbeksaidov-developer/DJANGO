from django.db import models

from dorilar.models import Dorilar


class Inventory(models.Model):
    dori = models.ForeignKey(
        Dorilar,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inventory",
    )
    part = models.CharField(max_length=255, unique=True)
    quantity = models.PositiveIntegerField(default=0)
    expiration_date = models.DateField(null=True, blank=True)
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_written_off = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ombor partiyasi"
        verbose_name_plural = "Ombor partiyalari"

    def __str__(self):
        dori_name = self.dori.name if self.dori else "Dori o'chirilgan"
        return f"{self.part} - {dori_name}"
