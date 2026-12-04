"""Regras de negócio do MVP. As telas e a API nunca calculam nada: só chamam estas funções."""
from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import EntradaEstoque, ItemVenda, Produto, Venda


class RegraDeNegocioError(Exception):
    """Erro com mensagem clara para o usuário (ex.: saldo insuficiente)."""


@transaction.atomic
def registrar_venda(usuario, itens, forma_pagamento, cliente=None):
    """RF03/RF05: grava a venda e dá baixa no estoque na mesma transação.

    itens: lista de dicts {"produto_id": int, "quantidade": Decimal}
    Se qualquer validação falhar, nada é gravado.
    """
    if not itens:
        raise RegraDeNegocioError("A venda precisa ter pelo menos um produto.")
    if forma_pagamento == Venda.A_PRAZO and cliente is None:
        raise RegraDeNegocioError("Escolha o cliente para vender fiado.")

    ids = [i["produto_id"] for i in itens]
    if len(ids) != len(set(ids)):
        raise RegraDeNegocioError("O mesmo produto aparece duas vezes. Some as quantidades em um único item.")

    # select_for_update evita que duas vendas simultâneas usem o mesmo saldo
    produtos = {p.id: p for p in Produto.objects.select_for_update().filter(id__in=ids, ativo=True)}

    venda = Venda.objects.create(
        usuario=usuario,
        forma_pagamento=forma_pagamento,
        cliente=cliente if forma_pagamento == Venda.A_PRAZO else None,
        status_pagamento=Venda.EM_ABERTO if forma_pagamento == Venda.A_PRAZO else Venda.PAGO,
    )

    total = Decimal("0")
    for item in itens:
        produto = produtos.get(item["produto_id"])
        if produto is None:
            raise RegraDeNegocioError("Produto não encontrado ou desativado.")
        quantidade = Decimal(item["quantidade"])
        if quantidade <= 0:
            raise RegraDeNegocioError(f"Informe uma quantidade maior que zero para {produto.nome}.")
        if quantidade > produto.estoque_atual:
            raise RegraDeNegocioError(
                f"Saldo insuficiente: há {produto.estoque_atual.normalize():f} {produto.unidade} de {produto.nome}."
            )
        subtotal = (quantidade * produto.preco_venda).quantize(Decimal("0.01"))
        ItemVenda.objects.create(
            venda=venda,
            produto=produto,
            quantidade=quantidade,
            preco_unitario=produto.preco_venda,
            custo_unitario=produto.preco_custo,
            subtotal=subtotal,
        )
        Produto.objects.filter(pk=produto.pk).update(estoque_atual=F("estoque_atual") - quantidade)
        total += subtotal

    venda.valor_total = total
    venda.save(update_fields=["valor_total"])

    alertas = [p.nome for p in Produto.objects.filter(id__in=ids) if p.precisa_repor]
    return venda, alertas


@transaction.atomic
def registrar_entrada(usuario, produto, quantidade, custo_unitario, fornecedor=""):
    """RF02: soma a quantidade ao estoque e atualiza o custo do produto."""
    quantidade, custo_unitario = Decimal(quantidade), Decimal(custo_unitario)
    if quantidade <= 0 or custo_unitario <= 0:
        raise RegraDeNegocioError("Quantidade e custo devem ser maiores que zero.")
    entrada = EntradaEstoque.objects.create(
        produto=produto, quantidade=quantidade, custo_unitario=custo_unitario,
        fornecedor=fornecedor, usuario=usuario,
    )
    Produto.objects.filter(pk=produto.pk).update(
        estoque_atual=F("estoque_atual") + quantidade, preco_custo=custo_unitario
    )
    return entrada


def produtos_a_repor():
    """RF04: produtos ativos com estoque no mínimo ou abaixo dele."""
    return Produto.objects.filter(ativo=True, estoque_atual__lte=F("estoque_minimo"))


def quitar_venda(venda):
    """RF05: marca uma venda fiado como paga."""
    if venda.status_pagamento != Venda.EM_ABERTO:
        raise RegraDeNegocioError("Esta venda já está paga.")
    venda.status_pagamento = Venda.PAGO
    venda.data_quitacao = timezone.localdate()
    venda.save(update_fields=["status_pagamento", "data_quitacao"])
    return venda
