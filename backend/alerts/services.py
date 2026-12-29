from django.utils import timezone

from alerts.models import Alerte
from products.models import Produit


def synchroniser_alerte_stock(produit: Produit) -> Alerte | None:
    """
    RG2 : déclenche ou clôture l'alerte selon quantite <= seuil_min.
    """
    alerte_active = (
        Alerte.objects.filter(produit=produit, statut=Alerte.Statut.ACTIVE)
        .order_by("-date")
        .first()
    )

    if produit.quantite <= produit.seuil_min:
        if alerte_active:
            return alerte_active
        return Alerte.objects.create(
            produit=produit,
            date=timezone.now(),
            statut=Alerte.Statut.ACTIVE,
            message=(
                f"Stock critique pour {produit.reference} : "
                f"{produit.quantite} <= seuil {produit.seuil_min}."
            ),
        )

    if alerte_active:
        alerte_active.statut = Alerte.Statut.TRAITEE
        alerte_active.save(update_fields=["statut"])
    return None
