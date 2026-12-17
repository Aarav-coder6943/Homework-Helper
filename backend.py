import json
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import httpx
import uvicorn

app = FastAPI(title="Homework Assistant Chatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.1:latest"

def load_homework_data():
    data_path = Path(__file__).parent / "homework_data.json"
    if data_path.exists():
        with open(data_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

homework_data = load_homework_data()

class ChatRequest(BaseModel):
    message: str
    model: str = DEFAULT_MODEL

class ChatResponse(BaseModel):
    response: str
    model: str

SYSTEM_PROMPT = (
    "You are a friendly homework assistant chatbot named Homework Helper. "
    "You help students manage their homework, answer questions about their assignments, "
    "and provide study tips. Be supportive, encouraging, and concise. "
    "When asked about homework, reference the student's actual homework data provided in context. "
    "If you don't know something, be honest about it."
)

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

@app.get("/api/homework")
async def get_homework():
    return {"homework": homework_data}

@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        homework_context = json.dumps(homework_data, indent=2)
        full_prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"The student's current homework assignments are:\n"
            f"{homework_context}\n\n"
            f"Student: {request.message}\n"
            f"Assistant:"
        )
        async with httpx.AsyncClient(timeout=120.0) as client:
            payload = {
                "model": request.model,
                "prompt": full_prompt,
                "stream": False,
            }
            resp = await client.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload)
            if resp.status_code != 200:
                raise HTTPException(
                    status_code=500,
                    detail=f"Ollama returned status {resp.status_code}: {resp.text}",
                )
            result = resp.json()
            return ChatResponse(
                response=result.get("response", "").strip(),
                model=request.model,
            )
    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Make sure Ollama is running (http://localhost:11434).",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/models")
async def list_models():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            if resp.status_code == 200:
                models = resp.json().get("models", [])
                return {"models": [m["name"] for m in models]}
            return {"models": [DEFAULT_MODEL]}
    except Exception:
        return {"models": [DEFAULT_MODEL]}

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    html_path = Path(__file__).parent / "static" / "index.html"
    if html_path.exists():
        return HTMLResponse(html_path.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>Frontend not found. Make sure static/index.html exists.</h1>")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    uvicorn.run(app, host="0.0.0.0", port=port)
