from rest_framework import serializers

from products.models import Categorie, Fournisseur, Produit


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ("id", "nom", "description")


class FournisseurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fournisseur
        fields = ("id", "nom", "email", "telephone", "adresse", "ville")


class ProduitSerializer(serializers.ModelSerializer):
    categorie_detail = CategorieSerializer(source="categorie", read_only=True)
    fournisseur_detail = FournisseurSerializer(source="fournisseur", read_only=True)
    est_sous_seuil = serializers.BooleanField(read_only=True)

    class Meta:
        model = Produit
        fields = (
            "id",
            "nom",
            "reference",
            "description",
            "prix",
            "quantite",
            "seuil_min",
            "categorie",
            "categorie_detail",
            "fournisseur",
            "fournisseur_detail",
            "est_sous_seuil",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_quantite(self, value):
        if value < 0:
            raise serializers.ValidationError("La quantité ne peut pas être négative (RG1).")
        return value

    def validate_prix(self, value):
        if value < 0:
            raise serializers.ValidationError("Le prix ne peut pas être négatif.")
        return value
