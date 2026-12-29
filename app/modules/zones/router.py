from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.modules.auth.dependencies import get_gestionnaire_ou_client, require_roles
from app.core.pagination import Page, PageParams, build_page, page_params
from app.modules.zones.dependencies import ZoneServiceDep
from app.modules.zones.mapper import ZoneMapper
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate

router = APIRouter(prefix="/zones", tags=["Zones"])


@router.post("", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_roles("GESTIONNAIRE"))])
def create_zone(data: ZoneCreate, service: ZoneServiceDep):
    return ZoneMapper.to_response(service.create(data))


@router.get("", response_model=Page[ZoneResponse],
            dependencies=[Depends(get_gestionnaire_ou_client)])
def list_zones(
    service: ZoneServiceDep,
    params: Annotated[PageParams, Depends(page_params)],
    search: str | None = Query(None),
):
    items, total = service.list(params, search)
    return build_page([ZoneMapper.to_response(z) for z in items], total, params)


@router.get("/{zone_id}", response_model=ZoneResponse,
            dependencies=[Depends(get_gestionnaire_ou_client)])
def get_zone(zone_id: int, service: ZoneServiceDep):
    return ZoneMapper.to_response(service.get(zone_id))


@router.patch("/{zone_id}", response_model=ZoneResponse, dependencies=[Depends(require_roles("GESTIONNAIRE"))])
def update_zone(zone_id: int, data: ZoneUpdate, service: ZoneServiceDep):
    return ZoneMapper.to_response(service.update(zone_id, data))


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_roles("GESTIONNAIRE"))])
def delete_zone(zone_id: int, service: ZoneServiceDep):
    service.delete(zone_id)
