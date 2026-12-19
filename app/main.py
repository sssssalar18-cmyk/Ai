import os
import time
from collections import defaultdict, deque
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .orchestrator import run_council
from .providers import ProviderError

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR.parent / ".env")
app = FastAPI(title="AI Council", version="0.1.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
_hits = defaultdict(deque)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=int(os.getenv("MAX_INPUT_CHARS", "12000")))

@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "static" / "index.html")

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "AI Council", "version": "0.1.0"}

@app.post("/api/chat")
async def chat_endpoint(payload: ChatRequest, request: Request):
    # Basic per-IP throttle for the personal MVP. Use a shared limiter for public deployment.
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    window = _hits[ip]
    while window and now - window[0] > 60:
        window.popleft()
    limit = int(os.getenv("MAX_REQUESTS_PER_MINUTE", "8"))
    if len(window) >= limit:
        raise HTTPException(status_code=429, detail="تعداد درخواست‌ها زیاد است؛ یک دقیقه دیگر دوباره تلاش کن.")
    window.append(now)
    try:
        result = await run_council(payload.message.strip())
        # The browser receives only the final answer. Internal stages remain server-side.
        return {"answer": result["answer"]}
    except ProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="خطای داخلی رخ داد. گزارش سرور را بررسی کن.") from exc
