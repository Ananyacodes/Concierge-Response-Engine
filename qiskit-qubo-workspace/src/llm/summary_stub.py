"""LLM summarization stub.

This function is a placeholder that accepts alert context and returns a short
summary. Replace with calls to an LLM provider (openai, local LLM, etc.)
in production.
"""
def summarize_alert(alert_context: dict) -> str:
    # naive stub: summarize key fields
    title = alert_context.get("title") or alert_context.get("event_type") or "Alert"
    score = alert_context.get("score", "?")
    hosts = alert_context.get("hosts", [])
    return f"{title} (score={score}) affecting {len(hosts)} host(s)."
