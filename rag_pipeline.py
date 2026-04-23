import json
import os
from pathlib import Path


def load_knowledge_base() -> dict:
    """Load the knowledge base JSON file."""
    kb_path = "/Users/vishaldhariwal/Downloads/files/knowledge_base.json"
    with open(kb_path, "r") as f:
        return json.load(f)


def build_knowledge_context(kb: dict) -> str:
    """
    Convert the knowledge base dict into a structured text block
    that the LLM can easily reference when answering questions.
    """
    lines = []

    # Company info
    company = kb.get("company", {})
    lines.append(f"=== ABOUT AUTOSTREAM ===")
    lines.append(f"Company: {company.get('name', 'AutoStream')}")
    lines.append(f"Description: {company.get('tagline', '')}")
    lines.append("")

    # Pricing plans
    lines.append("=== PRICING PLANS ===")
    for plan in kb.get("pricing_plans", []):
        lines.append(f"\n{plan['name']} — ${plan['price_monthly']}/month")
        lines.append("Features:")
        for feat in plan.get("features", []):
            lines.append(f"  • {feat}")
        if plan.get("limitations"):
            lines.append("Limitations:")
            for lim in plan.get("limitations", []):
                lines.append(f"  ✗ {lim}")

    # Policies
    lines.append("\n=== COMPANY POLICIES ===")
    for policy in kb.get("policies", []):
        lines.append(f"\n{policy['topic']}:")
        lines.append(f"  {policy['details']}")

    # FAQ
    lines.append("\n=== FREQUENTLY ASKED QUESTIONS ===")
    for item in kb.get("faq", []):
        lines.append(f"\nQ: {item['question']}")
        lines.append(f"A: {item['answer']}")

    return "\n".join(lines)


def retrieve_context(query: str, kb: dict) -> str:
    """
    Simple keyword-based retrieval. Returns the full knowledge context
    (optionally could be filtered by relevance for larger KBs).
    For this assignment scope, we return the full structured context
    since the knowledge base is small and fits comfortably in one prompt.
    """
    return build_knowledge_context(kb)


# Singleton — loaded once at import time
_KB = load_knowledge_base()
KNOWLEDGE_CONTEXT = build_knowledge_context(_KB)


def get_relevant_context(user_message: str) -> str:
    """Public API: returns knowledge context relevant to the user message."""
    return retrieve_context(user_message, _KB)
