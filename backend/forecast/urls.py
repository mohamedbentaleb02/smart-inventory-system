from django.urls import include, path
from rest_framework.routers import DefaultRouter

from forecast.views import PrevisionViewSet

router = DefaultRouter()
router.register("", PrevisionViewSet, basename="prevision")

urlpatterns = [
    path("", include(router.urls)),
]
