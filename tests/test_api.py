
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from core.models import Project, Task


class CommandCenterAPITests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="vishal",
            password="StrongPass123!"
        )
        self.client.force_authenticate(user=self.user)

    def test_create_project(self):
        response = self.client.post(
            "/api/projects/",
            {
                "name": "Test Project",
                "description": "A test",
                "business_goal": "Automate a workflow"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        self.assertEqual(
            Project.objects.filter(owner=self.user).count(),
            1
        )

    def test_generate_plan_offline(self):
        response = self.client.post(
            "/api/ai/plan/",
            {
                "goal": "Build an internal employee onboarding portal",
                "context": "Django REST API with role-based access"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        self.assertGreaterEqual(
            response.data["project"]["task_count"],
            1
        )
        self.assertEqual(
            response.data["provider"],
            "rule-based"
        )

    def test_empty_goal_rejected(self):
        response = self.client.post(
            "/api/ai/plan/",
            {"goal": ""},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_users_cannot_see_other_users_projects(self):
        other = get_user_model().objects.create_user(
            username="other",
            password="StrongPass123!"
        )

        Project.objects.create(
            owner=other,
            name="Private project"
        )

        response = self.client.get("/api/projects/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertEqual(response.data["count"], 0)

    def test_task_status_update(self):
        project = Project.objects.create(
            owner=self.user,
            name="Project"
        )

        task = Task.objects.create(
            project=project,
            title="Implement endpoint"
        )

        response = self.client.patch(
            f"/api/tasks/{task.id}/",
            {"status": "done"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        task.refresh_from_db()
        self.assertEqual(task.status, "done")

    def test_users_cannot_retrieve_other_users_project(self):
        other = get_user_model().objects.create_user(
            username="other_project_user",
            password="StrongPass123!"
        )

        project = Project.objects.create(
            owner=other,
            name="Private project"
        )

        response = self.client.get(
            f"/api/projects/{project.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_users_cannot_retrieve_other_users_task(self):
        other = get_user_model().objects.create_user(
            username="other_task_user",
            password="StrongPass123!"
        )

        project = Project.objects.create(
            owner=other,
            name="Private project"
        )

        task = Task.objects.create(
            project=project,
            title="Private task"
        )

        response = self.client.get(
            f"/api/tasks/{task.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )
