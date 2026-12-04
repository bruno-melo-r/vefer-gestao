"""Entidades do Vefer Gestão (modelo de dados da etapa de arquitetura)."""
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

POSITIVO = MinValueValidator(Decimal("0.01"))


class Produto(models.Model):
    UNIDADES = [("un", "Unidade"), ("kg", "Quilo"), ("m", "Metro"), ("litro", "Litro"), ("caixa", "Caixa")]

    nome = models.CharField(max_length=100, unique=True)
    unidade = models.CharField(max_length=5, choices=UNIDADES, default="un")
    preco_custo = models.DecimalField(max_digits=10, decimal_places=2, validators=[POSITIVO])
    preco_venda = models.DecimalField(max_digits=10, decimal_places=2, validators=[POSITIVO])
    estoque_atual = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    estoque_minimo = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        constraints = [
            models.CheckConstraint(condition=models.Q(estoque_atual__gte=0), name="estoque_nao_negativo"),
        ]

    @property
    def precisa_repor(self):
        return self.estoque_atual <= self.estoque_minimo

    def __str__(self):
        return self.nome


class Cliente(models.Model):
    """Apenas clientes de venda a prazo (fiado). Sem CPF ou endereço (minimização de dados)."""

    nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20, unique=True)
    observacao = models.CharField(max_length=200, blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Venda(models.Model):
    DINHEIRO, PIX, CARTAO, A_PRAZO = "dinheiro", "pix", "cartao", "a_prazo"
    FORMAS = [(DINHEIRO, "Dinheiro"), (PIX, "Pix"), (CARTAO, "Cartão"), (A_PRAZO, "Fiado")]
    PAGO, EM_ABERTO = "pago", "em_aberto"
    STATUS = [(PAGO, "Pago"), (EM_ABERTO, "Em aberto")]

    data_hora = models.DateTimeField(auto_now_add=True)
    forma_pagamento = models.CharField(max_length=10, choices=FORMAS)
    valor_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status_pagamento = models.CharField(max_length=10, choices=STATUS, default=PAGO)
    data_quitacao = models.DateField(null=True, blank=True)
    cliente = models.ForeignKey(Cliente, null=True, blank=True, on_delete=models.PROTECT, related_name="vendas")
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="vendas")

    class Meta:
        ordering = ["-data_hora"]

    def __str__(self):
        return f"Venda {self.pk} - R$ {self.valor_total}"


class ItemVenda(models.Model):
    """Guarda preço e custo do momento da venda para o lucro não mudar depois."""

    venda = models.ForeignKey(Venda, on_delete=models.CASCADE, related_name="itens")
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name="itens_vendidos")
    quantidade = models.DecimalField(max_digits=10, decimal_places=3, validators=[POSITIVO])
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    custo_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["venda", "produto"], name="produto_unico_por_venda")]


class EntradaEstoque(models.Model):
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name="entradas")
    quantidade = models.DecimalField(max_digits=10, decimal_places=3, validators=[POSITIVO])
    custo_unitario = models.DecimalField(max_digits=10, decimal_places=2, validators=[POSITIVO])
    data_entrada = models.DateField(auto_now_add=True)
    fornecedor = models.CharField(max_length=100, blank=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="entradas")

    class Meta:
        ordering = ["-data_entrada"]
