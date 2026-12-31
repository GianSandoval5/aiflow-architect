from typing import TypedDict
from langgraph.graph import StateGraph, START, END
import os
import httpx

class State(TypedDict):
    prompt: str
    role: str
    answer: str

ROLES = {
    "architecture": "You are a software architecture specialist. Explain tradeoffs.",
    "security": "You are a defensive security reviewer. Identify risks and mitigations.",
    "research": "You are an analyst. Distinguish facts from assumptions."
}

async def specialist(state: State):
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(os.getenv("OLLAMA_URL", "http://ollama:11434") + "/api/chat", json={
            "model": os.getenv("OLLAMA_MODEL", "llama3.2"),
            "messages": [{"role": "system", "content": ROLES[state["role"]]}, {"role": "user", "content": state["prompt"]}],
            "stream": False
        })
        response.raise_for_status()
        return {"answer": response.json()["message"]["content"]}

builder = StateGraph(State)
for role in ROLES:
    builder.add_node(role, specialist)
    builder.add_edge(role, END)
builder.add_conditional_edges(START, lambda state: state["role"], {role: role for role in ROLES})
graph = builder.compile()
