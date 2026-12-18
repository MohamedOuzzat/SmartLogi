from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import Page, PageParams, build_page, page_params
from app.modules.livreurs.dependencies import LivreurServiceDep
from app.modules.livreurs.mapper import LivreurMapper
from app.modules.livreurs.schemas import LivreurCreate, LivreurResponse, LivreurUpdate

router = APIRouter(prefix="/livreurs", tags=["Gestionnaire - livreurs"])


@router.post("", response_model=LivreurResponse, status_code=status.HTTP_201_CREATED)
def create_livreur(data: LivreurCreate, service: LivreurServiceDep):
    return LivreurMapper.to_response(service.create(data))


@router.get("", response_model=Page[LivreurResponse])
def list_livreurs(service: LivreurServiceDep,
                  params: Annotated[PageParams, Depends(page_params)],
                  search: str | None = Query(None)):
    items, total = service.list(params, search)
    return build_page([LivreurMapper.to_response(x) for x in items], total, params)


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_livreur(livreur_id: int, service: LivreurServiceDep):
    return LivreurMapper.to_response(service.get(livreur_id))


@router.patch("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(livreur_id: int, data: LivreurUpdate, service: LivreurServiceDep):
    return LivreurMapper.to_response(service.update(livreur_id, data))


@router.delete("/{livreur_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_livreur(livreur_id: int, service: LivreurServiceDep):
    service.delete(livreur_id)
