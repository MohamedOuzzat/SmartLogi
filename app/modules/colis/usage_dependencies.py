"""Kept apart from dependencies.py on purpose: zones/livreurs/clients/destinataires
import this file, and colis/dependencies.py imports theirs. One file would create
a circular import."""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.repository import ColisRepository
from app.modules.colis.service import ColisUsageService
from app.modules.colis.service_impl import ColisUsageServiceImpl


def get_colis_usage_service(db: Annotated[Session, Depends(get_db)]) -> ColisUsageService:
    return ColisUsageServiceImpl(ColisRepository(db))
