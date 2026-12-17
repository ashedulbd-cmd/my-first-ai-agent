import json
import urllib.request
import urllib.error

# 1. .env ফাইল থেকে নিরাপদভাবে API Key পড়া
api_key = None
with open(".env", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line.startswith("GROQ_API_KEY="):
            api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
            break

if not api_key:
    print("ERROR: .env ফাইলে GROQ_API_KEY পাওয়া যায়নি!")
    exit()

# 2. Groq AI-এর সাথে যোগাযোগের তথ্য তৈরি
url = "https://api.groq.com/openai/v1/chat/completions"
data = {
    "model": "openai/gpt-oss-20b",
    "messages": [
        {
            "role": "user",
            "content": "Say hello in simple Bengali and congratulate me on running my very first Python AI API program!"
        }
    ]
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

# 3. AI-এর উত্তর নিয়ে স্ক্রিনে দেখানো
try:
    with urllib.request.urlopen(req) as response:
        result = json.loads(response.read().decode("utf-8"))
        print("\n--- AI এর উত্তর ---")
        print(result["choices"][0]["message"]["content"])
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code, e.read().decode("utf-8"))
except Exception as e:
    print("Error:", e)
