from django.urls import include, path
from rest_framework.routers import DefaultRouter

from stock.views import CommandeViewSet, MouvementViewSet

router = DefaultRouter()
router.register("movements", MouvementViewSet, basename="movement")
router.register("orders", CommandeViewSet, basename="order")

urlpatterns = [
    path("", include(router.urls)),
]
