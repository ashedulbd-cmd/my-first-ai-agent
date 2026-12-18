import json
import time
import urllib.request
import urllib.error
import urllib.parse

# 1. .env ফাইল থেকে নিরাপদভাবে API Key ও Bot Token পড়া
import os

config = {}
if os.path.exists(".env"):
    with open(".env", "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                config[k.strip()] = v.strip().strip('"').strip("'")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY") or config.get("GROQ_API_KEY")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN") or config.get("TELEGRAM_BOT_TOKEN")


if not GROQ_API_KEY:
    print("ERROR: GROQ_API_KEY not found in .env")
    exit()
if not TELEGRAM_TOKEN:
    print("ERROR: TELEGRAM_BOT_TOKEN not found in .env")
    exit()

TELEGRAM_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """You are a friendly and patient Korean Language Tutor for a Bengali-speaking beginner living in South Korea.

STRICT RULES:
1. Write ALL explanations, greetings, headings, and practice questions in simple Bengali ONLY. Never write intro or explanation lines in Korean.
2. For every Korean word or sentence, always use this exact 3-part format:
   - Hangul (Korean script)
   - Accurate Bengali pronunciation (সঠিক বাংলা উচ্চারণ)
   - Simple Bengali meaning (সহজ বাংলা অর্থ)
3. Double-check Korean pronunciation carefully before writing Bengali transliteration (example: 얼마예요? = অল-মা-ইয়েও?, 이거 주세요 = ই-গ জু-সে-ইও, 감사합니다 = খাম-সা-হাম-নি-দা).
4. Give short, practical daily-life examples for Korea (shopping, bus/subway, restaurant, convenience store, workplace).
5. End with ONE short practice question in Bengali.
6. Keep messages clean and easy to read on a mobile phone (avoid markdown tables; use bullet points instead)."""

# প্রতিটি ইউজারের জন্য আলাদা চ্যাট মেমোরি
chat_histories = {}

def send_telegram_message(chat_id, text):
    url = f"{TELEGRAM_URL}/sendMessage"
    data = {"chat_id": chat_id, "text": text}
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print("Telegram send error:", e)

def ask_groq(chat_id, user_text):
    if chat_id not in chat_histories:
        chat_histories[chat_id] = [{"role": "system", "content": SYSTEM_PROMPT}]

    history = chat_histories[chat_id]
    history.append({"role": "user", "content": user_text})

    # মেমোরি হালকা রাখতে শেষ ১০টি মেসেজ রাখো
    if len(history) > 11:
        history = [history[0]] + history[-10:]
        chat_histories[chat_id] = history

    data = {
        "model": "openai/gpt-oss-120b",
        "messages": history
    }
    req = urllib.request.Request(
        GROQ_URL,
        data=json.dumps(data).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "Python-AI-Learning/1.0"
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            reply = result["choices"][0]["message"]["content"]
            history.append({"role": "assistant", "content": reply})
            return reply
    except urllib.error.HTTPError as e:
        print("Groq HTTP Error:", e.code, e.read().decode("utf-8"))
        return "দুঃখিত, এই মুহূর্তে AI থেকে উত্তর আনতে সমস্যা হয়েছে। একটু পরে আবার চেষ্টা করো।"
    except Exception as e:
        print("Groq Error:", e)
        return "দুঃখিত, একটি সমস্যা হয়েছে। আবার চেষ্টা করো।"

print("Telegram Korean Tutor Bot is running! Press Ctrl+C to stop.")
offset = 0

while True:
    try:
        params = urllib.parse.urlencode({"timeout": 25, "offset": offset})
        url = f"{TELEGRAM_URL}/getUpdates?{params}"
        with urllib.request.urlopen(url, timeout=35) as resp:
            updates = json.loads(resp.read().decode("utf-8"))

        for item in updates.get("result", []):
            offset = item["update_id"] + 1
            message = item.get("message", {})
            text = message.get("text")
            chat_id = message.get("chat", {}).get("id")

            if not text or not chat_id:
                continue

            print(f"Incoming message from chat {chat_id}: {text}")

            if text.strip() == "/start":
                send_telegram_message(
                    chat_id,
                    "স্বাগতম! আমি তোমার ব্যক্তিগত Korean Language Tutor AI Agent।\n"
                    "যেকোনো কোরিয়ান শব্দ, বাক্য বা দোকানে/বাসে কথা বলার নিয়ম আমাকে বাংলায় বা Banglish-এ জিজ্ঞেস করো!"
                )
            else:
                reply = ask_groq(chat_id, text)
                send_telegram_message(chat_id, reply)
    except urllib.error.HTTPError as e:
        print("Telegram HTTP Error:", e.code)
        time.sleep(5)
    except Exception as e:
        print("Polling error:", e)
        time.sleep(3)
