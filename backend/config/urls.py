from django.contrib import admin
from django.urls import include, path, re_path
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views


class LoginView(TokenObtainPairView):
    """Login com limite de 5 tentativas por minuto (RNF01)."""

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/login/", LoginView.as_view(), name="login"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("api/health/", views.health, name="health"),
    path("api/", include("estoque.urls")),
    # Qualquer outra rota é da interface Angular
    re_path(r"^(?!api/|admin/|static/).*$", views.spa, name="spa"),
]
