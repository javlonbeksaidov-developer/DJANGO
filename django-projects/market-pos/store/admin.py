from django.contrib import admin

from .models import Categories, Discount, Products

admin.site.register(Categories)
admin.site.register(Products)
admin.site.register(Discount)
