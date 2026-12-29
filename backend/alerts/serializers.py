from rest_framework import serializers

from alerts.models import Alerte


class AlerteSerializer(serializers.ModelSerializer):
    produit_reference = serializers.CharField(source="produit.reference", read_only=True)
    produit_nom = serializers.CharField(source="produit.nom", read_only=True)
    quantite = serializers.IntegerField(source="produit.quantite", read_only=True)
    seuil_min = serializers.IntegerField(source="produit.seuil_min", read_only=True)

    class Meta:
        model = Alerte
        fields = (
            "id",
            "produit",
            "produit_reference",
            "produit_nom",
            "quantite",
            "seuil_min",
            "date",
            "statut",
            "message",
        )
        read_only_fields = ("id", "date")
