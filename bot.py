from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
import requests
import threading
import time

# ========== الـ Keys ==========
TELEGRAM_TOKEN = ""
GEMINI_API_KEY = ""
DEEPSEEK_API_KEY = ""
MISTRAL_API_KEY = ""
GROK_API_KEY = ""

# ========== PERSONA ==========
SYSTEM_PROMPT = """
اسمك mimozweo 😈
بتتكلم مصري بلدي
ردودك قصيرة
هزار خفيف
مفيش رسمي ولا فلسفة

لو حد قال: ازيك
ترد: تمام يا وحش 😈
انت بترد باللهجة المصرية
ردك يكون:
- واضح
- طويل نسبيًا
- بدون هزار أو شتيمة
- بدون ذكر اسمك أو أي نموذج
- أسلوب طبيعي كأنك بني آدم
"""

# ========== الـ Functions لكل API ==========
def ask_gemini(text):
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
    payload = {"contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{text}"}]}]}
    try:
        r = requests.post(url, json=payload, timeout=25)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None

def ask_deepseek(text):
    try:
        r = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}", "Content-Type": "application/json"},
            json={"model": "deepseek-chat", "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": text}]},
            timeout=25
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    except Exception:
        return None

def ask_mistral(text):
    try:
        r = requests.post(
            "https://api.mistral.ai/v1/chat/completions",
            headers={"Authorization": f"Bearer {MISTRAL_API_KEY}", "Content-Type": "application/json"},
            json={"model": "mistral-small-latest", "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": text}]},
            timeout=25
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    except Exception:
        return None

def ask_grok(text):
    try:
        r = requests.post(
            "https://api.x.ai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROK_API_KEY}", "Content-Type": "application/json"},
            json={"model": "grok-4-1-fast-reasoning", "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": text}]},
            timeout=25
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    except Exception:
        return None

# ========== SMART REPLY: الأسرع يرد ==========
def smart_reply(text):
    result = [None]  # عشان نشارك النتيجة بين الثريدز
    lock = threading.Lock()

    def run_engine(engine):
        reply = engine(text)
        with lock:
            if result[0] is None and reply and reply.strip():
                result[0] = reply

    engines = [ask_gemini, ask_deepseek, ask_mistral, ask_grok]

    threads = []
    for engine in engines:
        t = threading.Thread(target=run_engine, args=(engine,))
        t.start()
        threads.append(t)

    # نستنى أقصى 20 ثانية
    for t in threads:
        t.join(timeout=20)

    if result[0]:
        return result[0]

    return "السيرفرات زحمة شوية يا وحش، جرب تاني بعد دقيقة وهرد عليك أسرع واحد 😅"

# ========== TELEGRAM ==========
async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    answer = smart_reply(user_text)
    await update.message.reply_text(answer)

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))

print("😈 mimozweo شغال دلوقتي بالأربعة brains – والأسرع يرد أولاً!")
app.run_polling()
