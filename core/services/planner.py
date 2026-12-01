import json
import os

def _rule_based_plan(goal: str, context: str = ""):
    """Reliable offline planner; no API key or network required."""
    goal_clean = goal.strip().rstrip(".")
    context_line = f"Context: {context.strip()}" if context.strip() else "Context: not provided"
    return {
        "project_name": (goal_clean[:70].title() or "New AI Project"),
        "project_description": f"Execution plan generated for: {goal_clean}. {context_line}",
        "business_goal": goal_clean,
        "tasks": [
            {"title": "Clarify requirements and success criteria", "description": "Identify users, inputs, expected outputs, constraints, and measurable acceptance criteria.", "priority": "high"},
            {"title": "Design the backend and data model", "description": "Define API resources, database entities, validation rules, and access permissions.", "priority": "high"},
            {"title": "Implement the core workflow", "description": "Build the main business logic and connect the required services or tools.", "priority": "high"},
            {"title": "Add validation, error handling, and logging", "description": "Handle invalid inputs, expected failures, and useful operational events.", "priority": "medium"},
            {"title": "Write tests and verify the API", "description": "Cover successful requests, invalid data, permissions, and important edge cases.", "priority": "medium"},
            {"title": "Document and prepare deployment", "description": "Document setup, endpoints, environment variables, and deployment steps.", "priority": "low"},
        ],
        "provider": "rule-based"
    }

def generate_plan(goal: str, context: str = ""):
    use_openai = os.getenv("USE_OPENAI", "False").lower() == "true"
    api_key = os.getenv("OPENAI_API_KEY")
    if not (use_openai and api_key):
        return _rule_based_plan(goal, context)

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = (
            "Create a practical software project plan. Return ONLY valid JSON with keys "
            "project_name, project_description, business_goal, tasks. tasks must be an array "
            "of 4 to 8 objects with title, description, priority (low, medium, high). "
            "Avoid vague tasks. User goal: " + goal + "\nContext: " + context
        )
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": "You are a careful technical project planner."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        data = json.loads(response.choices[0].message.content)
        data["provider"] = "openai"
        return data
    except Exception:
        # Keep the API usable even if the external LLM is unavailable.
        result = _rule_based_plan(goal, context)
        result["provider"] = "rule-based-fallback"
        return result
