from django.core.validators import MinValueValidator
from django.db import models

from products.models import Produit


class Prevision(models.Model):
    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
        related_name="previsions",
        verbose_name="produit",
    )
    periode = models.DateField(
        "période",
        help_text="Premier jour de la période prévue (mois ou semaine).",
    )
    quantite_prevue = models.PositiveIntegerField(
        "quantité prévue",
        validators=[MinValueValidator(0)],
    )
    created_at = models.DateTimeField("créé le", auto_now_add=True)

    class Meta:
        verbose_name = "prévision"
        verbose_name_plural = "prévisions"
        ordering = ["periode", "produit__nom"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantite_prevue__gte=0),
                name="prevision_quantite_prevue_gte_0",
            ),
            models.UniqueConstraint(
                fields=["produit", "periode"],
                name="unique_prevision_produit_periode",
            ),
        ]

    def __str__(self):
        return f"{self.produit.reference} — {self.periode:%Y-%m} : {self.quantite_prevue}"
