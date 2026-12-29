import pytest

from app.main import app
from app.modules.chatbot.client_ia import ChatbotIndisponible, ClientIA, get_client_ia

QUESTION = {"question": "Où en est mon colis ?"}


class FauxModele(ClientIA):
    def __init__(self, panne=False):
        self.appels, self.panne = [], panne

    def envoyer(self, messages):
        self.appels.append(messages)
        if self.panne:
            raise ChatbotIndisponible()
        return "Votre colis est en route."


@pytest.fixture()
def modele(client):
    faux = FauxModele()
    app.dependency_overrides[get_client_ia] = lambda: faux
    return faux


def test_200_reponse_du_faux_modele(client, modele):
    r = client.post("/chatbot/messages", json=QUESTION)   # public : aucun jeton
    assert r.status_code == 200
    assert r.json() == {"reponse": "Votre colis est en route."}
    assert modele.appels[0][-1] == {"role": "user", "content": QUESTION["question"]}


def test_503_modele_indisponible(client, modele):
    modele.panne = True
    r = client.post("/chatbot/messages", json=QUESTION)
    assert r.status_code == 503
    assert r.json()["error"] == "SERVICE_UNAVAILABLE"


def test_404_numero_inconnu_sans_appel_au_modele(client, modele):
    r = client.post("/chatbot/messages", json={**QUESTION, "numero_suivi": "SL-0000-000000"})
    assert r.status_code == 404
    assert modele.appels == []
