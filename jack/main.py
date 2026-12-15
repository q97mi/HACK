from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .database import init_db, add_message, get_messages, clear_messages
from .assistant import make_reply

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "interface"

app = FastAPI(title="JACK", version="0.1.0", description="Arabic local assistant")
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def home():
    index = WEB_DIR / "index.html"
    if not index.exists():
        raise HTTPException(status_code=500, detail="واجهة JACK غير موجودة")
    return index.read_text(encoding="utf-8")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

@app.get("/api/health")
def health():
    return {"ok": True, "name": "JACK", "version": "0.1.0"}

@app.post("/api/chat")
def chat(payload: ChatRequest):
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="الرسالة فارغة")
    add_message("user", message)
    reply = make_reply(message)
    add_message("assistant", reply)
    return {"reply": reply}

@app.get("/api/history")
def history():
    return {"messages": get_messages()}

@app.post("/api/reset")
def reset():
    clear_messages()
    return {"ok": True, "message": "تم مسح سجل المحادثة"}
