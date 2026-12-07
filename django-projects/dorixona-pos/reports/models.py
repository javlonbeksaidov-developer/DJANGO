from django.db import models


class Reports(models.Model):
    name = models.CharField(max_length=255, unique=True)
    summa = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    description = models.TextField()
