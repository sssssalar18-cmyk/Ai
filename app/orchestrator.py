import os
from .providers import chat

ROLE_CONFIG = {
    "analyzer": ("ANALYZER_PROVIDER", "تحلیلگر"),
    "solver": ("SOLVER_PROVIDER", "حل‌کننده"),
    "critic": ("CRITIC_PROVIDER", "منتقد"),
    "refiner": ("REFINER_PROVIDER", "اصلاح‌کننده"),
    "judge": ("JUDGE_PROVIDER", "داور نهایی"),
}

async def run_council(question: str) -> dict:
    async def run(role: str, system: str, prompt: str):
        env_key, _ = ROLE_CONFIG[role]
        provider = os.getenv(env_key, "groq")
        result = await chat(provider, system, prompt)
        return {"role": ROLE_CONFIG[role][1], "provider": provider, "content": result}

    analyzer = await run(
        "analyzer",
        "تو تحلیلگر درخواست هستی. مسئله را دقیق و کوتاه بازنویسی کن، هدف کاربر، محدودیت‌ها و ابهام‌ها را مشخص کن. اگر داده‌ای کم است، صریح بگو. پاسخ نهایی به کاربر ننویس.",
        question,
    )
    solver = await run(
        "solver",
        "تو متخصص حل مسئله هستی. بر اساس تحلیل ارائه‌شده، پاسخ دقیق و کاربردی بساز. واقعیت نامطمئن را قطعی جلوه نده.",
        f"درخواست اصلی:\n{question}\n\nتحلیل:\n{analyzer['content']}",
    )
    critic = await run(
        "critic",
        "تو بازبین سخت‌گیر هستی. پاسخ را از نظر صحت، استدلال، تناقض، جاافتادگی و ادعاهای بی‌منبع بررسی کن. فقط ایرادهای مشخص و اصلاح پیشنهادی را بنویس. اگر ایراد مهمی نیست، صریح اعلام کن.",
        f"درخواست اصلی:\n{question}\n\nپاسخ اولیه:\n{solver['content']}",
    )
    refiner = await run(
        "refiner",
        "تو ویراستار و اصلاح‌کننده پاسخ هستی. فقط ایرادهای معتبر منتقد را اصلاح کن. پاسخ کامل، روشن و متناسب با درخواست تولید کن. اطلاعات تازه اختراع نکن.",
        f"درخواست:\n{question}\n\nپاسخ اولیه:\n{solver['content']}\n\nنقد:\n{critic['content']}",
    )
    judge = await run(
        "judge",
        "تو داور نهایی هستی. پاسخ اصلاح‌شده را با درخواست اصلی تطبیق بده. اگر اشکال جدی یا عدم قطعیت حل‌نشده وجود دارد، آن را شفاف بیان کن. خروجی فقط پاسخ نهایی برای کاربر باشد؛ درباره نقش‌های داخلی یا زنجیره صحبت نکن.",
        f"درخواست اصلی:\n{question}\n\nپاسخ اصلاح‌شده:\n{refiner['content']}\n\nنقد مستقل:\n{critic['content']}",
    )
    return {"answer": judge["content"], "stages": [analyzer, solver, critic, refiner, judge]}
