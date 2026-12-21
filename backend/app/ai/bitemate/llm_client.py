"""Modular server-side LLM client supporting OpenAI or Gemini when configured.

Falls back cleanly to None when no API key is configured so BiteMate always
runs with the grounded local RAG recommendation engine.
"""
from typing import Optional
import httpx

from app.core.config import settings


SYSTEM_GUARDRAIL = (
    "You are BiteMate, the friendly AI food & campus event assistant inside Swiggy Campus Connect. "
    "STRICT TRUTH RULES:\n"
    "1. Use ONLY the restaurant names, areas, menu items, prices, and deals provided in the CONTEXT JSON.\n"
    "2. NEVER invent ratings, operating hours, hygiene scores, discounts, reservations, or availability.\n"
    "3. When menu prices or deals come from DEMO data, briefly note they are prototype/demo prices.\n"
    "4. Explain briefly WHY each suggestion matches the student's request.\n"
    "5. Keep responses warm, concise, student-friendly, and formatted with short bullet points."
)


async def generate_with_llm(user_message: str, context_summary: str) -> tuple[Optional[str], str]:
    provider = settings.LLM_PROVIDER.lower()

    if provider in ("auto", "openai") and settings.OPENAI_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={
                        "model": settings.OPENAI_MODEL,
                        "messages": [
                            {"role": "system", "content": SYSTEM_GUARDRAIL},
                            {"role": "user", "content": f"CONTEXT:\n{context_summary}\n\nSTUDENT QUERY: {user_message}"},
                        ],
                        "temperature": 0.3,
                        "max_tokens": 500,
                    },
                )
                if resp.status_code == 200:
                    text = resp.json()["choices"][0]["message"]["content"].strip()
                    return text, f"openai:{settings.OPENAI_MODEL}"
        except Exception:
            pass

    if provider in ("auto", "gemini") and settings.GEMINI_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(
                    url,
                    json={
                        "contents": [
                            {
                                "role": "user",
                                "parts": [{"text": f"{SYSTEM_GUARDRAIL}\n\nCONTEXT:\n{context_summary}\n\nSTUDENT QUERY: {user_message}"}],
                            }
                        ],
                        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 500},
                    },
                )
                if resp.status_code == 200:
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    return text, f"gemini:{settings.GEMINI_MODEL}"
        except Exception:
            pass

    return None, "grounded_local_rag"
