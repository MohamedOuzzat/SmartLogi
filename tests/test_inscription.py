NOUVEAU = {"prenom": "Lina", "nom": "Alami", "email": "Lina@Example.ma", "telephone": "0612345678",
           "adresse": "3 rue Atlas", "mot_de_passe": "Motdepasse1", "role": "GESTIONNAIRE"}


def test_inscription_cree_un_compte_client(client):
    r = client.post("/auth/register", json=NOUVEAU)   # le champ "role" est ignoré
    assert r.status_code == 201, r.text
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {r.json()['access_token']}"}).json()
    assert me["role"] == "CLIENT"
    assert me["email"] == "lina@example.ma"
    assert me["id_client_expediteur"] is not None


def test_email_deja_utilise_refuse(client):
    assert client.post("/auth/register", json=NOUVEAU).status_code == 201
    assert client.post("/auth/register", json=NOUVEAU).status_code == 409
