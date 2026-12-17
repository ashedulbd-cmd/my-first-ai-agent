import json
import urllib.request
import urllib.error

# .env থেকে API Key পড়া
api_key = None
with open(".env", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line.startswith("GROQ_API_KEY="):
            api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
            break

if not api_key:
    print("ERROR: GROQ_API_KEY not found in .env")
    exit()

url = "https://api.groq.com/openai/v1/chat/completions"

# AI-এর মেমোরি (এখানে সব কথা জমা থাকবে)
messages = [
    {"role": "system", "content": "You are a helpful, friendly AI mentor. Keep answers short and clear."}
]

print("AI Chatbot ready! Type 'exit' to quit.\n")

while True:
    user_text = input("You: ")
    if user_text.strip().lower() == "exit":
        print("Goodbye!")
        break

    messages.append({"role": "user", "content": user_text})

    data = {
        "model": "openai/gpt-oss-20b",
        "messages": messages
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Python-AI-Learning/1.0"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode("utf-8"))
            reply = result["choices"][0]["message"]["content"]
            print(f"\nAI: {reply}\n")
            messages.append({"role": "assistant", "content": reply})
    except urllib.error.HTTPError as e:
        print("HTTP Error:", e.code, e.read().decode("utf-8"))
    except Exception as e:
        print("Error:", e)
