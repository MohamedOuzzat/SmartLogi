from app.core.exceptions import ConflictException, NotFoundException


class ZoneNotFound(NotFoundException):
    def __init__(self, zone_id: int):
        super().__init__(f"Zone {zone_id} not found", {"zone_id": zone_id})


class CodePostalAlreadyUsed(ConflictException):
    def __init__(self, code_postal: str):
        super().__init__(f"Postal code {code_postal} is already used")


class ZoneInUse(ConflictException):
    def __init__(self, zone_id: int):
        super().__init__(f"Zone {zone_id} has delivery drivers or parcels and cannot be deleted")
