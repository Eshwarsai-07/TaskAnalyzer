import json
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .serializers import TaskInputSerializer
from .scoring import score_tasks


def _prepare_tasks_from_request(raw_tasks):
    """Ensure every task has an ID and validated structure."""
    if not isinstance(raw_tasks, list):
        raise ValueError("`tasks` must be a list.")

    for idx, t in enumerate(raw_tasks):
        if "id" not in t:
            t["id"] = str(idx + 1)
        else:
            t["id"] = str(t["id"])

    serializer = TaskInputSerializer(data=raw_tasks, many=True)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


@api_view(["POST"])
def analyze_tasks(request):
    """
    POST /api/tasks/analyze/

    Body:
    {
      "strategy": "smart_balance" | "fastest_wins" | "high_impact" | "deadline_driven",
      "tasks": [ ... ]
    }

    Returns scored tasks, sorted by priority.
    """
    strategy = request.data.get("strategy", "smart_balance")
    raw_tasks = request.data.get("tasks")

    if raw_tasks is None:
        return Response(
            {"error": "`tasks` field is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        tasks = _prepare_tasks_from_request(raw_tasks)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    scored_tasks, cycles = score_tasks(tasks, strategy=strategy)
    return Response(
        {
            "strategy": strategy,
            "cycles_detected": cycles,
            "tasks": scored_tasks,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
def suggest_tasks(request):
    """
    GET /api/tasks/suggest/

    As per assignment, it's a GET endpoint, but we still accept a JSON body:

    Body:
    {
      "strategy": "...",
      "tasks": [ ... ]
    }

    Returns top 3 tasks the user should work on today.
    """
    try:
        raw_body = request.body.decode("utf-8") or "{}"
        data = json.loads(raw_body)
    except json.JSONDecodeError:
        return Response(
            {"error": "Invalid JSON body."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    strategy = data.get("strategy", "smart_balance")
    raw_tasks = data.get("tasks")

    if raw_tasks is None:
        return Response(
            {"error": "`tasks` field is required in request body."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        tasks = _prepare_tasks_from_request(raw_tasks)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    scored_tasks, cycles = score_tasks(tasks, strategy=strategy)
    top_three = scored_tasks[:3]

    return Response(
        {
            "strategy": strategy,
            "cycles_detected": cycles,
            "suggested_tasks": top_three,
        },
        status=status.HTTP_200_OK,
    )
