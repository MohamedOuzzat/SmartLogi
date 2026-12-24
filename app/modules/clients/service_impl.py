from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.pagination import PageParams, paginate
from app.modules.colis.service import ColisUsageService
from app.modules.clients.exceptions import ClientHasAccount, EmailAlreadyUsed, ClientInUse, ClientNotFound
from app.modules.clients.mapper import ClientMapper
from app.modules.clients.models import ClientExpediteur
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientUpdate
from app.modules.clients.service import ClientExpediteurService


class ClientExpediteurServiceImpl(ClientExpediteurService):
    def __init__(self, db: Session, repo: ClientRepository, colis_usage: ColisUsageService):
        self.db = db
        self.repo = repo
        self.colis_usage = colis_usage

    def create(self, data: ClientCreate) -> ClientExpediteur:
        if self.repo.get_by_email(data.email):
            raise EmailAlreadyUsed(data.email)
        with transaction(self.db):
            entity = self.repo.add(ClientMapper.to_entity(data))
        return entity

    def get(self, entity_id: int) -> ClientExpediteur:
        entity = self.repo.get(entity_id)
        if entity is None:
            raise ClientNotFound(entity_id)
        return entity

    def list(self, params: PageParams, search: str | None):
        stmt = self.repo.list_query()
        if search:
            like = f"%{search}%"
            stmt = stmt.where(or_(ClientExpediteur.nom.ilike(like), ClientExpediteur.prenom.ilike(like),
                                  ClientExpediteur.email.ilike(like), ClientExpediteur.telephone.ilike(like)))
        return paginate(self.db, stmt, params,
                        {"nom": ClientExpediteur.nom, "prenom": ClientExpediteur.prenom, "email": ClientExpediteur.email})

    def update(self, entity_id: int, data: ClientUpdate) -> ClientExpediteur:
        entity = self.get(entity_id)
        if data.email and data.email != entity.email and self.repo.get_by_email(data.email):
            raise EmailAlreadyUsed(data.email)
        with transaction(self.db):
            ClientMapper.update_entity(entity, data)
        return entity

    def delete(self, entity_id: int) -> None:
        entity = self.get(entity_id)
        if entity.compte is not None:
            raise ClientHasAccount(entity.id)
        if self.colis_usage.exists_for_client(entity.id):
            raise ClientInUse(entity.id)
        with transaction(self.db):
            self.repo.delete(entity)
