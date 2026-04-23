import os
import sys

from langchain_core.messages import HumanMessage

from agent_graph import agent
from state import AgentState


BANNER = """
  Type your message and press Enter.                      
  Type 'exit' or 'quit' to end the conversation.          
"""


def initialize_state() -> AgentState:
    return {
        "messages": [],
        "intent": None,
        "lead_info": {},
        "lead_captured": False,
        "awaiting_field": None,
    }


def run_agent_turn(state: AgentState, user_input: str) -> tuple[AgentState, str]:
    updated_state = {
        **state,
        "messages": state["messages"] + [HumanMessage(content=user_input)],
    }

    result_state = agent.invoke(updated_state)

    reply = ""
    for msg in reversed(result_state["messages"]):
        from langchain_core.messages import AIMessage
        if isinstance(msg, AIMessage):
            reply = msg.content
            break

    return result_state, reply


def main():
    if not os.environ.get("GROQ_API_KEY"):
        print(" GROQ_API_KEY environment variable not set.")
        print("    Run: export GROQ_API_KEY=sk-ant-...")
        sys.exit(1)

    print(BANNER)
    state = initialize_state()

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nGoodbye! ")
            break

        if not user_input:
            continue

        if user_input.lower() in {"exit", "quit", "bye", "goodbye"}:
            print("Alex: Thanks for chatting! Have a great day creating content! 🎬✨")
            break

        try:
            state, reply = run_agent_turn(state, user_input)
            print(f"\nAlex: {reply}\n")
        except Exception as e:
            print(f"\n  Error: {e}\n")
            continue


def run_agent(user_input: str, state: AgentState):
        state, reply = run_agent_turn(state, user_input)
        return state, reply


if __name__ == "__main__":
    main()
