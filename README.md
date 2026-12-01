# Agentic AI Command Center — Django REST Framework

A portfolio-ready backend that turns a natural-language business goal into a structured project plan, stores the project and tasks, and exposes secure REST APIs.

**Stack:** Python, Django, Django REST Framework, SimpleJWT, SQLite, OpenAI API (optional), Django ORM, Pytest-style Django tests.

## What it does

- JWT authentication (access + refresh tokens).
- User registration.
- Project CRUD APIs.
- Task CRUD APIs with priority and status.
- AI planning endpoint: natural-language goal → project + actionable tasks.
- Offline rule-based planner works without an API key.
- Optional OpenAI planner via environment variables.
- Owner-level data isolation: users can only access their own projects and tasks.
- Audit events for project/task changes and AI plan generation.
- Automated API tests.
- Django admin interface.

## 1. Run on Windows (PowerShell)

Open PowerShell in this project folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the same terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Create database tables and an admin user:

```powershell
python manage.py makemigrations core
python manage.py migrate
python manage.py createsuperuser
```

Start the server:

```powershell
python manage.py runserver
```

API base URL: `http://127.0.0.1:8000/api/`  
Admin: `http://127.0.0.1:8000/admin/`

## 2. Quick start: register and get a token

Register a user:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/auth/register/ -ContentType "application/json" -Body '{"username":"vishal","email":"vishal@example.com","password":"StrongPass123!"}'
```

Get JWT tokens:

```powershell
$tokens = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/auth/token/ -ContentType "application/json" -Body '{"username":"vishal","password":"StrongPass123!"}'
$access = $tokens.access
```

Call the AI planner:

```powershell
$headers = @{ Authorization = "Bearer $access" }
$body = @{ goal = "Build an AI-powered customer support assistant"; context = "Use Django REST APIs, retrieval and human escalation" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/ai/plan/ -Headers $headers -ContentType "application/json" -Body $body
```

The endpoint creates a Project and its Tasks in SQLite. It works offline by default.

## 3. Optional OpenAI integration

The project does not require an API key. To enable the optional LLM planner, edit `.env`:

```env
USE_OPENAI=True
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

Restart the server. If the LLM call fails, the planner automatically falls back to the offline planner.

Never commit `.env` or expose your API key in GitHub.

## 4. API endpoints

All endpoints except registration and token endpoints require `Authorization: Bearer <access_token>`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | Register a user |
| POST | `/api/auth/token/` | Obtain access + refresh JWT |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| POST | `/api/ai/plan/` | Generate a project and tasks from a goal |
| GET, POST | `/api/projects/` | List/create your projects |
| GET, PUT, PATCH, DELETE | `/api/projects/{id}/` | Retrieve/update/delete a project |
| GET | `/api/projects/{id}/audit/` | View project audit history |
| POST | `/api/projects/{id}/tasks/` | Add a task to a project |
| GET | `/api/tasks/` | List your tasks |
| GET, PUT, PATCH, DELETE | `/api/tasks/{id}/` | Retrieve/update/delete a task |

## 5. Run tests

Stop the server with `Ctrl+C`, then run:

```powershell
python manage.py test
```

Expected: 5 tests pass.

## 6. Example project structure

```text
agentic-ai-command-center-django/
├── config/                 # Django settings and root URLs
├── core/
│   ├── management/         # Demo data command
│   ├── migrations/
│   ├── services/
│   │   └── planner.py      # Offline + optional OpenAI planner
│   ├── models.py           # Project, Task, AuditEvent
│   ├── serializers.py      # DRF serializers
│   ├── views.py            # API views and viewsets
│   └── urls.py
├── tests/
├── .env.example
├── manage.py
└── requirements.txt
```

## 7. How to explain this in an interview

"I built a Django REST Framework backend for an AI project command center. Users authenticate using JWT and can manage projects and tasks through REST APIs. The AI planning endpoint accepts a natural-language goal and converts it into structured tasks. I implemented an offline planner so the workflow remains usable without an external LLM, with an optional OpenAI integration and fallback handling. I also added ownership-based data isolation, audit logging, serializers, and automated API tests."

## Important honesty note

The included planner is a working baseline and the OpenAI integration is optional. Before claiming advanced autonomous multi-agent orchestration, add and test real agent/tool execution. This project demonstrates Django, DRF, REST APIs, JWT, ORM, validation, persistence, testing, and an LLM-assisted planning workflow.
