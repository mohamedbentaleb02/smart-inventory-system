from rest_framework import serializers

from forecast.models import Prevision


class PrevisionSerializer(serializers.ModelSerializer):
    produit_reference = serializers.CharField(source="produit.reference", read_only=True)
    produit_nom = serializers.CharField(source="produit.nom", read_only=True)

    class Meta:
        model = Prevision
        fields = (
            "id",
            "produit",
            "produit_reference",
            "produit_nom",
            "periode",
            "quantite_prevue",
            "created_at",
        )
        read_only_fields = ("id", "created_at")
