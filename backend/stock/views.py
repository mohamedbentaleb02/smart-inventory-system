from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from stock.models import Commande, Mouvement
from stock.serializers import CommandeSerializer, MouvementSerializer
from stock.services import creer_mouvement_atomique
from users.permissions import IsAdminOrGestionnaire


class MouvementViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Mouvement.objects.select_related("produit", "utilisateur").all()
    serializer_class = MouvementSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ("type", "produit", "utilisateur")
    search_fields = ("produit__reference", "produit__nom", "commentaire")
    ordering_fields = ("date", "quantite")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mouvement = creer_mouvement_atomique(
            produit_id=serializer.validated_data["produit"].id,
            utilisateur=request.user,
            type_mouvement=serializer.validated_data["type"],
            quantite=serializer.validated_data["quantite"],
            commentaire=serializer.validated_data.get("commentaire", ""),
        )
        output = self.get_serializer(mouvement)
        return Response(output.data, status=status.HTTP_201_CREATED)


class CommandeViewSet(viewsets.ModelViewSet):
    queryset = Commande.objects.select_related("produit", "fournisseur").all()
    serializer_class = CommandeSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ("statut", "produit", "fournisseur")
    search_fields = ("produit__reference", "fournisseur__nom")
    ordering_fields = ("date", "quantite")

    def get_permissions(self):
        if self.action == "validate":
            return [IsAdminOrGestionnaire()]
        return [IsAuthenticated()]

    @action(detail=True, methods=["post"], url_path="validate")
    def validate(self, request, pk=None):
        """RG4 : la validation d'une commande est réservée au GESTIONNAIRE (et ADMIN)."""
        commande = self.get_object()
        if commande.statut == Commande.Statut.VALIDEE:
            return Response(
                {"detail": "Cette commande est déjà validée."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if commande.statut in {Commande.Statut.LIVREE, Commande.Statut.ANNULEE}:
            return Response(
                {"detail": "Impossible de valider une commande livrée ou annulée."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        commande.statut = Commande.Statut.VALIDEE
        commande.save(update_fields=["statut"])
        return Response(self.get_serializer(commande).data)
