# AutoStream AI Sales Agent 🎬

A **LangGraph-powered** Conversational AI Agent for AutoStream — a fictional SaaS company offering automated video editing tools for content creators.

---

## Features

- 🧠 **Intent Detection** — Classifies every message as Greeting, Product Inquiry, or High-Intent using both llm and heuristic approach
- 📚 **RAG Pipeline** — Answers questions from a local JSON knowledge base (pricing, features, policies)
- 🎯 **Lead Capture** — Detects purchase intent and collects Name, Email & Platform one at a time
- 💾 **State Management** — Full conversation memory persisted in LangGraph state across all turns
- ⚡ **LLM Backend — Groq (LLaMA 3.1 8B Instant, fast & low-latency inference)

---

## Project Structure

```
AutoStream-Ai-Agent/
├── main.py                    # CLI entry point
├── requirements.txt
├── README.md
├── data/
│   └── knowledge_base.json    # RAG knowledge base (pricing, policies, FAQ)
├── agent/
│   ├── agent_graph.py         # LangGraph graph definition (nodes + edges)
│   ├── intent_detector.py     # Heuristic + LLM intent classification
│   ├── rag_pipeline.py        # Knowledge base loader & context builder
│   └── state.py               # AgentState TypedDict definition
└── tools/
    └── tools.py               # mock_lead_capture() and validation utilities
```

---

## How to Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/VishalDhariwal/AutoStream-Ai-Agent.git
cd AutoStream-Ai-Agent
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your GROQ_API_KEY 

```bash
export GROQ_API_KEY= your-key-here
```

> **Tip:** Create a `.env` file and load it with `python-dotenv` for convenience.

### 5. Run the agent
#This project includes a Streamlit-based chat UI for easy interaction.
```bash
streamlit run chat_app.py
```

### Example conversation

```
You: Hi there!
Alex: Hey! Welcome to AutoStream 🎬 I'm Alex, your AI assistant...

You: What are your pricing plans?
Alex: Great question! We offer two plans:
  • Basic Plan — $29/month: 10 videos, 720p resolution...
  • Pro Plan  — $79/month: Unlimited videos, 4K, AI captions...

You: That sounds great, I want to try the Pro plan for my YouTube channel!
Alex: Fantastic! Could I start with your full name?

You: Jane Smith
Alex: Great to meet you, Jane! Could I get your email address?

You: jane@example.com
Alex: Perfect! Which platform do you primarily create for?

You: YouTube
Alex: ✅ You're all set, Jane! We've captured your details...
```

---

## Architecture Explanation (~200 words)

### Why LangGraph?

LangGraph was chosen over a simple chain or AutoGen because it provides **explicit, inspectable state management** via a typed state graph. Each conversation turn flows through a directed graph of nodes — `classify_intent → chat_node | lead_node → capture_node` — making the agent's decision logic transparent and easy to extend.

### How State is Managed

State is defined as `AgentState`, a `TypedDict` containing:
- **`messages`** — Full chat history accumulated with LangGraph's `add_messages` reducer, giving the LLM memory across all turns.
- **`intent`** — The classified intent of the latest user turn.
- **`lead_info`** — A dict that fills incrementally: `{name, email, platform}`.
- **`awaiting_field`** — Tracks which lead field the agent is currently collecting, implementing a simple state machine within the `lead_node`.
- **`lead_captured`** — Boolean flag that prevents duplicate tool invocations.

The RAG pipeline injects the full knowledge base as a system-prompt prefix on every LLM call, ensuring answers are always grounded in the knowledge base without needing a vector database for this scale.

---

## WhatsApp Deployment via Webhooks

To deploy this agent on WhatsApp, use the **WhatsApp Business Cloud API** (Meta):

### Architecture

```
WhatsApp User
     │
     ▼ (HTTP POST)
Meta Webhook Endpoint
     │
     ▼
FastAPI / Flask Server  ←──── your cloud server (AWS / GCP / Railway)
     │
     ├── Verify webhook signature (X-Hub-Signature-256)
     ├── Parse incoming message (phone number + text)
     ├── Load conversation state from Redis / DynamoDB (keyed by phone number)
     ├── Run agent.invoke(state)
     ├── Save updated state back to Redis
     └── POST reply to https://graph.facebook.com/v18.0/{phone_id}/messages
```

### Key Steps

1. **Register a webhook** in Meta Developer Console pointing to your `/webhook` endpoint.
2. **Verify the webhook** by responding to Meta's `GET` challenge with your verify token.
3. **Parse `POST` payloads** — extract `from` (phone number) and `text.body`.
4. **Session state** — Store `AgentState` in Redis keyed by phone number so each user has an independent conversation.
5. **Reply** — POST back using the WhatsApp Send Message API with your access token.

This approach is stateless on the server side (Redis handles persistence) and horizontally scalable.

---

## Evaluation Checklist

| Criteria | Implementation |
|---|---|
| Intent Detection | Heuristic keywords + LLM classification |
| RAG | Local JSON KB injected into every system prompt |
| State Management | LangGraph `AgentState` TypedDict with `add_messages` |
| Tool Calling | `mock_lead_capture()` called only after all 3 fields collected |
| Code Clarity | Modular: state / rag / intent / tools / graph all separated |
| Deployability | WhatsApp webhook architecture described above |

---
## Improvements
- Currently we are passing whole documents of data to the llm because it is small in size but as the size increases it will become time consuming and costly. So we can use vector stores for chunking and also tree indexing for accurate response.
