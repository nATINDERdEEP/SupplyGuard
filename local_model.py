"""One bounded tool-selection call to local Ollama; shared by the three roles."""
import json
from time import monotonic
from urllib.request import Request, urlopen

from langchain_core.utils.function_calling import convert_to_openai_tool


def choose_tool(role, instructions, evidence, tools):
    messages = [{"role":"system","content":instructions},
                {"role":"user","content":json.dumps(evidence, ensure_ascii=False)}]
    body = {"model":"qwen3.5:9b", "messages":messages,
            "tools":[convert_to_openai_tool(t) for t in tools], "stream":False, "think":False,
            "options":{"temperature":0, "num_ctx":8192, "num_predict":256}}
    started = monotonic()
    req = Request("http://127.0.0.1:11434/api/chat", data=json.dumps(body).encode(),
                  headers={"Content-Type":"application/json"})
    with urlopen(req, timeout=180) as response:
        reply = json.load(response)
    calls = reply.get("message", {}).get("tool_calls", [])
    audit = {"agent":role, "model":reply.get("model"), "messages":messages,
             "available_tools":[t.name for t in tools], "tool_calls":calls,
             "seconds":round(monotonic()-started,3), "input_tokens":reply.get("prompt_eval_count"),
             "output_tokens":reply.get("eval_count")}
    return calls, audit


def invoke_selected(tools, calls):
    if not isinstance(calls,list) or len(calls) != 1:
        raise ValueError("Expected exactly one tool call")
    function = calls[0].get("function", {})
    selected = next((t for t in tools if t.name == function.get("name")), None)
    if selected is None:
        raise ValueError("Unknown tool requested")
    args = selected.tool_call_schema.model_validate(function.get("arguments"), strict=True, extra="forbid")
    return selected.name, selected.invoke(args.model_dump(exclude_unset=True))
