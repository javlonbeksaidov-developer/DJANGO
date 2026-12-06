from django.urls import path

from .views import InventoryView, MovesView

app_name = "inventory"

urlpatterns = [
    path("", InventoryView.as_view(), name="inventory"),
    path("moves/", MovesView.as_view(), name="move"),
]
