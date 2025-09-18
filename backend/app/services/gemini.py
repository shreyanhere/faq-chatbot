from openai import OpenAI
import os

class GeminiService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def generate_response(self, prompt: str) -> str:
        resp = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.0,
        )
        return resp.choices[0].message.content.strip()

# Singleton instance for use in API
gemini_service = GeminiService()

def generate_with_gemini(prompt: str) -> str:
    return gemini_service.generate_response(prompt)