from fastapi import HTTPException

from app.modules.chatbot import router as chatbot_router

QUESTION = {"question": "Où en est mon colis ?"}


def test_200_reponse_du_faux_modele(client, monkeypatch):
    """Le modèle est remplacé par un faux : Groq n'est jamais appelé."""
    appels = []

    def faux_modele(systeme, question):
        appels.append(question)
        return "Votre colis est en route."

    monkeypatch.setattr(chatbot_router, "demander", faux_modele)
    r = client.post("/chatbot/messages", json=QUESTION)
    assert r.status_code == 200
    assert r.json() == {"reponse": "Votre colis est en route."}
    assert appels == [QUESTION["question"]]


def test_503_modele_indisponible(client, monkeypatch):
    """Si le modèle est en panne, l'API répond 503."""
    def modele_en_panne(systeme, question):
        raise HTTPException(503, "Chatbot indisponible")

    monkeypatch.setattr(chatbot_router, "demander", modele_en_panne)
    r = client.post("/chatbot/messages", json=QUESTION)
    assert r.status_code == 503


def test_chatbot_public_sans_token(client, monkeypatch):
    """La route chatbot est publique (aucun token requis) : pas de 401."""
    monkeypatch.setattr(chatbot_router, "demander", lambda s, q: "ok")
    r = client.post("/chatbot/messages", json=QUESTION)
    assert r.status_code != 401
