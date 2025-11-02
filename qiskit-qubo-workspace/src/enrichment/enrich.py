"""Alert enrichment utilities (stubs).

Provides simple enrichment that adds DNS/WHOIS/Geo placeholders.
"""
def enrich_with_ip_reputation(ip: str):
    # Placeholder: in production call a threat intel API
    return {"ip": ip, "reputation_score": 0.1, "tags": ["unknown"]}


def enrich_alert(alert: dict):
    # Add basic enrichment fields
    enriched = dict(alert)
    if "src_ip" in alert:
        enriched["src_ip_enrich"] = enrich_with_ip_reputation(alert["src_ip"])
    return enriched
