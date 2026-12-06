from django.contrib.auth.views import LogoutView
from django.urls import path

from .views import (
    EmployeeCreate,
    EmployeeDelete,
    Employees,
    EmployeeUpdate,
    ProfileView,
    login_view,
)

app_name = "accounts"

urlpatterns = [
    path("login/", login_view, name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("profile/", ProfileView.as_view(), name="profile"),

    path("employees/", Employees.as_view(), name="employee"),
    path("employees/create/", EmployeeCreate.as_view(), name="employee_create"),
    path(
        "employees/<int:pk>/update/", EmployeeUpdate.as_view(), name="employee_update"
    ),
    path(
        "employees/<int:pk>/delete/", EmployeeDelete.as_view(), name="employee_delete"
    ),
]
