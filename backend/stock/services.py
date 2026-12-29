from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from alerts.services import synchroniser_alerte_stock
from products.models import Produit
from stock.models import Mouvement


@transaction.atomic
def creer_mouvement_atomique(
    *,
    produit_id,
    utilisateur,
    type_mouvement,
    quantite,
    commentaire="",
    date=None,
):
    """
    Enregistre un mouvement de stock de façon atomique.
    RG1 : refuse une sortie si quantite > produit.quantite.
    RG3 : trace utilisateur + date.
    RG2 : crée une alerte si quantite <= seuil_min.
    """
    if quantite < 1:
        raise ValidationError({"quantite": "La quantité d'un mouvement doit être au moins 1."})

    try:
        produit = Produit.objects.select_for_update().get(pk=produit_id)
    except Produit.DoesNotExist as exc:
        raise ValidationError({"produit": "Produit introuvable."}) from exc

    if type_mouvement == Mouvement.Type.SORTIE and quantite > produit.quantite:
        raise ValidationError(
            {
                "quantite": (
                    "RG1 : stock insuffisant. "
                    f"Demandé {quantite}, disponible {produit.quantite}."
                )
            }
        )

    if type_mouvement == Mouvement.Type.ENTREE:
        produit.quantite += quantite
    elif type_mouvement == Mouvement.Type.SORTIE:
        produit.quantite -= quantite

    produit.save(update_fields=["quantite", "updated_at"])

    mouvement = Mouvement(
        produit=produit,
        utilisateur=utilisateur,
        type=type_mouvement,
        quantite=quantite,
        date=date or timezone.now(),
        commentaire=commentaire or "",
    )
    mouvement.save()

    synchroniser_alerte_stock(produit)
    mouvement.refresh_from_db()
    return mouvement
