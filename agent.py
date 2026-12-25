import os
import requests
from google import genai
from google.genai import types

BASE_URL = os.environ.get("FLASK_BASE_URL", "http://127.0.0.1:5000")
MODEL_ID = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
MAX_STEPS = 6


def _parse_json_or_text(resp: requests.Response) -> dict:
    """Return parsed JSON if available, otherwise wrap plain text."""
    try:
        data = resp.json()
        return data if isinstance(data, dict) else {"data": data}
    except ValueError:
        return {"message": resp.text.strip()}


# --- Tools ---

def list_tasks() -> dict:
    """List all tasks currently in the task manager, including each task's ID and title."""
    resp = requests.get(f"{BASE_URL}/tasks", timeout=10)
    resp.raise_for_status()
    return {"tasks": resp.json()}


def add_task(title: str) -> dict:
    """Create a new task with the given title."""
    resp = requests.post(f"{BASE_URL}/tasks", json={"title": title}, timeout=10)
    resp.raise_for_status()
    result = _parse_json_or_text(resp)
    result.setdefault("status", "added")
    result.setdefault("title", title)
    return result


def delete_task(task_id: int) -> dict:
    """Delete a task permanently by its numeric ID."""
    resp = requests.delete(f"{BASE_URL}/tasks/{int(task_id)}", timeout=10)
    resp.raise_for_status()
    result = _parse_json_or_text(resp)
    result.setdefault("status", "deleted")
    result.setdefault("task_id", int(task_id))
    return result


TOOLS = {
    "list_tasks": list_tasks,
    "add_task": add_task,
    "delete_task": delete_task,
}


# --- Agent Loop ---

def run_agent(user_prompt: str) -> str:
    client = genai.Client()

    config = types.GenerateContentConfig(
        system_instruction=(
            "You are a helpful task manager assistant. "
            "Use your tools to list, add, or delete tasks when requested. "
            "When deleting a task by name or description, call list_tasks first to find its ID."
        ),
        tools=list(TOOLS.values()),
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0.2,
    )

    contents: list[types.Content] = [
        types.Content(role="user", parts=[types.Part.from_text(text=user_prompt)])
    ]

    try:
        for step in range(1, MAX_STEPS + 1):
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=contents,
                config=config,
            )

            model_content = response.candidates[0].content
            contents.append(model_content)

            function_calls = [
                part.function_call
                for part in model_content.parts
                if part.function_call is not None
            ]

            if not function_calls:
                return response.text or "(No text response returned.)"

            tool_response_parts: list[types.Part] = []
            for call in function_calls:
                name = call.name
                args = dict(call.args or {})
                print(f"[step {step}] calling {name}({args})")

                func = TOOLS.get(name)
                if func is None:
                    result = {"error": f"Unknown tool: {name}"}
                else:
                    try:
                        result = func(**args)
                    except requests.HTTPError as exc:
                        status_code = exc.response.status_code if exc.response else "unknown"
                        result = {"error": f"HTTP {status_code} from Flask API: {exc}"}
                    except Exception as exc:
                        result = {"error": str(exc)}

                print(f"[step {step}] result -> {result}")
                tool_response_parts.append(
                    types.Part.from_function_response(name=name, response=result)
                )

            contents.append(types.Content(role="user", parts=tool_response_parts))

        return "Stopped after reaching the maximum number of steps."
    finally:
        client.close()


if __name__ == "__main__":
    prompt = input("Ask your task agent: ").strip()
    if prompt:
        reply = run_agent(prompt)
        print("\nAgent:", reply)
