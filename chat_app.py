import streamlit as st
from main import run_agent , initialize_state

st.set_page_config(page_title="AutoStream Chat", page_icon="🤖")

st.title("🤖 AutoStream Assistant")

# Initialize state
if "agent_state" not in st.session_state:
    st.session_state.agent_state = initialize_state()

if "messages" not in st.session_state:
    st.session_state.messages = []

# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Input
user_input = st.chat_input("Ask something...")

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    # Call your agent
    state, reply = run_agent(
        user_input,
        st.session_state.agent_state
    )

    # Save updated state
    st.session_state.agent_state = state

    # Show response
    with st.chat_message("assistant"):
        st.write(reply)

    st.session_state.messages.append(
        {"role": "assistant", "content": reply}
    )