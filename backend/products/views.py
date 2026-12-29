from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from products.models import Categorie, Fournisseur, Produit
from products.serializers import CategorieSerializer, FournisseurSerializer, ProduitSerializer
from products.services import importer_produits_csv
from users.permissions import IsAdminOrGestionnaire, ReadOnlyOrAdminGestionnaire


class CategorieViewSet(viewsets.ModelViewSet):
    queryset = Categorie.objects.all()
    serializer_class = CategorieSerializer
    permission_classes = [ReadOnlyOrAdminGestionnaire]
    search_fields = ("nom", "description")


class FournisseurViewSet(viewsets.ModelViewSet):
    queryset = Fournisseur.objects.all()
    serializer_class = FournisseurSerializer
    permission_classes = [ReadOnlyOrAdminGestionnaire]
    search_fields = ("nom", "email", "ville")


class ProduitViewSet(viewsets.ModelViewSet):
    queryset = Produit.objects.select_related("categorie", "fournisseur").all()
    serializer_class = ProduitSerializer
    permission_classes = [ReadOnlyOrAdminGestionnaire]
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    filterset_fields = ("categorie", "fournisseur")
    search_fields = ("nom", "reference", "description")
    ordering_fields = ("nom", "reference", "prix", "quantite", "seuil_min")

    def get_permissions(self):
        if self.action == "import_csv":
            return [IsAdminOrGestionnaire()]
        return super().get_permissions()

    @action(
        detail=False,
        methods=["post"],
        url_path="import-csv",
        parser_classes=[MultiPartParser, FormParser],
    )
    def import_csv(self, request):
        result = importer_produits_csv(request.FILES.get("file"))
        return Response(result, status=status.HTTP_200_OK)
