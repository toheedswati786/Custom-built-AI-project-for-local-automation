import json
import os
from typing import Dict, Any

class ActionSchema:
    @staticmethod
    def get_schema():
        return {
            "file_manager": {
                "create_file": {"path": "str", "content": "str"},
                "delete_file": {"path": "str"},
                "list_dir": {"path": "str"},
                "create_dir": {"path": "str"}
            },
            "terminal": {
                "run_command": {"command": "str"}
            },
            "browser": {
                "open_url": {"url": "str"},
                "click": {"selector": "str"},
                "type": {"selector": "str", "text": "str"},
                "capture_screenshot": {"path": "str"}
            },
            "input_output": {
                "move_mouse": {"x": "int", "y": "int"},
                "click_mouse": {"button": "str"},
                "type_text": {"text": "str"}
            }
        }

    @staticmethod
    def save_to_config(path: str = "C:/xampp/htdocs/AI/config/schema.json"):
        with open(path, "w") as f:
            json.dump(ActionSchema.get_schema(), f, indent=2)
