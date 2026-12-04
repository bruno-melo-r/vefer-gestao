"""Testes do relatório mensal de lucro (RF06)."""
from decimal import Decimal

import pytest
from django.utils import timezone

from estoque import relatorios, services
from estoque.models import Venda


@pytest.mark.django_db
def test_lucro_bruto_do_mes(usuario, disco, eletrodo):
    services.registrar_venda(usuario, [{"produto_id": disco.id, "quantidade": 4},
                                       {"produto_id": eletrodo.id, "quantidade": 1}], Venda.DINHEIRO)
    hoje = timezone.localdate()
    r = relatorios.relatorio_mensal(hoje.year, hoje.month)
    # faturamento 4 x 6,50 + 1 x 32,00 = 58,00 | custo 4 x 4,00 + 1 x 20,00 = 36,00
    assert r["faturamento"] == Decimal("58.00")
    assert r["custo_mercadorias"] == Decimal("36.00")
    assert r["lucro_bruto"] == Decimal("22.00")
    assert r["quantidade_vendas"] == 1


@pytest.mark.django_db
def test_mudar_preco_depois_nao_altera_lucro_ja_apurado(usuario, disco):
    services.registrar_venda(usuario, [{"produto_id": disco.id, "quantidade": 2}], Venda.PIX)
    disco.preco_venda = Decimal("99.00"); disco.preco_custo = Decimal("50.00"); disco.save()
    hoje = timezone.localdate()
    r = relatorios.relatorio_mensal(hoje.year, hoje.month)
    assert r["faturamento"] == Decimal("13.00")
    assert r["lucro_bruto"] == Decimal("5.00")


@pytest.mark.django_db
def test_api_relatorio_valida_mes(api):
    assert api.get("/api/relatorios/mensal/", {"ano": 2026, "mes": 13}).status_code == 400
    assert api.get("/api/relatorios/mensal/", {"ano": 2026, "mes": 11}).status_code == 200
