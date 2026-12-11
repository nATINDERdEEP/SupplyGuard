import json
import sqlite3
from urllib.request import Request, urlopen

from langchain_core.utils.function_calling import convert_to_openai_tool

from agent_tools import build_order_lookup_tool
from schemas import OrderMatch


def investigate_report(report: str, conn: sqlite3.Connection) -> OrderMatch:
    """Ask local Qwen for one order lookup and return the database-backed match."""
    lookup = build_order_lookup_tool(conn)
    payload = {
        "model": "qwen3.5:9b",
        "messages": [
            {
                "role": "system",
                "content": (
                    "Investigate the supplier report using the order lookup. "
                    "Use the supplier and product IDs from the report. "
                    "Omit reported_qty if the report gives no shipment quantity. "
                    "If a required ID is missing, ask for it instead of guessing."
                ),
            },
            {"role": "user", "content": report},
        ],
        "tools": [convert_to_openai_tool(lookup)],
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 256},
    }
    request = Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=180) as response:
        reply = json.load(response)

    match reply:
        case {"message": {"tool_calls": [{"function": {"name": name, "arguments": dict() as arguments}}]}}:
            if name != lookup.name:
                raise ValueError(f"Qwen requested an unexpected tool: {name!r}")
        case _:
            raise ValueError("Expected exactly one order lookup from Qwen with an arguments object.")

    validated = lookup.tool_call_schema.model_validate(arguments, strict=True, extra="forbid")
    result = lookup.invoke(validated.model_dump(exclude_unset=True))
    return OrderMatch.model_validate(result)


def clarification_for_match(match: OrderMatch) -> str | None:
    """Return the manager's clarification question when the order is unresolved."""
    if match.match_status == "matched":
        return None

    if match.match_status == "ambiguous":
        candidates = ", ".join(match.candidate_order_ids)
        return (
            f"Which open purchase order for supplier {match.supplier_id} "
            f"does the delay notice refer to ({candidates})?"
        )

    return (
        f"No open purchase order for supplier {match.supplier_id} matched the report. "
        "Could you verify the supplier ID, product, and any quantity on the delay notice?"
    )
