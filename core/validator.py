import os
import json
from typing import List, Dict, Any, Tuple

class Validator:
    def __init__(self, workspace_root: str = "C:/xampp/htdocs/AI/workspace"):
        self.workspace_root = os.path.abspath(workspace_root)
        self.forbidden_commands = ["rm -rf /", "format", "del /s", "mkfs"]
        self.destructive_actions = ["delete_file", "run_command"]

    def is_within_workspace(self, path: str) -> bool:
        # Normalize the path and ensure it's not trying to escape the workspace
        workspace_root = os.path.normpath(self.workspace_root)
        
        if os.path.isabs(path):
            abs_path = os.path.normpath(path)
        else:
            abs_path = os.path.normpath(os.path.join(workspace_root, path))
            
        return abs_path.startswith(workspace_root)

    def validate_action(self, action_item: Dict[str, Any]) -> Tuple[bool, str]:
        tool = action_item.get("tool")
        action = action_item.get("action")
        params = action_item.get("params", {})

        # Check path safety for file operations
        if tool == "file_manager":
            path = params.get("path", "")
            if not self.is_within_workspace(path):
                return False, f"Access denied: Path '{path}' is outside workspace."

        # Check terminal command safety
        if tool == "terminal" and action == "run_command":
            cmd = params.get("command", "").lower()
            for forbidden in self.forbidden_commands:
                if forbidden in cmd:
                    return False, f"Forbidden command detected: {cmd}"

        # Flag destructive actions for user confirmation
        if action in self.destructive_actions:
            return True, "CONTINUE_WITH_CONFIRMATION"

        return True, "OK"

    def validate_plan(self, plan: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        validated_plan = []
        for item in plan:
            success, message = self.validate_action(item)
            item["validated"] = success
            item["validation_message"] = message
            validated_plan.append(item)
        return validated_plan
