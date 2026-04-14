import os
import asyncio
import requests
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_cohere import ChatCohere

from tools import fetch_latest_news

# ================== LOAD ENV ==================
load_dotenv()

# Cohere setup
cohere_api_key = os.getenv("COHERE_API_KEY")
if cohere_api_key:
    os.environ["COHERE_API_KEY"] = cohere_api_key
else:
    print("Warning: COHERE_API_KEY not found.")

# Telegram setup
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# ================== LLM ==================
llm = ChatCohere(
    model="command-xlarge-nightly",
    temperature=0,
)

# ================== SYSTEM PROMPT ==================
system_prompt = """You are an assistant that fetches top AI news headlines using the news tool.
Use the tool to extract the latest AI news from NewsData.io and return them clearly with title and URL."""


# ================== FORMAT HEADLINES ==================
def format_headlines(response):
    messages = response.get("messages", [])

    tool_content = None
    for msg in messages:
        if hasattr(msg, "content") and isinstance(msg.content, str) and "http" in msg.content:
            if msg.__class__.__name__ == "ToolMessage":
                tool_content = msg.content
                break

    if not tool_content:
        print("No headlines found.")
        return []

    lines = tool_content.strip().split("\n")
    headlines = []
    current_headline = {}

    for line in lines:
        if line.startswith("- "):
            if current_headline:
                headlines.append(current_headline)

            parts = line[2:].split(" (")
            title = parts[0]
            source_date = parts[1].rstrip(")") if len(parts) > 1 else ""
            source_parts = source_date.split(", ")

            current_headline = {
                "title": title,
                "source": source_parts[0] if source_parts else "",
                "date": source_parts[1] if len(source_parts) > 1 else "",
                "url": ""
            }

        elif line.strip().startswith("http"):
            if current_headline:
                current_headline["url"] = line.strip()

    if current_headline:
        headlines.append(current_headline)

    # Print (for debugging)
    print("\n===== HEADLINES =====\n")
    for i, h in enumerate(headlines, 1):
        print(f"{i}. {h['title']} -> {h['url']}")

    return headlines


# ================== CONVERT TO TELEGRAM TEXT ==================
def headlines_to_text(headlines):
    text = "📰 *Top AI News Headlines*\n\n"

    for i, h in enumerate(headlines, 1):
        text += f"{i}. {h['title']}\n"
        text += f"{h['url']}\n\n"

    return text


# ================== SEND TO TELEGRAM ==================
def send_telegram_message(message):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram credentials missing.")
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }

    response = requests.post(url, data=payload)

    if response.status_code == 200:
        print("✅ Message sent to Telegram")
    else:
        print("❌ Failed:", response.text)


# ================== MAIN ==================
async def main():
    agent = create_agent(
        model=llm,
        system_prompt=system_prompt,
        tools=[fetch_latest_news]
    )

    response = await agent.ainvoke({
        "messages": [
            {"role": "user", "content": "What are the latest news on AI?"}
        ]
    })

    headlines = format_headlines(response)

    if headlines:
        message = headlines_to_text(headlines)
        send_telegram_message(message)


if __name__ == "__main__":
    asyncio.run(main())