from app.core.exceptions import (
    BusinessValidationException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.modules.colis.enums import StatutColis


class ColisNotFound(NotFoundException):
    def __init__(self, ref):
        super().__init__(f"Parcel {ref} not found")


class InvalidTransition(ConflictException):
    def __init__(self, current: StatutColis):
        super().__init__(f"No transition allowed from status {current.value}")


class ColisNotModifiable(ConflictException):
    def __init__(self, reason: str):
        super().__init__(reason)


class LivreurNotAssigned(ForbiddenException):
    def __init__(self, livreur_id: int, colis_id: int):
        super().__init__(f"Driver {livreur_id} is not assigned to parcel {colis_id}")


class LivreurRequired(ConflictException):
    def __init__(self):
        super().__init__("A driver must be assigned before COLLECTE")


class LivreurOutOfZone(BusinessValidationException):
    def __init__(self, livreur_id: int, zone_id: int):
        super().__init__(f"Driver {livreur_id} does not belong to zone {zone_id}")


class ProofNotAllowed(ConflictException):
    def __init__(self):
        super().__init__("A proof can only be uploaded when the parcel is EN_TRANSIT")


class ProofMissing(BusinessValidationException):
    def __init__(self):
        super().__init__("A delivery proof is required before LIVRE")


class InvalidProofFile(BusinessValidationException):
    def __init__(self, reason: str):
        super().__init__(f"Invalid proof file: {reason}")
