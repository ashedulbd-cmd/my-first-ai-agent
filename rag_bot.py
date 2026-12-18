import json
import re
import urllib.request

env = {}
with open(".env", encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1)
            env[k.strip()] = v.strip()

API_KEY = env["GROQ_API_KEY"]

with open("knowledge.txt", encoding="utf-8") as f:
    DOCS = [p.strip() for p in f.read().split("\n\n") if p.strip()]


def tokenize(text):
    return set(re.findall(r"[a-zA-Z0-9\u0980-\u09FF\uAC00-\uD7A3]+", text.lower()))


def retrieve(question, top_k=2):
    q_words = tokenize(question)
    scored = []
    for doc in DOCS:
        score = len(q_words & tokenize(doc))
        if score > 0:
            scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


def ask_rag(question):
    found = retrieve(question)
    context = "\n\n".join(found) if found else "NO RELEVANT INFORMATION FOUND."
    print(f"  [RAG Found {len(found)} matching section(s)]")

    system_prompt = (
        "You are a strict RAG assistant. Answer ONLY using the Context below. "
        "If the answer is not in the Context, reply exactly: 'এই তথ্য আমার ডকুমেন্টে নেই।' "
        "Reply concisely in Bengali.\n\nContext:\n" + context
    )
    data = json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
        ],
    }).encode("utf-8")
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
        return json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]


print("RAG Bot ready! (বন্ধ করতে 'exit' লিখো)")
while True:
    q = input("\nYou: ").strip()
    if q.lower() == "exit":
        break
    if not q:
        continue
    print("AI:", ask_rag(q))
