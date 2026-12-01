from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Project, Task, AuditEvent

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    class Meta:
        model = User
        fields = ("id", "username", "email", "password")
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ("id", "project", "title", "description", "priority", "status", "order", "created_at")
        read_only_fields = ("id", "created_at", "project")


class ProjectSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, read_only=True)
    task_count = serializers.IntegerField(source="tasks.count", read_only=True)
    class Meta:
        model = Project
        fields = ("id", "name", "description", "business_goal", "status", "tasks", "task_count", "created_at", "updated_at")
        read_only_fields = ("id", "tasks", "task_count", "created_at", "updated_at")


class AuditEventSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source="actor.username", read_only=True)
    class Meta:
        model = AuditEvent
        fields = ("id", "actor_username", "action", "details", "created_at")
