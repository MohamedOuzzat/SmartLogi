from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.livreurs.models import Livreur


class LivreurRepository:
    """Only database access. No business rules here."""

    def __init__(self, db: Session):
        self.db = db

    def get(self, livreur_id: int) -> Livreur | None:
        return self.db.get(Livreur, livreur_id)

    def list_query(self):
        return select(Livreur)

    def add(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.flush()
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
