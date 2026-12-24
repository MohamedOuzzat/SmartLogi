"""Import every model so Base.metadata knows all tables (used by Alembic)."""
from app.core.database import Base  # noqa: F401
from app.modules.clients.models import ClientExpediteur  # noqa: F401
from app.modules.colis.models import Colis  # noqa: F401
from app.modules.destinataires.models import Destinataire  # noqa: F401
from app.modules.historique.models import HistoriqueLivraison  # noqa: F401
from app.modules.livreurs.models import Livreur  # noqa: F401
from app.modules.zones.models import Zone  # noqa: F401
from app.modules.utilisateur.models import Utilisateur  # noqa: F401
