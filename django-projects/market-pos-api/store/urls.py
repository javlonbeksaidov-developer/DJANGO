from django.urls import path

from .views import (
    ProductList,
    Uchtasibirda,
    delete_category,
    delete_product,
    get_category,
    get_category_list,
    get_product,
    post_category,
    post_product,
    update_category,
    update_product,
)

urlpatterns = [
    path("get-product-list/", ProductList.as_view(), name="product_list"),
    path("detail-update-delete/<int:pk>/", Uchtasibirda.as_view(), name="product_list"),
    path("get-product/<int:pk>/", get_product, name="get"),
    path("post-product/", post_product, name="create"),
    path("delete-product/<int:pk>/", delete_product, name="delete"),
    path("update-product/<int:pk>/", update_product, name="update"),

    path("get-category-list/", get_category_list, name="ctg_list"),
    path("get-category/<int:category_id>/", get_category, name="get_ctg"),
    path("post-category/", post_category, name="post_ctg"),
    path("delete-category/<int:category_id>/", delete_category, name="delete_ctg"),
    path("update-category/<int:product_id>/", update_category, name="update_ctg"),
]
