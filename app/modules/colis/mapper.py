from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisResponse, HistoriqueResponse


class ColisMapper:
    @staticmethod
    def to_response(colis: Colis) -> ColisResponse:
        return ColisResponse.model_validate(colis)

    @staticmethod
    def to_historique(colis: Colis) -> list[HistoriqueResponse]:
        return [HistoriqueResponse.model_validate(h) for h in colis.historique]
