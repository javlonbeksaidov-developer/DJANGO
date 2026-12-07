from django.urls import path

from .views import (
    PosAddItemView,
    PosCheckoutView,
    PosClearReceiptView,
    PosItemActionView,
    PosView,
    ReturnsView,
    SaleCancelView,
    SalesView,
)

app_name = "pos"

urlpatterns = [
    path("", PosView.as_view(), name="pos"),
    path("add/<int:dori_id>/", PosAddItemView.as_view(), name="add_item"),
    path("item/<int:item_id>/<str:action>/", PosItemActionView.as_view(), name="item_action"),
    path("clear/", PosClearReceiptView.as_view(), name="clear"),
    path("checkout/", PosCheckoutView.as_view(), name="checkout"),
    path("sales/", SalesView.as_view(), name="sale"),
    path("sales/<int:sale_id>/cancel/", SaleCancelView.as_view(), name="sale_cancel"),
    path("returns/", ReturnsView.as_view(), name="return"),
]