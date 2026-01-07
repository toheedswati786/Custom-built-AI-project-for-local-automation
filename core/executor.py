from tools import file_manager, terminal, input_output, browser, verifier

class Executor:
    def execute(self, action_item: dict):
        tool = action_item.get("tool")
        action = action_item.get("action")
        params = action_item.get("params", {})
        
        if not action_item.get("validated", False):
            # Auto-validate for now if not flagged (safety should be in tool itself or logic)
            pass

        try:
            if tool == "file_manager":
                target_module = file_manager
            elif tool == "terminal":
                target_module = terminal
            elif tool == "input_output":
                target_module = input_output
            elif tool == "browser":
                target_module = browser
            elif tool == "verifier":
                target_module = verifier
            else:
                return f"Tool '{tool}' not found."
            
            if not hasattr(target_module, action):
                return f"Action '{action}' not found in tool '{tool}'."
            
            func = getattr(target_module, action)
            return func(**params)
        except Exception as e:
            return f"Execution error: {str(e)}"
