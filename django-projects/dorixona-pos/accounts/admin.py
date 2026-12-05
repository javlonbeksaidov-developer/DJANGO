from django.contrib import admin

from . import models

admin.site.register(models.WorkSchedule)
admin.site.register(models.WorkTime)
admin.site.register(models.Profile)
