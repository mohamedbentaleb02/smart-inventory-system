from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from forecast.ml.pipeline import generer_recommandations
from forecast.models import Prevision
from forecast.serializers import PrevisionSerializer
from users.permissions import ReadOnlyOrAdminGestionnaire


class PrevisionViewSet(viewsets.ModelViewSet):
    queryset = Prevision.objects.select_related("produit").all()
    serializer_class = PrevisionSerializer
    permission_classes = [ReadOnlyOrAdminGestionnaire]
    filterset_fields = ("produit", "periode")
    search_fields = ("produit__reference", "produit__nom")
    ordering_fields = ("periode", "quantite_prevue")

    @action(detail=False, methods=["get"], url_path="recommendations")
    def recommendations(self, request):
        frequence = request.query_params.get("frequence", "W")
        if frequence not in {"W", "M"}:
            return Response(
                {"detail": "Le paramètre frequence doit être W (semaine) ou M (mois)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        resultats = generer_recommandations(frequence=frequence, persister=True)
        return Response(
            {
                "count": len(resultats),
                "frequence": frequence,
                "rg7": "quantite_recommandee = max(0, demande_prevue + stock_securite - stock_actuel)",
                "results": resultats,
            }
        )
