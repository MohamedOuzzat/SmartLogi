from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.pagination import PageParams, paginate
from app.modules.colis.service import ColisUsageService
from app.modules.destinataires.exceptions import DestinataireInUse, DestinataireNotFound
from app.modules.destinataires.mapper import DestinataireMapper
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireUpdate
from app.modules.destinataires.service import DestinataireService


class DestinataireServiceImpl(DestinataireService):
    def __init__(self, db: Session, repo: DestinataireRepository, colis_usage: ColisUsageService):
        self.db = db
        self.repo = repo
        self.colis_usage = colis_usage

    def create(self, data: DestinataireCreate) -> Destinataire:
        with transaction(self.db):
            entity = self.repo.add(DestinataireMapper.to_entity(data))
        return entity

    def get(self, entity_id: int) -> Destinataire:
        entity = self.repo.get(entity_id)
        if entity is None:
            raise DestinataireNotFound(entity_id)
        return entity

    def list(self, params: PageParams, search: str | None):
        stmt = self.repo.list_query()
        if search:
            like = f"%{search}%"
            stmt = stmt.where(or_(Destinataire.nom.ilike(like), Destinataire.prenom.ilike(like),
                                  Destinataire.email.ilike(like), Destinataire.telephone.ilike(like)))
        return paginate(self.db, stmt, params,
                        {"nom": Destinataire.nom, "prenom": Destinataire.prenom, "email": Destinataire.email})

    def update(self, entity_id: int, data: DestinataireUpdate) -> Destinataire:
        entity = self.get(entity_id)
        with transaction(self.db):
            DestinataireMapper.update_entity(entity, data)
        return entity

    def delete(self, entity_id: int) -> None:
        entity = self.get(entity_id)
        if self.colis_usage.exists_for_destinataire(entity.id):
            raise DestinataireInUse(entity.id)
        with transaction(self.db):
            self.repo.delete(entity)
