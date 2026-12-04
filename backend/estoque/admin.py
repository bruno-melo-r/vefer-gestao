from django.contrib import admin

from .models import Cliente, EntradaEstoque, ItemVenda, Produto, Venda


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ["nome", "unidade", "preco_venda", "estoque_atual", "estoque_minimo", "ativo"]
    search_fields = ["nome"]
    readonly_fields = ["estoque_atual"]


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ["nome", "telefone", "ativo"]
    search_fields = ["nome"]


class ItemVendaInline(admin.TabularInline):
    model = ItemVenda
    extra = 0
    readonly_fields = ["produto", "quantidade", "preco_unitario", "custo_unitario", "subtotal"]


@admin.register(Venda)
class VendaAdmin(admin.ModelAdmin):
    list_display = ["id", "data_hora", "forma_pagamento", "valor_total", "status_pagamento", "cliente"]
    list_filter = ["forma_pagamento", "status_pagamento"]
    inlines = [ItemVendaInline]


@admin.register(EntradaEstoque)
class EntradaEstoqueAdmin(admin.ModelAdmin):
    list_display = ["produto", "quantidade", "custo_unitario", "data_entrada", "fornecedor"]
