# AutoStream AI Agent

A rule-based conversational agent for AutoStream, a video streaming SaaS product. Built with LangGraph for stateful multi-turn conversations, it handles product queries, intent classification, and lead capture — with a single LLM call only where it matters.

---

## How to Run Locally

### 1. Clone the repo

```bash
git clone https://github.com/junojoyce685-hue/autostream-agent
cd autostream-agent
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment variables

Create a `.env` file in the root directory:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

### 4. Run the agent

```bash
python main.py
```

Type your message at the `You:` prompt. Type `exit` to quit.

---

## Project Structure

```
autostream-agent/
├── agent/
│   ├── graph.py                  # LangGraph pipeline
│   ├── llm_intent_classifier.py  # Rule-based intent + category classifier
│   ├── llm_response.py           # LLM response generation (single call)
│   ├── rag.py                    # Knowledge base retrieval
│   └── tools.py                  # Lead capture mock
├── data/
│   └── knowledge.json            # Plans, pricing, policies
├── main.py                       # CLI entry point
├── .env                          # API keys (not committed)
└── requirements.txt
```

---

## Architecture Explanation

### Why LangGraph?

LangGraph was chosen over alternatives like AutoGen because this agent requires **explicit, deterministic state transitions** — not open-ended agent collaboration. The conversation flow is a directed graph: classify intent → retrieve knowledge → generate response, with a separate multi-turn lead capture branch. LangGraph makes these transitions transparent, debuggable, and easy to extend. Each node is a pure function that reads and writes to a shared `AgentState` TypedDict, which keeps side effects isolated and the flow predictable.

### State Management

State is a single `AgentState` TypedDict passed through every node. Fields like `intent`, `category`, `rag_data`, `lead_stage`, `name`, `email`, and `platform` accumulate across turns. This is critical for the lead capture flow — when a user is mid-conversation (e.g. at `ask_email` stage), the `detect_intent_node` checks `lead_stage` first and skips re-classification, preserving context across multiple user turns. The state dict is maintained externally in `main.py` and passed into `graph.invoke()` on every message, making the graph itself stateless while the caller owns persistence.

### LLM Usage

Intentionally minimal. Intent and category classification are fully rule-based (keyword matching). The only LLM call is in `response_node` for `product_query`, where Gemini formats the retrieved knowledge base data into a natural language response.

---

## WhatsApp Deployment via Webhooks

To deploy this agent on WhatsApp, you would use the **WhatsApp Business Cloud API** (via Meta) with a webhook-based architecture:

### How it works

```
User (WhatsApp) → Meta Servers → Webhook (your server) → Agent → Response → Meta API → User
```

### Step-by-step

**1. Set up a webhook endpoint**

Expose a POST endpoint (e.g. with FastAPI) that Meta will call on every incoming message:

```python
from fastapi import FastAPI, Request
from agent.graph import run_graph

app = FastAPI()
sessions = {}  # in-memory session store, keyed by phone number

@app.post("/webhook")
async def webhook(request: Request):
    data = await request.json()
    message = data["entry"][0]["changes"][0]["value"]["messages"][0]
    phone = message["from"]
    text = message["text"]["body"]

    # Retrieve or create session state per user
    state = sessions.get(phone, {})
    response, state = run_graph(text, state)
    sessions[phone] = state  # persist state across turns

    send_whatsapp_message(phone, response)
    return {"status": "ok"}
```

**2. Register webhook with Meta**

In the Meta Developer Portal, set your webhook URL and verify token. Meta will send a `GET` request to verify ownership — handle it:

```python
@app.get("/webhook")
def verify(hub_mode: str, hub_challenge: str, hub_verify_token: str):
    if hub_verify_token == os.getenv("VERIFY_TOKEN"):
        return int(hub_challenge)
    return {"error": "Invalid token"}
```

**3. Send replies via Meta API**

```python
import httpx

def send_whatsapp_message(phone: str, message: str):
    httpx.post(
        f"https://graph.facebook.com/v18.0/{os.getenv('PHONE_NUMBER_ID')}/messages",
        headers={"Authorization": f"Bearer {os.getenv('WHATSAPP_TOKEN')}"},
        json={
            "messaging_product": "whatsapp",
            "to": phone,
            "text": {"body": message}
        }
    )
```

### Session persistence at scale

The `sessions` dict above works for local testing. In production, replace it with **Redis** keyed by phone number so sessions survive restarts and scale across multiple instances.

### Deployment

Host the FastAPI app on any public server (Railway, Render, EC2). Must be HTTPS — Meta requires a valid SSL certificate on your webhook URL.