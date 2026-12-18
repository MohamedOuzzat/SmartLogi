from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.clients.models import ClientExpediteur


class ClientRepository:
    """Only database access. No business rules here."""

    def __init__(self, db: Session):
        self.db = db

    def get(self, entity_id: int) -> ClientExpediteur | None:
        return self.db.get(ClientExpediteur, entity_id)

    def list_query(self):
        return select(ClientExpediteur)

    def add(self, entity: ClientExpediteur) -> ClientExpediteur:
        self.db.add(entity)
        self.db.flush()
        return entity

    def delete(self, entity: ClientExpediteur) -> None:
        self.db.delete(entity)

    def get_by_email(self, email: str) -> ClientExpediteur | None:
        return self.db.scalar(select(ClientExpediteur).where(ClientExpediteur.email == email))
