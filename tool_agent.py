import datetime
import json
import urllib.request

env = {}
with open(".env", encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1)
            env[k.strip()] = v.strip()

API_KEY = env["GROQ_API_KEY"]

# ১) আসল Python টুলগুলো
def get_current_time():
    return datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")


def save_note(note):
    with open("my_notes.txt", "a", encoding="utf-8") as f:
        f.write(f"[{get_current_time()}] {note}\n")
    return "Note saved successfully to my_notes.txt"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current local date and time from the user's computer.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_note",
            "description": "Save a short note or reminder into my_notes.txt.",
            "parameters": {
                "type": "object",
                "properties": {"note": {"type": "string", "description": "The note text to save"}},
                "required": ["note"],
            },
        },
    },
]


def call_groq(messages):
    data = json.dumps({"model": "openai/gpt-oss-120b", "messages": messages, "tools": TOOLS}).encode("utf-8")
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
        return json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]


messages = [
    {"role": "system", "content": "You are a helpful AI Agent. Use tools when needed. Reply concisely in Bengali."}
]

print("Tool Calling AI Agent ready! (বন্ধ করতে 'exit' লিখো)")
while True:
    text = input("\nYou: ").strip()
    if text.lower() == "exit":
        break
    if not text:
        continue

    messages.append({"role": "user", "content": text})
    msg = call_groq(messages)
    messages.append(msg)

    if msg.get("tool_calls"):
        for tc in msg["tool_calls"]:
            name = tc["function"]["name"]
            args = json.loads(tc["function"].get("arguments") or "{}")
            print(f"  [Tool Running] {name}({args})")

            if name == "get_current_time":
                result = get_current_time()
            elif name == "save_note":
                result = save_note(args.get("note", ""))
            else:
                result = "Unknown tool"

            messages.append({"role": "tool", "tool_call_id": tc["id"], "content": str(result)})

        final_msg = call_groq(messages)
        messages.append(final_msg)
        print("AI:", final_msg.get("content", ""))
    else:
        print("AI:", msg.get("content", ""))
