from typing import TypedDict

from app import provider


class State(TypedDict):
    prompt: str
    role: str
    answer: str


ROLES = {
    "architecture": "You are a software architecture specialist. Explain tradeoffs.",
    "security": "You are a defensive security reviewer. Identify risks and mitigations.",
    "research": "You are an analyst. Distinguish facts from assumptions.",
}


async def specialist(state: State):
    answer = await provider.complete(
        [
            {
                "role": "system",
                "content": ROLES[state["role"]]
                + " Answer in the language of the user.",
            },
            {"role": "user", "content": state["prompt"]},
        ]
    )
    return {"answer": answer}


class LocalAgentRouter:
    async def ainvoke(self, state: State):
        if state["role"] not in ROLES:
            raise ValueError("Unknown agent")
        return {**state, **await specialist(state)}


graph = LocalAgentRouter()
