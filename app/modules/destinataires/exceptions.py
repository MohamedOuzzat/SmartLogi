from app.core.exceptions import ConflictException, NotFoundException


class DestinataireNotFound(NotFoundException):
    def __init__(self, entity_id: int):
        super().__init__(f"Recipient {entity_id} not found", {"id": entity_id})


class DestinataireInUse(ConflictException):
    def __init__(self, entity_id: int):
        super().__init__(f"Recipient {entity_id} is linked to parcels and cannot be deleted")
