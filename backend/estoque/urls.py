from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("produtos", views.ProdutoViewSet, basename="produto")
router.register("clientes", views.ClienteViewSet, basename="cliente")

urlpatterns = [
    path("vendas/", views.nova_venda, name="nova-venda"),
    path("vendas/<int:pk>/quitar/", views.quitar, name="quitar-venda"),
    path("entradas/", views.nova_entrada, name="nova-entrada"),
    path("relatorios/mensal/", views.relatorio_mensal, name="relatorio-mensal"),
] + router.urls
