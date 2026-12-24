from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.service import ColisUsageService
from app.modules.colis.usage_dependencies import get_colis_usage_service
from app.modules.utilisateur.repository import UtilisateurRepository
from app.modules.utilisateur.service_impl import UtilisateurServiceImpl


def get_utilisateur_service(
    db: Annotated[Session, Depends(get_db)],
    colis_usage: Annotated[ColisUsageService, Depends(get_colis_usage_service)],
) -> UtilisateurServiceImpl:
    return UtilisateurServiceImpl(db, UtilisateurRepository(db), colis_usage)


UtilisateurServiceDep = Annotated[UtilisateurServiceImpl, Depends(get_utilisateur_service)]
