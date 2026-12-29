from django.urls import include, path
from rest_framework.routers import DefaultRouter

from alerts.views import AlerteViewSet

router = DefaultRouter()
router.register("", AlerteViewSet, basename="alerte")

urlpatterns = [
    path("", include(router.urls)),
]
