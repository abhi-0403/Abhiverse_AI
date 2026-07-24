from django.shortcuts import render
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators.csrf import csrf_exempt
import json

from django.views.decorators.http import require_POST
from .services.agent_service import run_agent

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
        


@csrf_exempt
@require_POST
def chat_api(request):
    try:
        body = json.loads(request.body)
        user_message = body.get("message", "").strip()

        if not user_message:
            return JsonResponse({"error": "Message is required."}, status=400)

        result = run_agent(user_message)

        return JsonResponse({
            "reply": result["final_answer"],
            "tool_used": result["tool_used"],  # show in UI if you want
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    
    return JsonResponse({
    "reply": result["final_answer"],
    "tool_used": result.get("tool_used"),
    "tool_result": result.get("tool_result"),
})
    