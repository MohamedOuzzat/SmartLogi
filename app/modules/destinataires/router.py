from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.modules.auth.dependencies import get_gestionnaire, get_gestionnaire_ou_client
from app.core.pagination import Page, PageParams, build_page, page_params
from app.modules.destinataires.dependencies import DestinataireServiceDep
from app.modules.destinataires.mapper import DestinataireMapper
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate

router = APIRouter(prefix="/destinataires", tags=["Gestionnaire - destinataires"])


@router.post("", response_model=DestinataireResponse, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(get_gestionnaire_ou_client)])
def create_destinataire(data: DestinataireCreate, service: DestinataireServiceDep):
    return DestinataireMapper.to_response(service.create(data))


@router.get("", response_model=Page[DestinataireResponse], dependencies=[Depends(get_gestionnaire)])
def list_destinataires(service: DestinataireServiceDep,
             params: Annotated[PageParams, Depends(page_params)],
             search: str | None = Query(None)):
    items, total = service.list(params, search)
    return build_page([DestinataireMapper.to_response(x) for x in items], total, params)


@router.get("/{destinataire_id}", response_model=DestinataireResponse,
            dependencies=[Depends(get_gestionnaire)])
def get_destinataire(destinataire_id: int, service: DestinataireServiceDep):
    return DestinataireMapper.to_response(service.get(destinataire_id))


@router.patch("/{destinataire_id}", response_model=DestinataireResponse,
              dependencies=[Depends(get_gestionnaire)])
def update_destinataire(destinataire_id: int, data: DestinataireUpdate, service: DestinataireServiceDep):
    return DestinataireMapper.to_response(service.update(destinataire_id, data))


@router.delete("/{destinataire_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(get_gestionnaire)])
def delete_destinataire(destinataire_id: int, service: DestinataireServiceDep):
    service.delete(destinataire_id)
