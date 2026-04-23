import os
from typing import Literal

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from intent_detector import Intent, classify_intent_heuristic, get_intent_instruction
from rag_pipeline import get_relevant_context
from state import AgentState
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from tools import mock_lead_capture, validate_email

from langchain_groq import ChatGroq
from dotenv import load_dotenv

from prompt import SYSTEM_TEMPLATE

load_dotenv()


def _build_llm():
    return ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.5,
    )


LLM = _build_llm()





def build_system_prompt(user_message: str) -> str:
    context = get_relevant_context(user_message)
    intent_instruction = get_intent_instruction()
    return SYSTEM_TEMPLATE.format(
        knowledge_context=context,
        intent_instruction=intent_instruction,
    )


# ---------------------------------------------------------------------------
# Helper: extract the last user message text
# ---------------------------------------------------------------------------

def _last_human_text(state: AgentState) -> str:
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            return msg.content
    return ""


# ---------------------------------------------------------------------------
# Node: classify_intent
# ---------------------------------------------------------------------------

def classify_intent(state: AgentState) -> AgentState:
    """Fast heuristic intent classification. LLM is fallback (via chat_node)."""
    user_text = _last_human_text(state)
    intent = classify_intent_heuristic(user_text)

    # If lead collection is already in progress, keep HIGH_INTENT regardless
    if state.get("awaiting_field") and not state.get("lead_captured"):
        intent = Intent.HIGH_INTENT

    return {**state, "intent": intent.value if intent else Intent.PRODUCT_INQUIRY.value}


# ---------------------------------------------------------------------------
# Node: chat_node  (general LLM response)
# ---------------------------------------------------------------------------

def chat_node(state: AgentState) -> AgentState:
    """Handles GREETING and PRODUCT_INQUIRY intents via LLM + RAG."""
    user_text = _last_human_text(state)
    system_prompt = build_system_prompt(user_text)

    # Build message list: system + full history
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = LLM.invoke(messages)

    return {**state, "messages": [AIMessage(content=response.content)]}


# ---------------------------------------------------------------------------
# Node: lead_node  (state machine for collecting lead info)
# ---------------------------------------------------------------------------

def lead_node(state: AgentState) -> AgentState:
    """
    Collects Name, Email, Platform one at a time.
    Stores values in state["lead_info"] and tracks which field we're waiting for.
    """
    user_text = _last_human_text(state).strip()
    lead_info: dict = dict(state.get("lead_info") or {})
    awaiting = state.get("awaiting_field")

    # ---------- Store the answer to the field we were waiting for ----------
    if awaiting == "name" and user_text:
        lead_info["name"] = user_text
        awaiting = "email"
        reply = (
            f"Great to meet you, {user_text}! 🎉 "
            "Could I get your email address so we can set up your account?"
        )

    elif awaiting == "email":
        if validate_email(user_text):
            lead_info["email"] = user_text
            awaiting = "platform"
            reply = (
                "Perfect! And lastly, which platform do you primarily create for? "
                "(e.g. YouTube, Instagram, TikTok, LinkedIn…)"
            )
        else:
            reply = (
                "Hmm, that doesn't look like a valid email address. "
                "Could you double-check and try again? 😊"
            )

    elif awaiting == "platform" and user_text:
        lead_info["platform"] = user_text
        awaiting = None  # All fields collected — capture_node will fire
        reply = f"Awesome, {lead_info.get('name', 'there')}! Let me get everything set up for you..."

    else:
        # First time entering lead flow — ask for name
        awaiting = "name"
        reply = (
            "Fantastic! I'd love to get you started on the Pro plan. 🚀 "
            "Could I start with your full name?"
        )

    return {
        **state,
        "messages": [AIMessage(content=reply)],
        "lead_info": lead_info,
        "awaiting_field": awaiting,
    }


# ---------------------------------------------------------------------------
# Node: capture_node  (calls mock_lead_capture when all info is collected)
# ---------------------------------------------------------------------------

def capture_node(state: AgentState) -> AgentState:
    """Executes the lead capture tool and sends a confirmation message."""
    lead = state.get("lead_info", {})
    name = lead.get("name", "Unknown")
    email = lead.get("email", "unknown@example.com")
    platform = lead.get("platform", "Unknown")

    # Call the mock API function (prints to console)
    result = mock_lead_capture(name, email, platform)

    confirmation = (
        f"✅ You're all set, {name}! We've captured your details and our team "
        f"will reach out to {email} within 24 hours with your Pro plan access. "
        f"Can't wait to help supercharge your {platform} content! 🎬"
    )

    return {
        **state,
        "messages": [AIMessage(content=confirmation)],
        "lead_captured": True,
        "awaiting_field": None,
    }


# ---------------------------------------------------------------------------
# Conditional routing functions
# ---------------------------------------------------------------------------

def route_after_classify(state: AgentState) -> Literal["lead_node", "chat_node"]:
    intent = state.get("intent", "")
    awaiting = state.get("awaiting_field")
    lead_captured = state.get("lead_captured", False)

    if (intent == Intent.HIGH_INTENT.value or awaiting) and not lead_captured:
        return "lead_node"
    return "chat_node"


def route_after_lead(state: AgentState) -> Literal["capture_node", "__end__"]:
    lead = state.get("lead_info", {})
    all_collected = (
        lead.get("name")
        and lead.get("email")
        and lead.get("platform")
        and not state.get("awaiting_field")  # awaiting_field cleared = all done
    )
    if all_collected and not state.get("lead_captured"):
        return "capture_node"
    return "__end__"


# ---------------------------------------------------------------------------
# Build the LangGraph
# ---------------------------------------------------------------------------

def build_graph():
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("chat_node", chat_node)
    graph.add_node("lead_node", lead_node)
    graph.add_node("capture_node", capture_node)

    # Entry point
    graph.add_edge(START, "classify_intent")

    # Routing from classify
    graph.add_conditional_edges(
        "classify_intent",
        route_after_classify,
        {"lead_node": "lead_node", "chat_node": "chat_node"},
    )

    # chat_node → END
    graph.add_edge("chat_node", END)

    # lead_node → conditional
    graph.add_conditional_edges(
        "lead_node",
        route_after_lead,
        {"capture_node": "capture_node", "__end__": END},
    )

    # capture_node → END
    graph.add_edge("capture_node", END)

    return graph.compile()


# Compiled graph — imported by main.py
agent = build_graph()
