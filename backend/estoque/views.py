"""Camada de controle: recebe a requisição, valida e chama os serviços."""
from django.db.models import Sum
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from . import relatorios, services
from .models import Cliente, Produto, Venda
from .serializers import (ClienteSerializer, EntradaSerializer, NovaVendaSerializer,
                          ProdutoSerializer, VendaSerializer)


class ProdutoViewSet(viewsets.ModelViewSet):
    """RF01. Produtos não são excluídos, apenas desativados."""

    serializer_class = ProdutoSerializer
    http_method_names = ["get", "post", "patch"]

    def get_queryset(self):
        qs = Produto.objects.all()
        busca = self.request.query_params.get("busca")
        if busca:
            qs = qs.filter(nome__icontains=busca)  # ORM gera consulta parametrizada
        return qs

    @action(detail=False)
    def repor(self, request):
        return Response(ProdutoSerializer(services.produtos_a_repor(), many=True).data)


class ClienteViewSet(viewsets.ModelViewSet):
    serializer_class = ClienteSerializer
    queryset = Cliente.objects.all()
    http_method_names = ["get", "post", "patch"]

    @action(detail=False)
    def fiado(self, request):
        """RF05: total em aberto por cliente."""
        dados = (Venda.objects.filter(status_pagamento=Venda.EM_ABERTO)
                 .values("cliente__id", "cliente__nome")
                 .annotate(total=Sum("valor_total")).order_by("cliente__nome"))
        return Response(list(dados))


@api_view(["POST"])
def nova_venda(request):
    """RF03/RF05: POST /api/vendas/"""
    entrada = NovaVendaSerializer(data=request.data)
    entrada.is_valid(raise_exception=True)
    dados = entrada.validated_data
    cliente = None
    if dados.get("cliente_id"):
        cliente = get_object_or_404(Cliente, pk=dados["cliente_id"], ativo=True)
    try:
        venda, alertas = services.registrar_venda(
            request.user, dados["itens"], dados["forma_pagamento"], cliente
        )
    except services.RegraDeNegocioError as erro:
        return Response({"detail": str(erro)}, status=status.HTTP_400_BAD_REQUEST)
    return Response({"venda": VendaSerializer(venda).data, "repor": alertas}, status=status.HTTP_201_CREATED)


@api_view(["POST"])
def quitar(request, pk):
    venda = get_object_or_404(Venda, pk=pk)
    try:
        services.quitar_venda(venda)
    except services.RegraDeNegocioError as erro:
        return Response({"detail": str(erro)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(VendaSerializer(venda).data)


@api_view(["POST"])
def nova_entrada(request):
    """RF02: POST /api/entradas/"""
    entrada = EntradaSerializer(data=request.data)
    entrada.is_valid(raise_exception=True)
    d = entrada.validated_data
    try:
        obj = services.registrar_entrada(request.user, d["produto"], d["quantidade"],
                                         d["custo_unitario"], d.get("fornecedor", ""))
    except services.RegraDeNegocioError as erro:
        return Response({"detail": str(erro)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(EntradaSerializer(obj).data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def relatorio_mensal(request):
    """RF06: GET /api/relatorios/mensal/?ano=2026&mes=11 (padrão: mês atual)"""
    hoje = timezone.localdate()
    try:
        ano = int(request.query_params.get("ano", hoje.year))
        mes = int(request.query_params.get("mes", hoje.month))
        if not 1 <= mes <= 12:
            raise ValueError
    except ValueError:
        return Response({"detail": "Informe um mês entre 1 e 12 e um ano válido."},
                        status=status.HTTP_400_BAD_REQUEST)
    return Response(relatorios.relatorio_mensal(ano, mes))
