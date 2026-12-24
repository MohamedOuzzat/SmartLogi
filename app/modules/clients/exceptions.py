from app.core.exceptions import ConflictException, NotFoundException


class ClientNotFound(NotFoundException):
    def __init__(self, entity_id: int):
        super().__init__(f"Client {entity_id} not found", {"id": entity_id})


class ClientInUse(ConflictException):
    def __init__(self, entity_id: int):
        super().__init__(f"Client {entity_id} is linked to parcels and cannot be deleted")


class EmailAlreadyUsed(ConflictException):
    def __init__(self, email: str):
        super().__init__(f"Email {email} is already used")


class ClientHasAccount(ConflictException):
    def __init__(self, entity_id: int):
        super().__init__(f"Client {entity_id} is linked to a user account and cannot be deleted")
