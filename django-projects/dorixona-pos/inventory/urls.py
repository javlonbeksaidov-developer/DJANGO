from django.urls import path
from .views import (
    InventoryCreate,
    InventoryDelete,
    InventoryView,
)

app_name = "inventory"

urlpatterns = [
    path("", InventoryView.as_view(), name="inventory"),
    path("create/", InventoryCreate.as_view(), name="inventory_create"),
    path("<int:pk>/write-off/", InventoryDelete.as_view(), name="inventory_write_off"),
]