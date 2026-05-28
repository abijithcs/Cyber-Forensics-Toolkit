from dotenv import load_dotenv
import google.generativeai as genai
import os

load_dotenv()
key = os.getenv("GEMINI_API_KEY")

if not key:
    print("❌ No GEMINI_API_KEY found in .env")
    exit()

genai.configure(api_key=key)

print("🔍 Listing available models for your Gemini API key...\n")

try:
    models = list(genai.list_models())
    for m in models:
        print("MODEL:", m.name)
        print("Supported methods:", m.supported_generation_methods)
        print("-" * 40)

except Exception as e:
    print("❌ Error listing models:", e)
