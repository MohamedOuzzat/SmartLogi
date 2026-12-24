import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (charge toutes les tables)
from app.main import app
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.modules.utilisateur.models import Utilisateur

# Base SQLite en mémoire : vos vraies données ne sont jamais touchées
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False)

MOT_DE_PASSE = "Motdepasse1"


@pytest.fixture()
def db():
    Base.metadata.create_all(engine)
    session = TestingSession()
    yield session
    session.close()
    Base.metadata.drop_all(engine)


@pytest.fixture()
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


def creer_compte(db, email, role, **liens):
    """Crée un compte de test. liens : id_livreur=1 ou id_client_expediteur=1."""
    db.add(Utilisateur(
        email=email,
        mot_de_passe_hash=hash_password(MOT_DE_PASSE),
        role=role,
        **liens,
    ))
    db.commit()


def headers(client, email):
    """Se connecte et renvoie l'en-tête Authorization."""
    r = client.post("/auth/login", data={"username": email, "password": MOT_DE_PASSE})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}