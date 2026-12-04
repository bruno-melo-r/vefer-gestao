"""Validação de entrada no servidor (RNF02). Textos com < ou > são recusados (XSS)."""
import re
from decimal import Decimal

from rest_framework import serializers

from .models import Cliente, EntradaEstoque, Produto, Venda

SEM_MARCACAO = re.compile(r"[<>]")


def validar_texto(valor):
    if SEM_MARCACAO.search(valor or ""):
        raise serializers.ValidationError("Use apenas letras, números e pontuação comum.")
    return valor


class ProdutoSerializer(serializers.ModelSerializer):
    precisa_repor = serializers.BooleanField(read_only=True)

    class Meta:
        model = Produto
        fields = ["id", "nome", "unidade", "preco_custo", "preco_venda",
                  "estoque_atual", "estoque_minimo", "ativo", "precisa_repor"]
        read_only_fields = ["estoque_atual"]

    def validate_nome(self, valor):
        return validar_texto(valor)


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nome", "telefone", "observacao", "ativo"]

    def validate_nome(self, valor):
        return validar_texto(valor)

    def validate_observacao(self, valor):
        return validar_texto(valor)


class ItemEntradaSerializer(serializers.Serializer):
    produto_id = serializers.IntegerField()
    quantidade = serializers.DecimalField(max_digits=10, decimal_places=3, min_value=Decimal("0.001"))


class NovaVendaSerializer(serializers.Serializer):
    itens = ItemEntradaSerializer(many=True, allow_empty=False)
    forma_pagamento = serializers.ChoiceField(choices=Venda.FORMAS)
    cliente_id = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, dados):
        if dados["forma_pagamento"] == Venda.A_PRAZO and not dados.get("cliente_id"):
            raise serializers.ValidationError({"cliente_id": "Escolha o cliente para vender fiado."})
        return dados


class VendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venda
        fields = ["id", "data_hora", "forma_pagamento", "valor_total",
                  "status_pagamento", "data_quitacao", "cliente"]


class EntradaSerializer(serializers.ModelSerializer):
    class Meta:
        model = EntradaEstoque
        fields = ["id", "produto", "quantidade", "custo_unitario", "data_entrada", "fornecedor"]
        read_only_fields = ["data_entrada"]

    def validate_fornecedor(self, valor):
        return validar_texto(valor)
