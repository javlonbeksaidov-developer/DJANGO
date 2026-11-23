from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.shortcuts import render
from django.views.generic import TemplateView


class Users(TemplateView):
    template_name = "users.html"


class Profile(LoginRequiredMixin, TemplateView):
    template_name = "profile.html"