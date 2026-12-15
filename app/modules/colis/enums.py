from enum import Enum


class StatutColis(str, Enum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    EN_STOCK = "EN_STOCK"
    EN_TRANSIT = "EN_TRANSIT"
    LIVRE = "LIVRE"


class PrioriteColis(str, Enum):
    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"


# The ONLY allowed transitions: one step forward, no going back, no jumps.
NEXT_STATUT: dict[StatutColis, StatutColis] = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.EN_STOCK,
    StatutColis.EN_STOCK: StatutColis.EN_TRANSIT,
    StatutColis.EN_TRANSIT: StatutColis.LIVRE,
}

ASSIGNABLE_STATUTS = {StatutColis.CREE, StatutColis.COLLECTE, StatutColis.EN_STOCK}
