from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("users.urls")),
    path("api/products/", include("products.urls")),
    path("api/stock/", include("stock.urls")),
    path("api/alerts/", include("alerts.urls")),
    path("api/forecast/", include("forecast.urls")),
]
