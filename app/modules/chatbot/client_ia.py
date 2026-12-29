from abc import ABC, abstractmethod

import httpx

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableException
from app.core.logging import logger

URL = "https://api.groq.com/openai/v1/chat/completions"


class ChatbotIndisponible(ServiceUnavailableException):
    def __init__(self):
        super().__init__("Le chatbot est momentanément indisponible")


class ClientIA(ABC):
    @abstractmethod
    def envoyer(self, messages: list[dict]) -> str:
        """Renvoie le texte de la réponse du modèle."""


class GroqClientIA(ClientIA):
    def envoyer(self, messages: list[dict]) -> str:
        if not settings.GROQ_API_KEY:
            logger.error("Groq : aucune clé configurée")
            raise ChatbotIndisponible()
        try:
            r = httpx.post(
                URL,
                headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
                json={"model": settings.GROQ_MODEL, "temperature": 0.2, "messages": messages},
                timeout=settings.GROQ_TIMEOUT_SECONDS,
            )
            r.raise_for_status()
            texte = r.json()["choices"][0]["message"]["content"]
        except httpx.TimeoutException:
            logger.error("Groq : délai dépassé")
            raise ChatbotIndisponible() from None
        except httpx.HTTPStatusError as e:
            logger.error("Groq : erreur HTTP %s", e.response.status_code)
            raise ChatbotIndisponible() from None
        except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
            logger.error("Groq : injoignable ou réponse inattendue")
            raise ChatbotIndisponible() from None
        if not texte or not texte.strip():
            logger.error("Groq : réponse vide")
            raise ChatbotIndisponible()
        return texte.strip()


def get_client_ia() -> ClientIA:
    return GroqClientIA()
