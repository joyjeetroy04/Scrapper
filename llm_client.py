import os
from dotenv import load_dotenv
from openai import OpenAI, AuthenticationError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


# Load environment variables
load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    raise ValueError("❌ OPENAI_API_KEY not found in environment variables.")

# ✅ OpenRouter setup (CRITICAL CHANGE)
client = OpenAI(
    api_key=API_KEY,
    base_url="https://openrouter.ai/api/v1"
)

# ✅ OpenRouter model format
MODEL = "openai/gpt-4o-mini"


class LLMError(Exception):
    pass


def build_prompt(review_text: str) -> str:
    return f"""
You are an AI assistant analyzing product reviews.

Tasks:
1. Determine the sentiment (Positive / Neutral / Negative)
2. Provide a short summary (1-2 sentences)

Review:
\"\"\"
{review_text}
\"\"\"

Respond strictly in this format:
Sentiment: <value>
Summary: <value>
"""


@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(Exception)
)
def analyze_review(review_text: str) -> dict:
    try:
        prompt = build_prompt(review_text)

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
        )

        raw_content = response.choices[0].message.content

        if not raw_content:
            raise LLMError("Empty response from LLM")

        return parse_response(raw_content.strip())

    # ❌ Invalid OpenRouter key
    except AuthenticationError:
        print("❌ Invalid OpenRouter API key.")
        raise

    # 🔁 Retry other failures
    except Exception as e:
        print(f"⚠️ LLM call failed, retrying... Error: {e}")
        raise


def parse_response(response_text: str) -> dict:
    sentiment = "Unknown"
    summary = "N/A"

    for line in response_text.split("\n"):
        if line.lower().startswith("sentiment"):
            sentiment = line.split(":", 1)[1].strip()
        elif line.lower().startswith("summary"):
            summary = line.split(":", 1)[1].strip()

    return {
        "sentiment": sentiment,
        "summary": summary
    }