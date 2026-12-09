from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Shina AI Server", version="0.1.0")

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def health():
    return {"status": "ok", "service": "Shina AI", "mode": "demo"}

@app.post("/chat")
def chat(body: ChatRequest):
    # Demo response only. Connect a real AI provider here before production.
    return {
        "reply": "پیامت را دریافت کردم: «" + body.message +
                 "»\nسرور نمونه شینا فعال است، اما هنوز به مدل هوش مصنوعی واقعی متصل نشده."
    }
