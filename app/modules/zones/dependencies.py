from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.service import ColisUsageService
from app.modules.colis.usage_dependencies import get_colis_usage_service
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.service import ZoneService
from app.modules.zones.service_impl import ZoneServiceImpl


def get_zone_repository(db: Annotated[Session, Depends(get_db)]) -> ZoneRepository:
    return ZoneRepository(db)


def get_zone_service(
    db: Annotated[Session, Depends(get_db)],
    repo: Annotated[ZoneRepository, Depends(get_zone_repository)],
    colis_usage: Annotated[ColisUsageService, Depends(get_colis_usage_service)],
) -> ZoneService:  # return type is the ABSTRACT class
    return ZoneServiceImpl(db, repo, colis_usage)


ZoneServiceDep = Annotated[ZoneService, Depends(get_zone_service)]
