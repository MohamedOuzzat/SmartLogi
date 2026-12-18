from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.service import ColisUsageService
from app.modules.colis.usage_dependencies import get_colis_usage_service
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.service import DestinataireService
from app.modules.destinataires.service_impl import DestinataireServiceImpl


def get_destinataires_service(
    db: Annotated[Session, Depends(get_db)],
    colis_usage: Annotated[ColisUsageService, Depends(get_colis_usage_service)],
) -> DestinataireService:
    return DestinataireServiceImpl(db, DestinataireRepository(db), colis_usage)


DestinataireServiceDep = Annotated[DestinataireService, Depends(get_destinataires_service)]
