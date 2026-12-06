from django.contrib import admin

from .models import EmployeeProfile, WorkDay

admin.site.register(WorkDay)
admin.site.register(EmployeeProfile)
