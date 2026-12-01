
# Agentic AI Command Center

A Django REST Framework backend for AI-assisted project planning, task management, authentication, and audit tracking. The system converts user goals into structured project plans and tasks using a rule-based planning engine, with optional OpenAI integration.

## Features

- **AI-Assisted Project Planning** – Generate structured projects and tasks from user goals.
- **JWT Authentication** – Secure API access using access and refresh tokens.
- **Project Management** – Create, retrieve, update, and delete projects.
- **Task Management** – Create and manage tasks, priorities, and statuses.
- **Audit Logging** – Track important project and task activities.
- **User Data Isolation** – Users can access only their own projects and tasks.
- **REST API** – Built with Django REST Framework.
- **API Documentation** – Interactive Swagger UI and ReDoc documentation.
- **Automated Testing** – Test API functionality, authentication, and user access restrictions.
- **Dockerized Deployment** – Run the application inside a Docker container.
- **Persistent Storage** – Docker volumes preserve SQLite database data across container recreation.
- **LLM Integration** – Optional OpenAI integration with rule-based fallback.

## Tech Stack

- **Language:** Python
- **Backend:** Django, Django REST Framework
- **Authentication:** JWT, SimpleJWT
- **Database:** SQLite
- **AI Integration:** OpenAI API
- **API Documentation:** drf-spectacular, Swagger UI, ReDoc
- **Containerization:** Docker
- **Testing:** Django Test Framework

## Architecture

```text
Client / Swagger UI
        |
        v
Django REST Framework API
        |
        +---- JWT Authentication
        |
        +---- Project Management
        |
        +---- Task Management
        |
        +---- AI Planning Service
        |        |
        |        +---- Rule-Based Planner
        |        |
        |        +---- Optional OpenAI Integration
        |
        +---- Audit Logging
        |
        v
SQLite Database
        |
        v
Docker Persistent Volume
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register a new user |
| POST | `/api/auth/token/` | Obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| POST | `/api/ai/plan/` | Generate an AI-assisted project plan |
| GET | `/api/projects/` | List user projects |
| POST | `/api/projects/` | Create a project |
| GET | `/api/projects/{id}/` | Retrieve project details |
| PUT/PATCH | `/api/projects/{id}/` | Update project |
| DELETE | `/api/projects/{id}/` | Delete project |
| GET | `/api/projects/{id}/tasks/` | List project tasks |
| POST | `/api/projects/{id}/tasks/` | Create project task |
| GET | `/api/projects/{id}/audit/` | Retrieve project audit history |
| GET | `/api/tasks/` | List user tasks |
| GET | `/api/tasks/{id}/` | Retrieve task |
| PATCH | `/api/tasks/{id}/` | Update task |
| DELETE | `/api/tasks/{id}/` | Delete task |

## Getting Started

### Prerequisites

- Python 3.10+
- Git
- Docker Desktop (optional)

### Local Installation

Clone the repository:

```bash
git clone https://github.com/vishuuu09/agentic-ai-command-center-django.git
cd agentic-ai-command-center-django
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your environment file:

```powershell
Copy-Item .env.example .env
```

Apply migrations:

```bash
python manage.py migrate
```

Run the development server:

```bash
python manage.py runserver
```

The API will be available at:

```text
http://127.0.0.1:8000/
```

## API Documentation

Swagger UI:

```text
http://127.0.0.1:8000/api/docs/
```

ReDoc:

```text
http://127.0.0.1:8000/api/redoc/
```

OpenAPI Schema:

```text
http://127.0.0.1:8000/api/schema/
```

## Authentication

The API uses JWT authentication.

Obtain tokens by sending a POST request to:

```text
/api/auth/token/
```

Example request:

```json
{
    "username": "your_username",
    "password": "your_password"
}
```

Use the access token in authenticated requests:

```text
Authorization: Bearer <access_token>
```

## AI Planning Workflow

1. Submit a project goal and optional context.
2. The planning service generates a structured plan.
3. A project is created in the database.
4. Tasks are generated with priorities and descriptions.
5. Users manage task status through the REST API.
6. Important actions are recorded in the audit log.

The application supports an offline rule-based planner and optional OpenAI integration.

## Running Tests

Execute the automated test suite:

```bash
python manage.py test
```

The test suite covers API functionality, project creation, AI planning, validation, task updates, and user access isolation.

## Docker Deployment

Build the Docker image:

```bash
docker build -t agentic-ai-command-center .
```

Create a persistent volume:

```bash
docker volume create agentic-ai-data
```

Run the container:

```bash
docker run -d \
  --name agentic-ai-container \
  -p 8000:8000 \
  -e DB_PATH=/data/db.sqlite3 \
  -v agentic-ai-data:/data \
  agentic-ai-command-center
```

Check container logs:

```bash
docker logs agentic-ai-container
```

Access Swagger documentation:

```text
http://127.0.0.1:8000/api/docs/
```

### Persistent Storage

The SQLite database is stored in a Docker volume mounted at `/data`.

This ensures database records remain available when the application container is removed and recreated.

Persistence was verified by recreating the Docker container and confirming that previously created users and projects remained accessible.

## Environment Variables

Configure environment variables in your `.env` file.

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Debug mode |
| `ALLOWED_HOSTS` | Allowed application hosts |
| `OPENAI_API_KEY` | Optional OpenAI API key |
| `DB_PATH` | SQLite database path |

Never commit credentials, API keys, or environment files to GitHub.

## Future Improvements

- PostgreSQL integration
- Production deployment with Gunicorn
- Redis and background task processing
- Advanced multi-agent orchestration using LangGraph
- Role-based permissions
- Frontend dashboard
- CI/CD pipeline
- Cloud deployment

## Author

**Sai Vishal Mittapalli**

- GitHub: [@vishuuu09](https://github.com/vishuuu09)
- LinkedIn: [Sai Vishal Mittapalli](https://linkedin.com/in/sai-vishal-mittapalli-206676357/)

---

If you found this project useful, consider giving it a ⭐.
