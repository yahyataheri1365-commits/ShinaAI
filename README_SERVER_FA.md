# راهنمای سرور ShinaAI

این API با FastAPI و رابط سازگار با OpenAI Chat Completions کار می‌کند.

## متغیرهای لازم
- `SHINA_API_KEY`: کلید API ارائه‌دهنده
- `SHINA_MODEL`: شناسهٔ مدل (پیش‌فرض: `openai/gpt-6-luna`)
- `SHINA_BASE_URL`: آدرس پایهٔ API (پیش‌فرض HibanaCloud: `https://api-ai.hibanacloud.ir/v1`)

هیچ‌کدام از کلیدها را در GitHub یا کد دسکتاپ قرار ندهید. این پروژه خودش حساب میزبانی یا اعتبار API ایجاد نمی‌کند.

## نصب و اجرا
```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

بررسی سلامت: `GET /`
گفت‌وگو: `POST /chat` با بدنهٔ JSON شامل `message`.

## قبل از انتشار عمومی
این نمونه هنوز احراز هویت کاربر و محدودیت نرخ ندارد. آن را بدون افزودن کنترل دسترسی، محدودیت درخواست و HTTPS روی اینترنت عمومی قرار ندهید.
