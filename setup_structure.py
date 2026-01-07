import os

# Create basic structure
dirs = [
    "C:/xampp/htdocs/AI/core",
    "C:/xampp/htdocs/AI/tools",
    "C:/xampp/htdocs/AI/config",
    "C:/xampp/htdocs/AI/workspace",
    "C:/xampp/htdocs/AI/logs"
]

for d in dirs:
    if not os.path.exists(d):
        os.makedirs(d)
        print(f"Created: {d}")

# Create __init__.py files
for d in ["core", "tools"]:
    with open(f"C:/xampp/htdocs/AI/{d}/__init__.py", "w") as f:
        pass
