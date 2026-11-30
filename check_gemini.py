import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()
client = genai.Client()

# Sirf text/chat models rakhein (image/embedding models yahan na dalein)
models_to_try = [
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
    "gemma-4-31b-it",
]

prompt = "Reply with 'Connection successful!'"

for model_name in models_to_try:
    for attempt in range(2):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            print(f"[{model_name}] {response.text}")
            raise SystemExit(0)
        except errors.APIError as e:
            if e.code in (429, 503) and attempt == 0:
                print(f"{model_name} ne {e.code} diya, 2s baad retry...")
                time.sleep(2)
            else:
                print(f"{model_name} skip hua ({e.code}): {e.message}")
                break

print("Koi bhi model is waqt respond nahi kar raha.")