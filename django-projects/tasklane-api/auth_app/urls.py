from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from .views import Logout, Register

urlpatterns = [
    path("login/", obtain_auth_token, name="api-login"),
    path("logout/", Logout.as_view(), name="api-logout"),
    path("register/", Register.as_view(), name="api-register"),
]
