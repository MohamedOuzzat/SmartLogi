import httpx
from fastapi import HTTPException
from app.core.config import settings

URL = "https://api.groq.com/openai/v1/chat/completions"

def demander(systeme: str, question: str) -> str:
    if not settings.GROQ_API_KEY:
        raise HTTPException(503, "Chatbot indisponible")
    try:
        r = httpx.post(
            URL,
            headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
            json={"model": settings.GROQ_MODEL, "temperature": 0.2,
                  "messages": [{"role": "system", "content": systeme},
                               {"role": "user", "content": question}]},
            timeout=15,
        )
        r.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(503, "Chatbot indisponible")
    return r.json()["choices"][0]["message"]["content"]