import logging
import os

from fastapi import FastAPI, HTTPException
from openai import OpenAI, APIError, AuthenticationError, RateLimitError
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="Shina AI", version="1.1.0")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)


@app.get("/")
def health():
    return {
        "status": "ok",
        "service": "Shina AI",
        "ai_configured": bool(os.getenv("SHINA_API_KEY")),
        "model_configured": bool(os.getenv("SHINA_MODEL")),
        "base_url_configured": bool(os.getenv("SHINA_BASE_URL")),
    }


@app.post("/chat")
def chat(body: ChatRequest):
    message = body.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="پیام خالی است")

    api_key = os.getenv("SHINA_API_KEY")
    model = os.getenv("SHINA_MODEL", "openai/gpt-6-luna")
    base_url = os.getenv("SHINA_BASE_URL", "https://api-ai.hibanacloud.ir/v1")

    if not api_key or not model:
        raise HTTPException(
            status_code=503,
            detail="تنظیمات SHINA_API_KEY و SHINA_MODEL روی سرور کامل نیست."
        )

    try:
        options = {"api_key": api_key, "timeout": 60.0, "max_retries": 1}
        if base_url:
            options["base_url"] = base_url
        client = OpenAI(**options)

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "تو شینا هستی؛ یک دستیار هوشمند شخصی، دقیق و مؤدب. "
                        "به زبان فارسی پاسخ بده، مگر کاربر زبان دیگری بخواهد. "
                        "پاسخ‌ها روشن، کاربردی و متناسب با پرسش باشند."
                    ),
                },
                {"role": "user", "content": message},
            ],
        )
        answer = response.choices[0].message.content or ""
        return {"reply": answer.strip()}

    except AuthenticationError:
        logging.exception("AI provider authentication failed")
        raise HTTPException(status_code=502, detail="کلید API ارائه‌دهنده معتبر نیست.")
    except RateLimitError:
        logging.exception("AI provider rate limit")
        raise HTTPException(status_code=429, detail="محدودیت درخواست یا اعتبار API؛ حساب ارائه‌دهنده را بررسی کن.")
    except APIError:
        logging.exception("AI provider API error")
        raise HTTPException(status_code=502, detail="ارتباط با سرویس هوش مصنوعی ناموفق بود.")
    except Exception:
        logging.exception("Unexpected server error")
        raise HTTPException(status_code=500, detail="خطای داخلی سرور شینا")
