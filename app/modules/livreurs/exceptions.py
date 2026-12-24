from app.core.exceptions import ConflictException, NotFoundException


class LivreurNotFound(NotFoundException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Driver {livreur_id} not found", {"livreur_id": livreur_id})


class LivreurHasActiveParcels(ConflictException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Driver {livreur_id} still has undelivered parcels: zone cannot change")


class LivreurInUse(ConflictException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Driver {livreur_id} is linked to parcels and cannot be deleted")


class LivreurHasAccount(ConflictException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Driver {livreur_id} is linked to a user account and cannot be deleted")
