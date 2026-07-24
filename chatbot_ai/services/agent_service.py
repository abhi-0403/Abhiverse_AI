import json
import re
from django.conf import settings
from langchain_ollama import ChatOllama
from .tools import calculator, get_current_time

llm = ChatOllama(
    model=getattr(settings, "OLLAMA_MODEL", "minimax-m3:cloud"),
    temperature=0,  # important: reduce creativity for planner
)

TOOLS = {
    "calculator": calculator,
    "get_current_time": get_current_time,
}

SYSTEM_PLANNER = """You are a strict tool router.
Return ONLY valid JSON. No markdown. No explanation.

Available tools:
1) calculator -> {"expression":"..."}
2) get_current_time -> {"timezone":"Asia/Kolkata"}

Rules:
- If user asks math/calculation, use calculator.
- If user asks current time/date/timezone, use get_current_time.
- Otherwise use none.

Output format exactly:
{"tool_name":"calculator","arguments":{"expression":"2+2"}}
or
{"tool_name":"get_current_time","arguments":{"timezone":"UTC"}}
or
{"tool_name":"none","final_answer":"..."}
"""

def _call_llm(prompt: str) -> str:
    resp = llm.invoke(prompt)
    content = getattr(resp, "content", "")
    return str(content).strip()

def _extract_json(text: str):
    text = text.strip()

    # direct JSON
    try:
        return json.loads(text)
    except Exception:
        pass

    # fenced json
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))

    # first json object fallback
    m2 = re.search(r"(\{.*\})", text, re.DOTALL)
    if m2:
        return json.loads(m2.group(1))

    raise ValueError("No JSON found in model output")

def _heuristic_tool_pick(user_message: str):
    msg = user_message.lower()
    if any(k in msg for k in ["calculate", "what is", "solve", "+", "-", "*", "/", "sqrt", "log", "pi", "%", "**", "floor", "ceil"]):
        return {"tool_name": "calculator", "arguments": {"expression": user_message}}
    if any(k in msg for k in ["time", "date", "timezone", "utc", "ist"]):
        return {"tool_name": "get_current_time", "arguments": {"timezone": "Asia/Kolkata"}}
    return {"tool_name": "none"}

def run_agent(user_message: str) -> dict:
    planner_prompt = f"{SYSTEM_PLANNER}\nUser: {user_message}"
    raw_plan = _call_llm(planner_prompt)

    try:
        plan = _extract_json(raw_plan)
    except Exception:
        # hard fallback so tools still work
        plan = _heuristic_tool_pick(user_message)

    tool_name = plan.get("tool_name")

    if tool_name == "none":
        # direct answer path
        final = _call_llm(f"Answer clearly:\nUser: {user_message}")
        return {"final_answer": final, "tool_used": None, "tool_result": None}

    if tool_name not in TOOLS:
        return {"final_answer": "Unknown tool selected.", "tool_used": None, "tool_result": None}

    args = plan.get("arguments", {}) or {}

    # If planner passed full sentence for calculator, extract clean expression
    if tool_name == "calculator":
        expr = args.get("expression", user_message)
        args = {"expression": expr}

    if tool_name == "get_current_time":
        tz = args.get("timezone") or "Asia/Kolkata"
        args = {"timezone": tz}

    tool_result = TOOLS[tool_name](**args)

    final_prompt = f"""
User question: {user_message}
Tool used: {tool_name}
Tool output: {tool_result}

Give final answer to user in a natural way.
"""
    final_answer = _call_llm(final_prompt)

    return {
        "final_answer": final_answer,
        "tool_used": tool_name,
        "tool_result": tool_result,
    }