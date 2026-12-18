from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.service import ColisUsageService
from app.modules.colis.usage_dependencies import get_colis_usage_service
from app.modules.clients.repository import ClientRepository
from app.modules.clients.service import ClientExpediteurService
from app.modules.clients.service_impl import ClientExpediteurServiceImpl


def get_clients_service(
    db: Annotated[Session, Depends(get_db)],
    colis_usage: Annotated[ColisUsageService, Depends(get_colis_usage_service)],
) -> ClientExpediteurService:
    return ClientExpediteurServiceImpl(db, ClientRepository(db), colis_usage)


ClientServiceDep = Annotated[ClientExpediteurService, Depends(get_clients_service)]
