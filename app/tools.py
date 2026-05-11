from datetime import datetime, timezone
from typing import Any, Dict


def tool_schemas() -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "name": "lookup_customer_context",
            "description": "Look up customer, account, or case context before answering.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string"},
                    "query": {"type": "string"},
                },
                "required": ["query"],
            },
        },
        {
            "type": "function",
            "name": "create_support_ticket",
            "description": "Create a support ticket from a user voice request.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                },
                "required": ["title", "description", "priority"],
            },
        },
        {
            "type": "function",
            "name": "schedule_follow_up",
            "description": "Schedule a follow-up action after the call.",
            "parameters": {
                "type": "object",
                "properties": {
                    "person": {"type": "string"},
                    "date_time": {"type": "string"},
                    "notes": {"type": "string"},
                },
                "required": ["person", "date_time", "notes"],
            },
        },
        {
            "type": "function",
            "name": "summarize_call_notes",
            "description": "Create structured call notes from a transcript.",
            "parameters": {
                "type": "object",
                "properties": {
                    "transcript": {"type": "string"},
                    "format": {"type": "string", "enum": ["bullets", "action_items", "crm"]},
                },
                "required": ["transcript"],
            },
        },
    ]


async def run_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()

    if name == "lookup_customer_context":
        return {
            "customer_id": args.get("customer_id", "unknown"),
            "matched_context": [
                "Customer has an active premium support plan.",
                "Last issue was resolved successfully.",
            ],
            "retrieved_at": now,
        }

    if name == "create_support_ticket":
        return {
            "ticket_id": f"TCK-{int(datetime.now().timestamp())}",
            "status": "created",
            "title": args["title"],
            "priority": args["priority"],
            "created_at": now,
        }

    if name == "schedule_follow_up":
        return {
            "status": "scheduled",
            "person": args["person"],
            "date_time": args["date_time"],
            "notes": args["notes"],
        }

    if name == "summarize_call_notes":
        transcript = args.get("transcript", "")
        return {
            "summary": transcript[:500],
            "action_items": ["Review transcript", "Confirm next step", "Update CRM"],
            "format": args.get("format", "bullets"),
        }

    raise ValueError(f"Unknown tool: {name}")
