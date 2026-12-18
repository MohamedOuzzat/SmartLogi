from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.destinataires.models import Destinataire


class DestinataireRepository:
    """Only database access. No business rules here."""

    def __init__(self, db: Session):
        self.db = db

    def get(self, entity_id: int) -> Destinataire | None:
        return self.db.get(Destinataire, entity_id)

    def list_query(self):
        return select(Destinataire)

    def add(self, entity: Destinataire) -> Destinataire:
        self.db.add(entity)
        self.db.flush()
        return entity

    def delete(self, entity: Destinataire) -> None:
        self.db.delete(entity)
