from django.contrib import admin

from .models import CheckItem, Receipt, Return, Sale

admin.site.register(Receipt)
admin.site.register(CheckItem)
admin.site.register(Return)
admin.site.register(Sale)