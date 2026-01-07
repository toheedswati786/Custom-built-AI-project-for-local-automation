import os
import requests

def file_exists(path: str):
    workspace_root = "C:/xampp/htdocs/AI/workspace"
    full_path = os.path.join(workspace_root, path) if not os.path.isabs(path) else path
    exists = os.path.exists(full_path)
    return {"exists": exists, "path": path}

def content_contains(path: str, substring: str):
    workspace_root = "C:/xampp/htdocs/AI/workspace"
    full_path = os.path.join(workspace_root, path) if not os.path.isabs(path) else path
    if not os.path.exists(full_path):
        return {"error": "File not found", "path": path}
    
    with open(full_path, "r", errors="ignore") as f:
        content = f.read()
    
    found = substring.lower() in content.lower()
    return {"found": found, "substring": substring}

def url_reachable(url: str):
    try:
        response = requests.head(url, timeout=5)
        return {"status": response.status_code, "reachable": response.status_code < 400}
    except Exception as e:
        return {"reachable": False, "error": str(e)}

def check_dir_index(path: str, expected_files: list):
    workspace_root = "C:/xampp/htdocs/AI/workspace"
    full_path = os.path.join(workspace_root, path) if not os.path.isabs(path) else path
    if not os.path.exists(full_path):
        return {"error": "Directory not found"}
    
    actual_files = os.listdir(full_path)
    missing = [f for f in expected_files if f not in actual_files]
    return {"all_present": len(missing) == 0, "missing": missing}
