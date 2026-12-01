
from django.db import transaction

from rest_framework import (
    viewsets,
    status,
    generics,
    serializers,
)
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from drf_spectacular.utils import extend_schema, inline_serializer

from .models import Project, Task, AuditEvent
from .serializers import (
    RegisterSerializer,
    ProjectSerializer,
    TaskSerializer,
    AuditEventSerializer,
)
from .services.planner import generate_plan


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Project.objects.filter(
            owner=self.request.user
        ).prefetch_related("tasks")

    def perform_create(self, serializer):
        project = serializer.save(owner=self.request.user)

        AuditEvent.objects.create(
            actor=self.request.user,
            project=project,
            action="project.created",
        )

    def perform_update(self, serializer):
        project = serializer.save()

        AuditEvent.objects.create(
            actor=self.request.user,
            project=project,
            action="project.updated",
        )

    def perform_destroy(self, instance):
        AuditEvent.objects.create(
            actor=self.request.user,
            project=instance,
            action="project.deleted",
        )
        instance.delete()

    @action(detail=True, methods=["get"])
    def audit(self, request, pk=None):
        project = self.get_object()
        events = project.audit_events.select_related("actor")

        return Response(
            AuditEventSerializer(events, many=True).data
        )

    @action(detail=True, methods=["get", "post"])
    def tasks(self, request, pk=None):
        project = self.get_object()

        if request.method == "GET":
            tasks = project.tasks.all()
            serializer = TaskSerializer(tasks, many=True)

            return Response(serializer.data)

        serializer = TaskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task = serializer.save(project=project)

        AuditEvent.objects.create(
            actor=request.user,
            project=project,
            action="task.created",
            details={
                "task_id": task.id,
                "title": task.title,
            },
        )

        return Response(
            TaskSerializer(task).data,
            status=status.HTTP_201_CREATED,
        )


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(
            project__owner=self.request.user
        ).select_related("project")

    def perform_update(self, serializer):
        task = serializer.save()

        AuditEvent.objects.create(
            actor=self.request.user,
            project=task.project,
            action="task.updated",
            details={
                "task_id": task.id,
                "status": task.status,
            },
        )

    def perform_destroy(self, instance):
        AuditEvent.objects.create(
            actor=self.request.user,
            project=instance.project,
            action="task.deleted",
            details={
                "task_id": instance.id,
            },
        )
        instance.delete()


class AIPlanView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="generate_ai_project_plan",
        summary="Generate an AI project plan",
        description=(
            "Generates a project plan from a goal and optional context. "
            "Creates a project, its tasks, and an audit event."
        ),
        request=inline_serializer(
            name="AIPlanRequest",
            fields={
                "goal": serializers.CharField(
                    max_length=2000,
                    help_text="The project goal.",
                ),
                "context": serializers.CharField(
                    max_length=4000,
                    required=False,
                    allow_blank=True,
                    help_text="Additional project context.",
                ),
            },
        ),
        responses={
            201: inline_serializer(
                name="AIPlanResponse",
                fields={
                    "message": serializers.CharField(),
                    "provider": serializers.CharField(),
                    "project": ProjectSerializer(),
                },
            ),
        },
    )
    def post(self, request):
        goal = request.data.get("goal", "").strip()
        context = request.data.get("context", "").strip()

        if not goal:
            return Response(
                {"goal": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(goal) > 2000 or len(context) > 4000:
            return Response(
                {
                    "detail": (
                        "Goal must be <= 2000 chars "
                        "and context <= 4000 chars."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        plan = generate_plan(goal, context)
        tasks = plan.get("tasks", [])

        if not isinstance(tasks, list) or not 1 <= len(tasks) <= 12:
            return Response(
                {"detail": "Planner returned an invalid task list."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        with transaction.atomic():
            project = Project.objects.create(
                owner=request.user,
                name=str(
                    plan.get(
                        "project_name",
                        "AI Generated Project",
                    )
                )[:180],
                description=str(
                    plan.get("project_description", "")
                ),
                business_goal=str(
                    plan.get("business_goal", goal)
                ),
                status="planned",
            )

            created_tasks = []

            for index, item in enumerate(tasks):
                if not isinstance(item, dict) or not item.get("title"):
                    continue

                priority = item.get("priority", "medium")

                if priority not in {"low", "medium", "high"}:
                    priority = "medium"

                created_tasks.append(
                    Task.objects.create(
                        project=project,
                        title=str(item["title"])[:180],
                        description=str(
                            item.get("description", "")
                        ),
                        priority=priority,
                        order=index,
                    )
                )

            if not created_tasks:
                raise ValueError(
                    "Planner did not produce valid tasks."
                )

            AuditEvent.objects.create(
                actor=request.user,
                project=project,
                action="ai.plan_generated",
                details={
                    "provider": plan.get("provider", "unknown"),
                    "task_count": len(created_tasks),
                },
            )

        return Response(
            {
                "message": "Project plan generated successfully.",
                "provider": plan.get("provider", "unknown"),
                "project": ProjectSerializer(project).data,
            },
            status=status.HTTP_201_CREATED,
        )
