from django.urls import include, path
from rest_framework.routers import DefaultRouter

from products.views import CategorieViewSet, FournisseurViewSet, ProduitViewSet

router = DefaultRouter()
router.register("categories", CategorieViewSet, basename="categorie")
router.register("suppliers", FournisseurViewSet, basename="fournisseur")
router.register("", ProduitViewSet, basename="produit")

urlpatterns = [
    path("", include(router.urls)),
]
