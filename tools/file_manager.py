import os
import shutil
from typing import Dict, Any

def create_file(path: str, content: str):
    full_path = get_full_path(path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as f:
        f.write(content)
    return f"File created: {path}"

def delete_file(path: str):
    full_path = get_full_path(path)
    if os.path.isfile(full_path):
        os.remove(full_path)
        return f"File deleted: {path}"
    elif os.path.isdir(full_path):
        shutil.rmtree(full_path)
        return f"Directory deleted: {path}"
    return f"Path not found: {path}"

def list_dir(path: str):
    full_path = get_full_path(path)
    if os.path.exists(full_path):
        return os.listdir(full_path)
    return f"Path not found: {path}"

def create_dir(path: str):
    full_path = get_full_path(path)
    os.makedirs(full_path, exist_ok=True)
    return f"Directory created: {path}"

def move_file(src: str, dst: str):
    full_src = get_full_path(src)
    full_dst = get_full_path(dst)
    if os.path.exists(full_src):
        os.makedirs(os.path.dirname(full_dst), exist_ok=True)
        shutil.move(full_src, full_dst)
        return f"Moved {src} to {dst}"
    return f"Source not found: {src}"

def get_full_path(path: str) -> str:
    workspace_root = os.path.normpath("C:/xampp/htdocs/AI/workspace")
    if os.path.isabs(path):
        full_path = os.path.normpath(path)
    else:
        full_path = os.path.normpath(os.path.join(workspace_root, path))
    
    if not full_path.startswith(workspace_root):
        raise ValueError(f"Path '{path}' is outside the authorized workspace.")
    return full_path
