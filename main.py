import sys
import os
import argparse
import json
import time

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.ollama_client import OllamaClient
from core.planner import Planner
from core.validator import Validator
from core.executor import Executor
from core.memory import Memory

class TaskState:
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"

def run_agent(user_input: str, planner, validator, executor, memory, max_iterations: int = 15):
    print(f"\n[🚀] Starting Advanced Task: {user_input}")
    
    # State tracking
    full_process_state = {
        "goal": user_input,
        "tasks": [],
        "history": [],
        "completed_task_ids": []
    }

    for iteration in range(max_iterations):
        print(f"\n--- Iteration {iteration + 1}/{max_iterations} ---")
        
        # 1. Planning / Re-planning
        # Planner now prunes history internally to save context tokens
        plan_data = planner.plan(user_input, state=full_process_state)
        
        if "clarify" in plan_data:
            print(f"\n[?] Agent Question: {plan_data['clarify']}")
            answer = input("Response > ")
            full_process_state["history"].append({"query": plan_data['clarify'], "response": answer})
            continue

        if "error" in plan_data:
            print(f"[!] Plan Error: {plan_data['error']}")
            break

        new_tasks = plan_data.get("tasks", [])
        if not new_tasks and "clarify" not in plan_data:
            print("[✔] No more tasks. Project complete!")
            break

        # Update state with new/updated tasks while preserving existing statuses
        current_tasks = {t['id']: t for t in full_process_state["tasks"]}
        for t in new_tasks:
            tid = t.get('id')
            if tid in current_tasks:
                # Merge: Update description/actions but KEEP status if already completed
                for key in ['description', 'actions', 'depends_on']:
                    if key in t:
                        current_tasks[tid][key] = t[key]
            else:
                # New task
                current_tasks[tid] = t
        
        full_process_state["tasks"] = list(current_tasks.values())
        
        # 2. Dependency Resolution & Task Selection
        # Find the first task that is pending and has no unmet dependencies
        task_to_run = None
        for t in new_tasks:
            if t.get("status") in [TaskState.SUCCESS, TaskState.FAILED]:
                continue
            
            deps = t.get("depends_on", [])
            if all(dep_id in full_process_state["completed_task_ids"] for dep_id in deps):
                task_to_run = t
                break
        
        if not task_to_run:
            print("[!] Deadlock or all tasks done. Check plan.")
            break

        print(f"[*] Executing Sub-task {task_to_run['id']}: {task_to_run['description']}")
        
        # 3. Execution of actions within the sub-task
        actions = task_to_run.get("actions", [])
        task_success = True
        task_results = []

        for action in actions:
            print(f"  > Action: {action['tool']}.{action['action']}...")
            
            # Validation (Safety Check)
            validated_item = validator.validate_action(action)
            # Re-wrap for validator compatible format
            valid, msg = validated_item
            if not valid:
                print(f"    [!] Blocked: {msg}")
                task_results.append({"action": action, "status": "blocked", "error": msg})
                task_success = False
                break
            
            if msg == "CONTINUE_WITH_CONFIRMATION":
                confirm = input(f"    [?] Confirm {action['action']}? (y/n): ")
                if confirm.lower() != 'y':
                    task_results.append({"action": action, "status": "skipped"})
                    task_success = False
                    break

            # Execute
            res = executor.execute({**action, "validated": True})
            print(f"    [+] Result: {str(res)[:100]}...")
            task_results.append({"action": action, "status": "done", "result": res})
            
            # If a verifier failed, we might consider the task failed
            if action['tool'] == 'verifier' and isinstance(res, dict) and (res.get('exists') == False or res.get('found') == False or res.get('reachable') == False):
                print("    [!] Verification failed.")
                task_success = False
                break
        
        # 4. State Update & Reflection
        task_to_run["status"] = TaskState.SUCCESS if task_success else TaskState.FAILED
        if task_success:
            full_process_state["completed_task_ids"].append(task_to_run["id"])
        
        full_process_state["history"].append({
            "task_id": task_to_run["id"],
            "results": task_results,
            "success": task_success
        })

    memory.log_interaction(user_input, full_process_state, "Completed")
    return full_process_state

def main():
    parser = argparse.ArgumentParser(description="Advanced Hierarchical AI Agent")
    parser.add_argument("prompt", nargs="?", help="Start a complex workflow")
    parser.add_argument("--model", default="tinyllama", help="Ollama model (Recommended: tinyllama for low resources, phi3 for balance)")
    args = parser.parse_args()

    client = OllamaClient(model=args.model)
    planner = Planner(client)
    validator = Validator()
    executor = Executor()
    memory = Memory()

    if args.prompt:
        run_agent(args.prompt, planner, validator, executor, memory)
        return

    print("=== Hierarchical Agent: Deep Reasoning Mode ===")
    while True:
        try:
            cmd = input("\nGoal > ")
            if cmd.lower() in ["exit", "quit"]: break
            if not cmd.strip(): continue
            run_agent(cmd, planner, validator, executor, memory)
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"[!] Core Error: {e}")

if __name__ == "__main__":
    main()
