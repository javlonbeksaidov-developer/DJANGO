from django.views.generic import TemplateView


class RegisterView(TemplateView):
    template_name = "accounts/register.html"


class ProfileView(TemplateView):
    template_name = "accounts/profile.html"