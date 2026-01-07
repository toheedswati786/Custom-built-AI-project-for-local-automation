import subprocess
import shlex

def run_command(command: str):
    try:
        # Avoid shell=True for security. Use shlex to split the command string.
        args = shlex.split(command)
        result = subprocess.run(args, capture_output=True, text=True, timeout=30)
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode
        }
    except Exception as e:
        return {"error": str(e)}
