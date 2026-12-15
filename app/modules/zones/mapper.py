from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate


class ZoneMapper:
    @staticmethod
    def to_entity(data: ZoneCreate) -> Zone:
        return Zone(**data.model_dump())

    @staticmethod
    def update_entity(zone: Zone, data: ZoneUpdate) -> Zone:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(zone, field, value)
        return zone

    @staticmethod
    def to_response(zone: Zone) -> ZoneResponse:
        return ZoneResponse.model_validate(zone)
