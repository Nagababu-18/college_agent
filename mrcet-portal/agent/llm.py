"""Thin wrapper around the Gemini API (google-genai SDK).

If no GEMINI_API_KEY is set, `available` is False and the rest of the
agent falls back to an offline demo mode (keyword search, no LLM).
"""
import json
import os

DEFAULT_MODEL = "gemini-3.5-flash-lite"
DEFAULT_EMBED_MODEL = "gemini-embedding-001"


class LLM:
    def __init__(self, api_key=None, model=None, embed_model=None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        self.model = model or os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
        self.embed_model = embed_model or os.getenv("GEMINI_EMBED_MODEL", DEFAULT_EMBED_MODEL)
        self.client = None
        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as exc:  # SDK missing or bad key format
                print(f"[llm] Gemini client not available: {exc}")

    @property
    def available(self):
        return self.client is not None

    def generate(self, system, prompt, json_mode=False, temperature=0.2):
        from google.genai import types
        config = types.GenerateContentConfig(
            system_instruction=system,
            temperature=temperature,
            response_mime_type="application/json" if json_mode else None,
        )
        resp = self.client.models.generate_content(model=self.model, contents=prompt, config=config)
        text = resp.text or ""
        if json_mode:
            text = text.strip().removeprefix("```json").removesuffix("```").strip()
            return json.loads(text)
        return text

    def embed(self, texts, batch_size=50):
        """Return one vector per text."""
        vectors = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            resp = self.client.models.embed_content(model=self.embed_model, contents=batch)
            vectors.extend(e.values for e in resp.embeddings)
        return vectors
