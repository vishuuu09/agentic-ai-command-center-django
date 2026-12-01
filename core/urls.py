from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RegisterView, ProjectViewSet, TaskViewSet, AIPlanView

router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")
router.register("tasks", TaskViewSet, basename="task")

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("ai/plan/", AIPlanView.as_view(), name="ai-plan"),
    path("", include(router.urls)),
]
