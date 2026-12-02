import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

tasks = []


def tasks_view(request):
    return JsonResponse({"tasks": tasks})


@csrf_exempt
@require_POST
def task_create(request):
    data = json.loads(request.body)
    tasks.append(data)
    return JsonResponse(data={"success": True, "error": False, "data": data})


# @csrf_exempt
# def task_create(request):
#     if request.method == "POST":
#         data = json.loads(request.body)
#         tasks.append(data)
#         return JsonResponse(data={"success": True, "error": False, "data": data})

#     return JsonResponse(
#         data={"success": True, "error": True, "message": "Method not allowed"}
#     )
