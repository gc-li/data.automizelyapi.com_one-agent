"""
@Author: h.jin
@File: plan_tools.py
@Time: 2025/12/20
@Desc: Plan management tools - functions for task planning and tracking
"""
import json


def update_plan(plan_items: list[dict]) -> str:
    """Update and normalize a user-visible multi-step execution plan.

    **When to Use This Tool:**
    - At the START of complex multi-step workflows (e.g., Map->Fix->Publish, Combined Listing creation)
    - AFTER completing each major step to mark it complete and update the plan
    - When the workflow changes direction based on new information
    **When NOT to Use:**
    - Simple single-step operations (e.g., single product search, status check)
    - Trivial queries that don't require a multi-step workflow
    **How This Works:**
    1. **Initial Planning:** When starting a complex task, call this with all planned steps marked as `pending`
    2. **Progress Updates:** After completing each step, call this to mark the step as `completed` and
       optionally add newly discovered steps
    3. **Plan Visibility:** The plan is displayed to users so they understand the workflow and current progress

    Args:
        plan_items (list[dict]): List of items with fields:
            - step (int, optional): Sequential step number from 1 to n.
            - action (str): Brief description of the action (e.g., "Search products", "Map to channel")
            - status (str): One of "pending", "in_progress", "completed", "skipped", "failed".
            - details (str, optional): Additional info or context for the step.

    Normalization behavior:
        - Items are sorted (prefer explicit step), then re-numbered sequentially 1..n.
        - If multiple items are "in_progress", only the first is kept; others become "pending".

    Returns:
        JSON string: {"message","plan","summary"} or {"error": "..."} when input is not a non-empty list.
    """

    if not isinstance(plan_items, list) or not plan_items:
        return json.dumps({"error": "plan_items must be a non-empty list"})

    allowed_statuses = {"pending", "in_progress", "completed", "skipped", "failed"}
    normalized_items = []
    for idx, raw_item in enumerate(plan_items):
        item = raw_item if isinstance(raw_item, dict) else {}

        # step: renumbered to 1..n.
        step = idx + 1

        # action: ensure non-empty string for UI display.
        raw_action = item.get("action", f"Step {idx + 1}")
        action = str(raw_action).strip()

        # status: coerce invalid/missing to pending.
        raw_status = item.get("status", "pending")
        status = str(raw_status).strip()
        if status not in allowed_statuses:
            status = "pending"

        # details: always a string.
        raw_details = item.get("details", "")
        details = str(raw_details).strip()

        normalized_items.append(
            {
                "step": step,
                "action": action,
                "status": status,
                "details": details,
            }
        )

    # Calculate progress statistics
    total_steps = len(normalized_items)
    completed_steps = sum(1 for item in normalized_items if item["status"] == "completed")
    in_progress_steps = sum(1 for item in normalized_items if item["status"] == "in_progress")
    failed_steps = sum(1 for item in normalized_items if item["status"] == "failed")

    # If multiple steps are marked in_progress, keep the first and downgrade the rest.
    if in_progress_steps > 1:
        seen_in_progress = False
        for item in normalized_items:
            if item["status"] != "in_progress":
                continue
            if not seen_in_progress:
                seen_in_progress = True
            else:
                item["status"] = "pending"
        in_progress_steps = 1

    # Find current step (first in_progress or first pending after last completed)
    current_step_action = None
    for item in normalized_items:
        if item["status"] in ("in_progress", "pending"):
            current_step_action = item["action"]
            break

    result = {
        "message": "Plan updated successfully",
        "plan": normalized_items,
        "summary": {
            "total_steps": total_steps,
            "completed": completed_steps,
            "in_progress": in_progress_steps,
            "failed": failed_steps,
            "current_step": current_step_action or "All steps completed",
        },
    }

    return json.dumps(result, ensure_ascii=False)
