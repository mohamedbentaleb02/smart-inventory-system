from rest_framework import serializers

from stock.models import Commande, Mouvement


class MouvementSerializer(serializers.ModelSerializer):
    produit_reference = serializers.CharField(source="produit.reference", read_only=True)
    utilisateur_email = serializers.EmailField(source="utilisateur.email", read_only=True)

    class Meta:
        model = Mouvement
        fields = (
            "id",
            "produit",
            "produit_reference",
            "utilisateur",
            "utilisateur_email",
            "type",
            "quantite",
            "date",
            "commentaire",
        )
        read_only_fields = ("id", "utilisateur", "date")

    def validate_quantite(self, value):
        if value < 1:
            raise serializers.ValidationError("La quantité d'un mouvement doit être au moins 1.")
        return value


class CommandeSerializer(serializers.ModelSerializer):
    produit_reference = serializers.CharField(source="produit.reference", read_only=True)
    fournisseur_nom = serializers.CharField(source="fournisseur.nom", read_only=True)

    class Meta:
        model = Commande
        fields = (
            "id",
            "produit",
            "produit_reference",
            "fournisseur",
            "fournisseur_nom",
            "quantite",
            "date",
            "statut",
        )
        read_only_fields = ("id", "date", "statut")
