
import os
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI, APIError, AuthenticationError, RateLimitError

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="Shina AI", version="1.0")

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def health():
    return {
        "status": "ok",
        "service": "Shina AI",
        "mode": "openai"
    }

@app.post("/chat")
def chat(body: ChatRequest):
    message = body.message.strip()

    if not message:
        raise HTTPException(status_code=400, detail="پیام خالی است")

    api_key = os.getenv("key_2kZMC7FyLohExj8c")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="کلید OpenAI در سرور تنظیم نشده است"
        )

    try:
        client = OpenAI(api_key=api_key)

        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-6.2-astra"),
            instructions=(
                "تو شینا هستی؛ یک دستیار هوشمند شخصی، "
                "دقیق، مؤدب و صمیمی. همیشه به زبان فارسی "
                "پاسخ بده، مگر کاربر زبان دیگری بخواهد. "
                "پاسخ‌ها روشن و کاربردی باشند. "
                "خودت را شینا معرفی کن."
            ),
            input=message
        )

        return {"reply": response.output_text}

    except AuthenticationError:
        logging.exception("OpenAI authentication failed")
        raise HTTPException(
            status_code=502,
            detail="احراز هویت OpenAI ناموفق بود؛ کلید API را بررسی کن."
        )
    except RateLimitError:
        logging.exception("OpenAI rate limit")
        raise HTTPException(
            status_code=429,
            detail="محدودیت درخواست یا اعتبار API؛ حساب OpenAI را بررسی کن."
        )
    except APIError:
        logging.exception("OpenAI API error")
        raise HTTPException(
            status_code=502,
            detail="ارتباط با سرویس هوش مصنوعی با خطا مواجه شد."
        )
    except Exception:
        logging.exception("Unexpected server error")
        raise HTTPException(
            status_code=500,
            detail="خطای داخلی سرور شینا"
        )
