from django.shortcuts import render
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators.csrf import csrf_exempt
import json

from .ai import generate_response


def index(request):
    return render(request, "index.html")


@csrf_exempt
def chat(request):

    if request.method != "POST":
        return JsonResponse(
            {"error": "Only POST requests are allowed."},
            status=405
        )

    try:

        data = json.loads(request.body)

        user_message = data.get("message", "")

        return StreamingHttpResponse(
            generate_response(user_message),
            content_type="text/plain"
        )

    except Exception as e:

        return JsonResponse(
            {"error": str(e)},
            status=500
        )