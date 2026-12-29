from django.db import models
from django.utils import timezone

from products.models import Produit


class Alerte(models.Model):
    """
    RG2 : une alerte ACTIVE est créée lorsque produit.quantite <= produit.seuil_min.
    """

    class Statut(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        TRAITEE = "TRAITEE", "Traitée"

    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
        related_name="alertes",
        verbose_name="produit",
    )
    date = models.DateTimeField("date", default=timezone.now, db_index=True)
    statut = models.CharField(
        "statut",
        max_length=10,
        choices=Statut.choices,
        default=Statut.ACTIVE,
    )
    message = models.CharField("message", max_length=255, blank=True)

    class Meta:
        verbose_name = "alerte"
        verbose_name_plural = "alertes"
        ordering = ["-date"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(statut__in=["ACTIVE", "TRAITEE"]),
                name="alerte_statut_valide",
            ),
            models.UniqueConstraint(
                fields=["produit"],
                condition=models.Q(statut="ACTIVE"),
                name="unique_alerte_active_par_produit",
            ),
        ]

    def __str__(self):
        return f"Alerte {self.produit.reference} [{self.statut}]"
