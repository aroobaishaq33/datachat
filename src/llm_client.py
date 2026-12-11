import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

_api_key = os.getenv("GEMINI_API_KEY")
if not _api_key:
    raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

_client = genai.Client(api_key=_api_key)
MODEL = "gemini-3.5-flash-lite"


def ask_llm(prompt: str) -> str:
    response = _client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={"temperature": 0},
    )
    return response.text


if __name__ == "__main__":
    print(ask_llm("Reply with the single word: ready"))
