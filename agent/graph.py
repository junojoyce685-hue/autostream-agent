from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional

from agent.llm_intent_classifier import detect_intent
from agent.rag import retrieve_response
from agent.tools import mock_lead_capture
from agent.llm_response import generate_response_llm


class AgentState(TypedDict):
    query: str
    intent: Optional[str]
    category: Optional[str]
    rag_data: Optional[str]
    response: Optional[str]
    name: Optional[str]
    email: Optional[str]
    platform: Optional[str]
    lead_stage: Optional[str]


def detect_intent_node(state: AgentState):
    # Don't re-classify mid lead-flow
    if state.get("lead_stage") in ("ask_name", "ask_email", "ask_platform"):
        return {"intent": "high_intent", "category": None}

    result = detect_intent(state["query"])
    return {
        "intent": result["intent"],
        "category": result["category"]
    }


def rag_node(state: AgentState):
    if state.get("category"):
        rag_data = retrieve_response(state["category"])
    else:
        rag_data = "No info found for this query."
    return {"rag_data": rag_data}


def response_node(state: AgentState):
    if state["intent"] == "greeting":
        return {"response": "Hey! How can I help you today?"}

    elif state["intent"] == "product_query":
        response = generate_response_llm(state["query"], state.get("rag_data", ""))
        return {"response": response}


def route_intent(state: AgentState):
    return state["intent"]


def lead_node(state: AgentState):
    user_input = state["query"]
    stage = state.get("lead_stage")

    if stage is None:
        return {
            "lead_stage": "ask_name",
            "response": "Awesome! Let's get you started. What's your name?"
        }
    if stage == "ask_name":
        return {
            "name": user_input,
            "lead_stage": "ask_email",
            "response": "Nice to meet you! What's your email address?"
        }
    if stage == "ask_email":
        return {
            "email": user_input,
            "lead_stage": "ask_platform",
            "response": "Thanks! Which platform are you creating content for?"
        }
    if stage == "ask_platform":
        return {
            "platform": user_input,
            "lead_stage": "ready_to_capture",
            "response": None  # triggers capture
        }

    return {"response": "Something went wrong in the lead flow!"}


def should_capture_lead(state: AgentState):
    if state.get("lead_stage") == "ready_to_capture":
        return "lead_capture"
    return END


def lead_capture_node(state: AgentState):
    mock_lead_capture(
        state.get("name"),
        state.get("email"),
        state.get("platform")
    )
    return {
        "response": f"You're all set, {state.get('name')}! We'll be in touch at {state.get('email')} 🎉"
    }


def build_graph():
    builder = StateGraph(AgentState)
    builder.add_node("intent", detect_intent_node)
    builder.add_node("rag", rag_node)
    builder.add_node("response", response_node)
    builder.add_node("lead", lead_node)
    builder.add_node("lead_capture", lead_capture_node)

    builder.set_entry_point("intent")

    builder.add_conditional_edges(
        "intent",
        route_intent,
        {
            "greeting": "response",
            "product_query": "rag",
            "high_intent": "lead"
        }
    )

    builder.add_edge("rag", "response")
    builder.add_edge("response", END)

    # Only capture when all fields are collected
    builder.add_conditional_edges(
        "lead",
        should_capture_lead,
        {
            "lead_capture": "lead_capture",
            END: END
        }
    )
    builder.add_edge("lead_capture", END)

    return builder.compile()


graph = build_graph()


def run_graph(user_input: str, state: dict = None):
    if state is None:
        state = {}
    state["query"] = user_input
    result = graph.invoke(state)
    return result.get("response"), result