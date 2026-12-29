from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from products.models import Fournisseur, Produit


class Mouvement(models.Model):
    """
    RG3 : chaque mouvement est tracé (produit, utilisateur, date, type, quantité).
    La mise à jour du stock est faite par stock.services.creer_mouvement_atomique.
    """

    class Type(models.TextChoices):
        ENTREE = "ENTREE", "Entrée"
        SORTIE = "SORTIE", "Sortie"
        TRANSFERT = "TRANSFERT", "Transfert"

    produit = models.ForeignKey(
        Produit,
        on_delete=models.PROTECT,
        related_name="mouvements",
        verbose_name="produit",
    )
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="mouvements",
        verbose_name="utilisateur",
    )
    type = models.CharField("type", max_length=12, choices=Type.choices)
    quantite = models.PositiveIntegerField(
        "quantité",
        validators=[MinValueValidator(1)],
    )
    date = models.DateTimeField("date", default=timezone.now, db_index=True)
    commentaire = models.CharField("commentaire", max_length=255, blank=True)

    class Meta:
        verbose_name = "mouvement"
        verbose_name_plural = "mouvements"
        ordering = ["-date"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantite__gte=1),
                name="mouvement_quantite_gte_1",
            ),
            models.CheckConstraint(
                condition=models.Q(type__in=["ENTREE", "SORTIE", "TRANSFERT"]),
                name="mouvement_type_valide",
            ),
        ]
        indexes = [
            models.Index(fields=["date"], name="mouvement_date_idx"),
        ]

    def __str__(self):
        return f"{self.type} {self.quantite} × {self.produit.reference} ({self.date:%Y-%m-%d})"

    def clean(self):
        if self.quantite is not None and self.quantite < 1:
            raise ValidationError({"quantite": "La quantité d'un mouvement doit être au moins 1."})


class Commande(models.Model):
    class Statut(models.TextChoices):
        BROUILLON = "BROUILLON", "Brouillon"
        EN_ATTENTE = "EN_ATTENTE", "En attente"
        VALIDEE = "VALIDEE", "Validée"
        LIVREE = "LIVREE", "Livrée"
        ANNULEE = "ANNULEE", "Annulée"

    produit = models.ForeignKey(
        Produit,
        on_delete=models.PROTECT,
        related_name="commandes",
        verbose_name="produit",
    )
    fournisseur = models.ForeignKey(
        Fournisseur,
        on_delete=models.PROTECT,
        related_name="commandes",
        verbose_name="fournisseur",
    )
    quantite = models.PositiveIntegerField(
        "quantité",
        validators=[MinValueValidator(1)],
    )
    date = models.DateTimeField("date", default=timezone.now, db_index=True)
    statut = models.CharField(
        "statut",
        max_length=20,
        choices=Statut.choices,
        default=Statut.EN_ATTENTE,
    )

    class Meta:
        verbose_name = "commande"
        verbose_name_plural = "commandes"
        ordering = ["-date"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantite__gte=1),
                name="commande_quantite_gte_1",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    statut__in=["BROUILLON", "EN_ATTENTE", "VALIDEE", "LIVREE", "ANNULEE"]
                ),
                name="commande_statut_valide",
            ),
        ]

    def __str__(self):
        return f"Commande {self.produit.reference} × {self.quantite} [{self.statut}]"
