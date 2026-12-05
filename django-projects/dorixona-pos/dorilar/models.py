from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Dorilar(models.Model):
    class DosageForm(models.TextChoices):
        TABLETKA = "tabletka", "Tabletka"
        KAPSULA = "kapsula", "Kapsula"
        SIROP = "sirop", "Sirop"
        AMPULA = "ampula", "Ampula"
        MALHAM = "malham", "Malham"
        BOSHQA = "boshqa", "Boshqa"

    name = models.CharField(max_length=255)
    generic_name = models.CharField(max_length=255, blank=True)
    dosage = models.CharField(max_length=50, blank=True)
    dosage_form = models.CharField(
        max_length=20,
        choices=DosageForm.choices,
        default=DosageForm.TABLETKA,
    )
    unit = models.CharField(max_length=50, default="quti")
    items_per_pack = models.PositiveIntegerField(
        default=1,
    )

    manufacturer = models.CharField(max_length=150, blank=True)

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="dorilar"
    )
    barcode = models.CharField(max_length=64, blank=True, null=True, unique=True)

    price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    original_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    amount = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)
    expiration_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Dori"
        verbose_name_plural = "Dorilar"

    def __str__(self):
        return f"{self.barcode} - {self.name}"
