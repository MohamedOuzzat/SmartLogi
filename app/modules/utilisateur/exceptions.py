from app.core.exceptions import ConflictException, NotFoundException


class UtilisateurNotFound(NotFoundException):
    def __init__(self, utilisateur_id: int):
        super().__init__(f"Utilisateur {utilisateur_id} introuvable", {"utilisateur_id": utilisateur_id})


class FicheNotFound(NotFoundException):
    def __init__(self, kind: str, fiche_id: int):
        super().__init__(f"Fiche {kind} {fiche_id} introuvable", {"fiche_id": fiche_id})


class EmailDejaUtilise(ConflictException):
    def __init__(self, email: str):
        super().__init__("Cet email est déjà utilisé", {"email": email})


class FicheDejaLiee(ConflictException):
    def __init__(self, kind: str, fiche_id: int):
        super().__init__(f"La fiche {kind} {fiche_id} a déjà un compte", {"fiche_id": fiche_id})


class SuppressionDeSoiMeme(ConflictException):
    def __init__(self):
        super().__init__("Vous ne pouvez pas supprimer votre propre compte")


class LivreurAvecColisNonLivres(ConflictException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Le livreur {livreur_id} a encore des colis non livrés",
                         {"livreur_id": livreur_id})
