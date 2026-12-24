from tests.conftest import creer_compte, headers


def test_401_sans_token(client):
    """Sans token : accès refusé."""
    r = client.get("/utilisateurs")
    assert r.status_code == 401


def test_403_mauvais_role(client, db):
    """Un livreur n'a pas le droit de lister les utilisateurs."""
    creer_compte(db, "livreur@x.ma", "LIVREUR", id_livreur=1)
    r = client.get("/utilisateurs", headers=headers(client, "livreur@x.ma"))
    assert r.status_code == 403


def test_403_fiche_d_un_autre(client, db):
    """Un client ne peut pas lire la fiche d'un autre client."""
    creer_compte(db, "client@x.ma", "CLIENT", id_client_expediteur=1)
    r = client.get("/clients/2", headers=headers(client, "client@x.ma"))
    assert r.status_code == 403


def test_200_gestionnaire(client, db):
    """Le gestionnaire peut lister les utilisateurs."""
    creer_compte(db, "gest@x.ma", "GESTIONNAIRE")
    r = client.get("/utilisateurs", headers=headers(client, "gest@x.ma"))
    assert r.status_code == 200