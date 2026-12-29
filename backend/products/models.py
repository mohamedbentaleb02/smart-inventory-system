from django.core.validators import MinValueValidator
from django.db import models


class Categorie(models.Model):
    nom = models.CharField("nom", max_length=120, unique=True)
    description = models.TextField("description", blank=True)

    class Meta:
        verbose_name = "catégorie"
        verbose_name_plural = "catégories"
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class Fournisseur(models.Model):
    nom = models.CharField("nom", max_length=180)
    email = models.EmailField("email", blank=True)
    telephone = models.CharField("téléphone", max_length=30, blank=True)
    adresse = models.CharField("adresse", max_length=255, blank=True)
    ville = models.CharField("ville", max_length=100, blank=True)

    class Meta:
        verbose_name = "fournisseur"
        verbose_name_plural = "fournisseurs"
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class Produit(models.Model):
    """
    RG1 : quantite >= 0 (CheckConstraint).
    RG5 : reference unique et indexée.
    RG2 : une alerte est déclenchée lorsque quantite <= seuil_min.
    """

    nom = models.CharField("nom", max_length=180)
    reference = models.CharField(
        "référence",
        max_length=64,
        unique=True,
        db_index=True,
    )
    description = models.TextField("description", blank=True)
    prix = models.DecimalField(
        "prix unitaire",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    quantite = models.PositiveIntegerField("quantité en stock", default=0)
    seuil_min = models.PositiveIntegerField("seuil minimum", default=0)
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.PROTECT,
        related_name="produits",
        verbose_name="catégorie",
    )
    fournisseur = models.ForeignKey(
        Fournisseur,
        on_delete=models.PROTECT,
        related_name="produits",
        verbose_name="fournisseur",
    )
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("mis à jour le", auto_now=True)

    class Meta:
        verbose_name = "produit"
        verbose_name_plural = "produits"
        ordering = ["nom"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantite__gte=0),
                name="produit_quantite_gte_0",
            ),
            models.CheckConstraint(
                condition=models.Q(prix__gte=0),
                name="produit_prix_gte_0",
            ),
            models.CheckConstraint(
                condition=models.Q(seuil_min__gte=0),
                name="produit_seuil_min_gte_0",
            ),
        ]
        indexes = [
            models.Index(fields=["reference"], name="produit_reference_idx"),
        ]

    def __str__(self):
        return f"{self.reference} — {self.nom}"

    @property
    def est_sous_seuil(self):
        return self.quantite <= self.seuil_min
