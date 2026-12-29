from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from alerts.models import Alerte
from alerts.serializers import AlerteSerializer
from users.permissions import ReadOnlyOrAdminGestionnaire


class AlerteViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Alerte.objects.select_related("produit").all()
    serializer_class = AlerteSerializer
    permission_classes = [ReadOnlyOrAdminGestionnaire]
    filterset_fields = ("statut", "produit")
    search_fields = ("produit__reference", "produit__nom", "message")
    ordering_fields = ("date",)

    @action(detail=True, methods=["post"], url_path="traiter")
    def traiter(self, request, pk=None):
        alerte = self.get_object()
        alerte.statut = Alerte.Statut.TRAITEE
        alerte.save(update_fields=["statut"])
        return Response(self.get_serializer(alerte).data)
