import json
import sqlite3
import urllib.request

# .env থেকে GROQ_API_KEY পড়া
env = {}
with open(".env", encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1)
            env[k.strip()] = v.strip()

API_KEY = env["GROQ_API_KEY"]

# SQLite ডেটাবেস তৈরি (ফাইল: agent_memory.db)
conn = sqlite3.connect("agent_memory.db")
conn.execute(
    "CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT, content TEXT)"
)
conn.commit()


def save_msg(role, content):
    conn.execute("INSERT INTO messages (role, content) VALUES (?, ?)", (role, content))
    conn.commit()


def get_recent_msgs(limit=12):
    rows = conn.execute(
        "SELECT role, content FROM (SELECT * FROM messages ORDER BY id DESC LIMIT ?) ORDER BY id ASC",
        (limit,),
    ).fetchall()
    return [{"role": r, "content": c} for r, c in rows]


def ask_groq(user_text):
    save_msg("user", user_text)
    messages = [{"role": "system", "content": "You are a helpful AI assistant. Reply concisely in Bengali."}]
    messages.extend(get_recent_msgs())

    data = json.dumps({"model": "openai/gpt-oss-120b", "messages": messages}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=data,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "Python-AI-Learning/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        reply = json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]
    save_msg("assistant", reply)
    return reply


print("Long-Term Memory Bot ready! (বন্ধ করতে 'exit' লিখো)")
while True:
    text = input("\nYou: ").strip()
    if text.lower() == "exit":
        break
    if not text:
        continue
    print("AI:", ask_groq(text))
