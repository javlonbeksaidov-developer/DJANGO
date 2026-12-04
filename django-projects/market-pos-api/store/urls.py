from django.urls import path

from .views import (
    delete_product,
    get_product,
    get_product_list,
    post_product,
    update_product,
)

urlpatterns = [
    path("get-product-list/", get_product_list, name="product_list"),
    path("get-product/<int:product_id>/", get_product, name="get"),
    path("post-product/", post_product, name="create"),
    path("delete-product/<int:product_id>/", delete_product, name="delete"),
    path("update-product/<int:product_id>/", update_product, name="update"),
]
