import json
from typing import List, Dict, Any
from .ollama_client import OllamaClient

SYSTEM_PROMPT = """
You are a simple AI Automation Agent. 
Output ONLY JSON in this format:
{
  "tasks": [
    {
      "id": 1,
      "description": "task description",
      "depends_on": [],
      "actions": [
        {"tool": "terminal", "action": "run_command", "params": {"command": "start chrome"}}
      ]
    }
  ]
}

TOOLS:
- file_manager: create_file(path, content), delete_file(path), list_dir(path), create_dir(path)
- terminal: run_command(command)
- browser: open_url(url), search_google(query)
- verifier: file_exists(path)

RULES:
- No conversational text.
- If finished, output {"tasks": []}
- Use 'workspace/' for files.
"""

import re

class Planner:
    def __init__(self, client: OllamaClient):
        self.client = client

    def plan(self, user_input: str, state: Dict[str, Any] = None) -> Dict[str, Any]:
        prompt = f"User Request: {user_input}"
        if state:
            pruned_history = state.get("history", [])[-3:]
            prompt += f"\nLast results: {json.dumps(pruned_history)}"
            
        response = self.client.generate(prompt, system=SYSTEM_PROMPT).strip()
        
        # Extremely robust JSON extraction for tiny models
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            response = json_match.group(0)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            print(f"\n[!] AI Response was not clear JSON. RAW OUTPUT:\n{response}\n")
            return {"error": "The AI model is struggling to format its thoughts. Try a simpler request or a larger model."}
