from django.http.response import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.generics import (
    CreateAPIView,
    DestroyAPIView,
    ListAPIView,
    RetrieveAPIView,
    RetrieveUpdateDestroyAPIView,
    UpdateAPIView,
)

from .models import Category, Product
from .serializer import CategorySerializer, ProductSerializer


@api_view(["GET"])
def get_product_list(request):
    products = Product.objects.all()
    result = ProductSerializer(products, many=True)
    return JsonResponse(data=result.data, safe=False)


class ProductList(ListAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class Uchtasibirda(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class ProductCreate(CreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class ProductUpdate(UpdateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class ProductDetail(RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class ProductDelete(DestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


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


@api_view(["GET"])
def get_category_list(request):
    category = Category.objects.all()
    result = CategorySerializer(category, many=True)
    return JsonResponse(data=result.data, safe=False)


@api_view(["GET"])
def get_category(request, category_id):
    category = Category.objects.get(id=category_id)
    result = CategorySerializer(category)
    return JsonResponse(data=result.data)


@api_view(["POST"])
def post_category(request):
    category_data = CategorySerializer(data=request.data)

    if category_data.is_valid():
        category_data.save()
        return JsonResponse(
            data={"succsess": True, "error": False, "message": "Category is created !"}
        )
    else:
        return JsonResponse(
            data={"succsess": True, "error": True, "message": category_data.errors}
        )


@api_view(["DELETE"])
def delete_category(request, category_id):
    try:
        category = Category.objects.get(id=category_id)
        category.delete()
        return JsonResponse(
            data={"succsess": True, "error": False, "message": "Category is deleted !"}
        )
    except Category.DoesNotExist:
        return JsonResponse(
            data={
                "succsess": True,
                "error": True,
                "message": "The category you want to delete is exist",
            }
        )


@api_view(["PUT", "PATCH"])
def update_category(request, category_id):
    try:
        category = Category.objects.get(id=category_id)
        update_category = CategorySerializer(
            instance=category, data=request.data, partial=True
        )

        if update_category.is_valid():
            update_category.save()
            return JsonResponse(
                data={
                    "succsess": True,
                    "error": False,
                    "message": "Category is updated !",
                }
            )

    except Category.DoesNotExist:
        return JsonResponse(
            data={
                "succsess": True,
                "error": True,
                "message": "The category you want to update is exist",
            }
        )
