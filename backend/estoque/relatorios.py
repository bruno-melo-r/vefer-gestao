"""RF06: relatório mensal de resultado."""
from decimal import Decimal

from django.db.models import DecimalField, ExpressionWrapper, F, Sum

from .models import ItemVenda


def relatorio_mensal(ano, mes):
    """Faturamento, custo das mercadorias vendidas (CMV) e lucro bruto do mês.

    Usa o preço e o custo gravados em cada item no momento da venda,
    então mudar o preço de um produto depois não altera meses anteriores.
    """
    itens = ItemVenda.objects.filter(venda__data_hora__year=ano, venda__data_hora__month=mes)
    custo_item = ExpressionWrapper(F("quantidade") * F("custo_unitario"),
                                   output_field=DecimalField(max_digits=14, decimal_places=5))
    totais = itens.aggregate(faturamento=Sum("subtotal"), custo=Sum(custo_item))
    faturamento = (totais["faturamento"] or Decimal("0")).quantize(Decimal("0.01"))
    custo = (totais["custo"] or Decimal("0")).quantize(Decimal("0.01"))
    return {
        "ano": ano,
        "mes": mes,
        "faturamento": faturamento,
        "custo_mercadorias": custo,
        "lucro_bruto": faturamento - custo,
        "quantidade_vendas": itens.values("venda").distinct().count(),
    }
