from datetime import date


def generate_numero_suivi(colis_id: int, today: date | None = None) -> str:
    """SL-<year>-<id on 6 digits>, e.g. SL-2026-000123.

    Built from the primary key, so it is unique by construction
    (the UNIQUE index on the column is the safety net).
    """
    year = (today or date.today()).year
    return f"SL-{year}-{colis_id:06d}"
