"""Testes de integração: requisição HTTP -> API -> serviço -> banco de dados."""
from decimal import Decimal

import pytest

from estoque.models import Produto, Venda


@pytest.mark.django_db
def test_cadastra_e_busca_produto(api):
    resposta = api.post("/api/produtos/", {"nome": "Zarcão 900 ml", "unidade": "un", "preco_custo": "9.00",
                                           "preco_venda": "15.00", "estoque_minimo": "4"}, format="json")
    assert resposta.status_code == 201
    assert resposta.data["estoque_atual"] == "0.000"  # estoque só muda por entrada ou venda
    busca = api.get("/api/produtos/", {"busca": "zarc"})
    assert [p["nome"] for p in busca.data] == ["Zarcão 900 ml"]


@pytest.mark.django_db
def test_recusa_produto_com_nome_repetido(api, disco):
    resposta = api.post("/api/produtos/", {"nome": disco.nome, "unidade": "un", "preco_custo": "1.00",
                                           "preco_venda": "2.00"}, format="json")
    assert resposta.status_code == 400


@pytest.mark.django_db
def test_entrada_pela_api_atualiza_estoque(api, disco):
    resposta = api.post("/api/entradas/", {"produto": disco.id, "quantidade": "10", "custo_unitario": "4.10",
                                           "fornecedor": "Fornecedor Exemplo"}, format="json")
    assert resposta.status_code == 201
    disco.refresh_from_db()
    assert disco.estoque_atual == 18


@pytest.mark.django_db
def test_lista_produtos_a_repor(api, disco, eletrodo):
    Produto.objects.create(nome="Arame recozido 18", unidade="kg", preco_custo="12.00",
                           preco_venda="19.90", estoque_atual=25, estoque_minimo=5)
    resposta = api.get("/api/produtos/repor/")
    assert resposta.status_code == 200
    assert {p["nome"] for p in resposta.data} == {'Disco de corte 7"', "Eletrodo 2,5 mm"}


@pytest.mark.django_db
def test_fluxo_completo_do_fiado(api, disco, serralheria):
    venda = api.post("/api/vendas/", {"itens": [{"produto_id": disco.id, "quantidade": "2"}],
                                      "forma_pagamento": "a_prazo", "cliente_id": serralheria.id}, format="json")
    assert venda.status_code == 201
    fiado = api.get("/api/clientes/fiado/")
    assert fiado.data[0]["cliente__nome"] == "Serralheria Modelo"
    assert Decimal(str(fiado.data[0]["total"])) == Decimal("13.00")
    quitada = api.post(f"/api/vendas/{venda.data['venda']['id']}/quitar/")
    assert quitada.status_code == 200
    assert Venda.objects.get().status_pagamento == Venda.PAGO
    assert api.get("/api/clientes/fiado/").data == []


@pytest.mark.django_db
def test_api_recusa_fiado_sem_cliente(api, disco):
    resposta = api.post("/api/vendas/", {"itens": [{"produto_id": disco.id, "quantidade": "1"}],
                                         "forma_pagamento": "a_prazo"}, format="json")
    assert resposta.status_code == 400
    assert "cliente" in str(resposta.data).lower()
