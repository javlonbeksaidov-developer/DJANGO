from django.contrib.auth.models import User
from django.db import models


class WorkSchedule(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class WorkTime(models.Model):
    schedule = models.ForeignKey(
        WorkSchedule, on_delete=models.CASCADE, related_name="work_times"
    )
    start = models.TimeField()
    end = models.TimeField()

    def __str__(self):
        return f"{self.schedule.name} | {self.start} - {self.end}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    schedule = models.ForeignKey(
        WorkTime,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="profile",
    )

    def __str__(self):
        return self.user.username
