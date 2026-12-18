from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.service import ColisUsageService
from app.modules.colis.usage_dependencies import get_colis_usage_service
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.service import LivreurService
from app.modules.livreurs.service_impl import LivreurServiceImpl
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService


def get_livreurs_service(
    db: Annotated[Session, Depends(get_db)],
    zone_service: Annotated[ZoneService, Depends(get_zone_service)],
    colis_usage: Annotated[ColisUsageService, Depends(get_colis_usage_service)],
) -> LivreurService:
    return LivreurServiceImpl(db, LivreurRepository(db), zone_service, colis_usage)


LivreurServiceDep = Annotated[LivreurService, Depends(get_livreurs_service)]
