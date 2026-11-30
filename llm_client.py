import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

load_dotenv()

DEFAULT_MODELS = [
    "gemini-3.6-flash",
    "gemini-3.1-flash-lite",
    "gemini-1.5-flash",
]


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY ya GOOGLE_API_KEY .env file mein set nahi hai.")
    return genai.Client(api_key=api_key)


def generate_text(
    prompt: str,
    system_instruction: str | None = None,
    models: list[str] | None = None,
    temperature: float = 0.7,
    max_retries_per_model: int = 3,
    base_delay: float = 2.0,
) -> tuple[str, str]:
    client = _get_client()
    model_chain = models or DEFAULT_MODELS
    last_error: Exception | None = None

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
    )

    for model_name in model_chain:
        for attempt in range(1, max_retries_per_model + 1):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                )
                if response and response.text:
                    return response.text, model_name
                last_error = RuntimeError(f"{model_name} ne khali response diya.")
                break
            except APIError as e:
                last_error = e
                code = getattr(e, "code", None) or getattr(e, "status_code", None)
                if code in (503, 504) and attempt < max_retries_per_model:
                    wait_time = base_delay * attempt
                    print(f"{model_name} ne {code} diya, {wait_time:.0f}s baad retry ({attempt}/{max_retries_per_model})...")
                    time.sleep(wait_time)
                    continue
                print(f"{model_name} skip hua ({code}): {e}")
                break
            except Exception as e:
                last_error = e
                print(f"{model_name} par error aaya: {e}")
                break

    raise RuntimeError(f"Sab models fail ho gaye. Aakhri error: {last_error}")