from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Project, Task

class Command(BaseCommand):
    help = "Create a demo user and sample project (only if they do not exist)."

    def handle(self, *args, **options):
        User = get_user_model()
        user, created = User.objects.get_or_create(username="demo", defaults={"email": "demo@example.com"})
        if created:
            user.set_password("DemoPass123!")
            user.save()
        project, created = Project.objects.get_or_create(
            owner=user, name="Customer Support AI Assistant",
            defaults={"description": "Demo project for an AI-assisted support workflow.",
                      "business_goal": "Reduce repetitive support work while preserving human review."}
        )
        if created:
            Task.objects.bulk_create([
                Task(project=project, title="Collect support FAQs", priority="high", order=1),
                Task(project=project, title="Build retrieval API", priority="high", order=2),
                Task(project=project, title="Add human escalation", priority="medium", order=3),
            ])
        self.stdout.write(self.style.SUCCESS("Demo ready: username=demo, password=DemoPass123!"))
