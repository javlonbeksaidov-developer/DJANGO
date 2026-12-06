from django.urls import path

from .views import PosView, ReturnsView, SalesView

app_name = "pos"

urlpatterns = [
    path("", PosView.as_view(), name="pos"),
    path("sales/", SalesView.as_view(), name="sale"),
    path("returns/", ReturnsView.as_view(), name="return"),
]
