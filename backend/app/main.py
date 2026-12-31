import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="AIFlow Architect", version="0.1.0")
class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=12000)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/v1/chat")
async def chat(request: ChatRequest):
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                os.getenv("OLLAMA_URL", "http://ollama:11434") + "/api/chat",
                json={"model": os.getenv("OLLAMA_MODEL", "llama3.2"), "messages": [{"role": "user", "content": request.prompt}], "stream": False},
            )
            response.raise_for_status()
            return {"answer": response.json()["message"]["content"]}
    except (httpx.HTTPError, KeyError, ValueError):
        raise HTTPException(502, "Model provider unavailable")
