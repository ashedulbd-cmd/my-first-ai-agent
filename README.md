# My First AI Agent — Korean Language Tutor Bot

A beginner-friendly AI Agent project built with **Python**, **Groq Cloud Free API**, and **Telegram Bot API** to help Bengali speakers learn practical Korean for daily life in South Korea.

## Features
- **Live Telegram Bot (`telegram_korean_bot.py`)**: Long-polling chatbot powered by Groq (`openai/gpt-oss-120b`) that explains Korean words and sentences in Bengali/Banglish.
- **Interactive Terminal Chatbot (`chatbot.py`)**: CLI chatbot demonstrating short-term conversation memory.
- **First AI API Script (`first_ai.py`)**: Zero-dependency Python script calling Groq's OpenAI-compatible chat completions endpoint.
- **Security Best Practices**: Keeps API keys and bot tokens out of source code using `.env` and `.gitignore`.

## Tech Stack
- Python 3
- Groq Cloud Free API
- Telegram Bot API
- Docker & self-hosted n8n (Community Edition)

## How to Run Locally
1. Create a `.env` file in the project root:
