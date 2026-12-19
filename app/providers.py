import os
import httpx

class ProviderError(Exception):
    pass

async def chat(provider: str, system_prompt: str, user_prompt: str) -> str:
    provider = provider.lower().strip()
    if provider == "groq":
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        model = os.getenv("GROQ_MODEL", "").strip()
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}"}
    elif provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        model = os.getenv("GEMINI_MODEL", "").strip()
        url = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}"}
    else:
        raise ProviderError(f"Provider ناشناخته است: {provider}")

    if not api_key or not model:
        raise ProviderError(f"کلید یا نام مدل برای {provider} تنظیم نشده است. فایل .env را بررسی کن.")

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.25,
        "max_tokens": int(os.getenv("MAX_OUTPUT_TOKENS", "1200")),
    }
    try:
        async with httpx.AsyncClient(timeout=75) as client:
            response = await client.post(url, headers=headers, json=payload)
        if response.status_code >= 400:
            # Avoid returning secrets or full provider payloads to the browser.
            raise ProviderError(f"خطای سرویس {provider} (HTTP {response.status_code}). کلید، نام مدل و سهمیه را بررسی کن.")
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except httpx.TimeoutException as exc:
        raise ProviderError(f"زمان پاسخ‌گویی {provider} تمام شد.") from exc
    except (KeyError, IndexError, ValueError) as exc:
        raise ProviderError(f"پاسخ نامعتبر از سرویس {provider} دریافت شد.") from exc
