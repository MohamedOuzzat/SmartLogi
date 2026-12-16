from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.clients.dependencies import get_clients_service
from app.modules.clients.service import ClientExpediteurService
from app.modules.colis.repository import ColisRepository
from app.modules.colis.service import ColisService
from app.modules.colis.service_impl import ColisServiceImpl
from app.modules.destinataires.dependencies import get_destinataires_service
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.dependencies import get_livreurs_service
from app.modules.livreurs.service import LivreurService
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService


def get_colis_service(
    db: Annotated[Session, Depends(get_db)],
    zone_service: Annotated[ZoneService, Depends(get_zone_service)],
    livreur_service: Annotated[LivreurService, Depends(get_livreurs_service)],
    client_service: Annotated[ClientExpediteurService, Depends(get_clients_service)],
    destinataire_service: Annotated[DestinataireService, Depends(get_destinataires_service)],
) -> ColisService:
    # FastAPI caches get_db per request, so every service shares the SAME session.
    return ColisServiceImpl(db, ColisRepository(db), zone_service, livreur_service,
                            client_service, destinataire_service)


ColisServiceDep = Annotated[ColisService, Depends(get_colis_service)]
