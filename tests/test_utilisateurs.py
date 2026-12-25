from app.modules.clients.models import ClientExpediteur
from tests.conftest import creer_compte, headers


def test_post_utilisateur_201_puis_409(client, db):
    """Créer un compte CLIENT : 201 ; un second compte sur la même fiche : 409."""
    db.add(ClientExpediteur(nom="A", prenom="B", email="fiche@x.ma",
                            telephone="0600000000", adresse="Rue 1"))
    creer_compte(db, "gest@x.ma", "GESTIONNAIRE")
    h = headers(client, "gest@x.ma")

    corps = {"email": "nouveau@x.ma", "mot_de_passe": "Motdepasse1",
             "role": "CLIENT", "id_client_expediteur": 1}
    r = client.post("/utilisateurs", json=corps, headers=h)
    assert r.status_code == 201, r.text
    assert r.json()["email"] == "nouveau@x.ma"

    corps2 = {**corps, "email": "autre@x.ma"}
    r = client.post("/utilisateurs", json=corps2, headers=h)
    assert r.status_code == 409, r.text
