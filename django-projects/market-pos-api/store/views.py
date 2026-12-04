from django.http.response import JsonResponse
from rest_framework.decorators import api_view

from .models import Product
from .serializer import ProductSerializer


@api_view(["GET"])
def get_product_list(request):
    products = Product.objects.all()
    result = ProductSerializer(products, many=True)
    return JsonResponse(data=result.data, safe=False)


@api_view(["GET"])
def get_product(request, product_id):
    product = Product.objects.get(id=product_id)
    result = ProductSerializer(product)
    return JsonResponse(data=result.data)


@api_view(["POST"])
def post_product(request):
    product_data = ProductSerializer(data=request.data)

    if product_data.is_valid():
        product_data.save()
        return JsonResponse(
            data={"succsess": True, "error": False, "message": "Product is created !"}
        )
    else:
        return JsonResponse(
            data={"succsess": True, "error": True, "message": product_data.errors}
        )


@api_view(["DELETE"])
def delete_product(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
        product.delete()
        return JsonResponse(
            data={"succsess": True, "error": False, "message": "Product is deleted !"}
        )
    except Product.DoesNotExist:
        return JsonResponse(
            data={
                "succsess": True,
                "error": True,
                "message": "The product you want to delete is exist",
            }
        )


@api_view(["PUT", "PATCH"])
def update_product(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
        update_product = ProductSerializer(
            instance=product, data=request.data, partial=True
        )

        if update_product.is_valid():
            update_product.save()
            return JsonResponse(
                data={
                    "succsess": True,
                    "error": False,
                    "message": "Product is updated !",
                }
            )

    except Product.DoesNotExist:
        return JsonResponse(
            data={
                "succsess": True,
                "error": True,
                "message": "The product you want to update is exist",
            }
        )
