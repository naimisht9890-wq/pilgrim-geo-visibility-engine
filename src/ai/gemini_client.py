
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash-lite"

if not API_KEY:
    raise ValueError("GEMINI_API_KEY missing in .env file")

client = genai.Client(api_key=API_KEY)


def ask_gemini(prompt, temperature=0.0, use_google_search=False):
    config = types.GenerateContentConfig(
        temperature=temperature,
    )
    if use_google_search:
        config.tools = [types.Tool(google_search=types.GoogleSearch())]

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=config,
    )

    return response.text


if __name__ == "__main__":
    answer = ask_gemini(
        "Explain hair fall in India in three simple sentences."
    )
    print(answer)
