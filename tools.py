"""
tools.py
--------
Tool definitions for the AutoStream agent.
Contains the mock lead capture function and its LangChain tool wrapper.
"""

import re
from datetime import datetime
from langchain_core.tools import tool


def mock_lead_capture(name: str, email: str, platform: str) -> str:
    """
    Mock API function to capture a qualified lead.
    In production this would POST to a CRM like HubSpot / Salesforce.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("\n" + "=" * 60)
    print("🎯  LEAD CAPTURED SUCCESSFULLY")
    print("=" * 60)
    print(f"  Name     : {name}")
    print(f"  Email    : {email}")
    print(f"  Platform : {platform}")
    print(f"  Time     : {timestamp}")
    print("=" * 60 + "\n")

    return (
        f"Lead captured successfully: {name}, {email}, {platform}. "
        f"Our team will reach out within 24 hours!"
    )


def validate_email(email: str) -> bool:
    """Basic email format validation."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email))
