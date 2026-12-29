from rest_framework import viewsets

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
