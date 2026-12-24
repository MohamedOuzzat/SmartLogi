from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.clients.models import ClientExpediteur
from app.modules.livreurs.models import Livreur
from app.modules.utilisateur.models import RoleUtilisateur, Utilisateur


class UtilisateurRepository:
    """Only database access. No business rules here."""

    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id: int) -> Utilisateur | None:
        return self.db.get(Utilisateur, user_id)

    def get_by_email(self, email: str) -> Utilisateur | None:
        return self.db.scalar(select(Utilisateur).where(Utilisateur.email == email))

    def get_livreur(self, livreur_id: int) -> Livreur | None:
        return self.db.get(Livreur, livreur_id)

    def get_client(self, client_id: int) -> ClientExpediteur | None:
        return self.db.get(ClientExpediteur, client_id)

    def exists_for_livreur(self, livreur_id: int) -> bool:
        return self.db.scalar(select(Utilisateur.id).where(Utilisateur.id_livreur == livreur_id)) is not None

    def exists_for_client(self, client_id: int) -> bool:
        return self.db.scalar(
            select(Utilisateur.id).where(Utilisateur.id_client_expediteur == client_id)) is not None

    def list_query(self, role: RoleUtilisateur | None = None):
        stmt = select(Utilisateur)
        if role is not None:
            stmt = stmt.where(Utilisateur.role == role)
        return stmt

    def add(self, user: Utilisateur) -> Utilisateur:
        self.db.add(user)
        self.db.flush()
        return user

    def delete(self, user: Utilisateur) -> None:
        self.db.delete(user)
