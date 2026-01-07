import json
from typing import List, Dict, Any
from .ollama_client import OllamaClient

SYSTEM_PROMPT = """
You are a Hierarchical AI Automation Agent. You solve complex tasks by decomposing them into a structured task tree.

### OPERATIONAL RULES:
1. **HIERARCHY**: Break high-level goals into sub-tasks. Each sub-task has a list of atomic actions.
2. **DEPENDENCIES**: Identify which sub-tasks depend on others.
3. **SELF-REFLECTION**: After observing execution results, you must decide if the sub-task succeeded or requires a retry/pivot.
4. **JSON SCHEMA**:
   {
     "goal_assessment": "Short thought on the main objective",
     "tasks": [
       {
         "id": 1,
         "description": "Short description of this sub-task",
         "depends_on": [], 
         "actions": [
           {"tool": "file_manager", "action": "create_dir", "params": {"path": "workspace/src"}},
           ...
         ]
       }
     ]
   }
5. **TERMINATION**: Output an empty tasks list `{"tasks": []}` ONLY when the entire goal is met.
6. **CLARIFICATION**: If the request is too vague, add a "clarify": "Question here" field to the root object.

### TOOLSET:
- file_manager: create_file, delete_file, list_dir, create_dir, move_file
- terminal: run_command
- browser: search_google, open_url, get_page_text
- input_output: move_mouse, click_mouse, type_text, press_key
- verifier: file_exists, content_contains, url_reachable, check_dir_index

### STRATEGY:
- Always use 'verifier' after writing files or running commands to confirm success.
- If a step fails, the next plan should include a fix.
"""

import re

class Planner:
    def __init__(self, client: OllamaClient):
        self.client = client

    def plan(self, user_input: str, state: Dict[str, Any] = None) -> Dict[str, Any]:
        prompt = f"User Request: {user_input}"
        if state:
            # Prune history to avoid context window explosion (keep last 5 entries)
            pruned_state = state.copy()
            if len(pruned_state.get("history", [])) > 5:
                pruned_state["history"] = pruned_state["history"][-5:]
            prompt += f"\n\nCurrent Execution State: {json.dumps(pruned_state, indent=2)}"
            
        response = self.client.generate(prompt, system=SYSTEM_PROMPT).strip()
        
        # Robust JSON cleaning with regex
        json_match = re.search(r'(\{.*\})|(\[.*\])', response, re.DOTALL)
        if json_match:
            response = json_match.group(0)
        
        try:
            plan_data = json.loads(response)
            return plan_data
        except json.JSONDecodeError:
            print(f"[!] Parsing error in Planner response: {response[:500]}...")
            return {"error": "Invalid JSON", "raw": response}
