"""Testes das regras de venda, estoque e fiado (RF02 a RF05)."""
from decimal import Decimal

import pytest

from estoque import services
from estoque.models import Produto, Venda


@pytest.mark.django_db
def test_venda_calcula_total_e_da_baixa_no_estoque(usuario, disco, eletrodo):
    venda, _ = services.registrar_venda(
        usuario, [{"produto_id": disco.id, "quantidade": 4}, {"produto_id": eletrodo.id, "quantidade": 1}],
        Venda.DINHEIRO,
    )
    disco.refresh_from_db(); eletrodo.refresh_from_db()
    assert venda.valor_total == Decimal("58.00")
    assert disco.estoque_atual == 4
    assert eletrodo.estoque_atual == 3
    assert venda.status_pagamento == Venda.PAGO


@pytest.mark.django_db
def test_venda_acima_do_saldo_e_bloqueada_sem_gravar_nada(usuario, disco):
    with pytest.raises(services.RegraDeNegocioError, match="Saldo insuficiente"):
        services.registrar_venda(usuario, [{"produto_id": disco.id, "quantidade": 15}], Venda.PIX)
    disco.refresh_from_db()
    assert disco.estoque_atual == 8
    assert Venda.objects.count() == 0


@pytest.mark.django_db
def test_fiado_sem_cliente_e_bloqueado(usuario, disco):
    with pytest.raises(services.RegraDeNegocioError, match="Escolha o cliente"):
        services.registrar_venda(usuario, [{"produto_id": disco.id, "quantidade": 1}], Venda.A_PRAZO)


@pytest.mark.django_db
def test_fiado_fica_em_aberto_e_pode_ser_quitado(usuario, disco, serralheria):
    venda, _ = services.registrar_venda(
        usuario, [{"produto_id": disco.id, "quantidade": 2}], Venda.A_PRAZO, serralheria)
    assert venda.status_pagamento == Venda.EM_ABERTO
    services.quitar_venda(venda)
    assert venda.status_pagamento == Venda.PAGO
    assert venda.data_quitacao is not None


@pytest.mark.django_db
def test_venda_gera_alerta_de_reposicao(usuario, eletrodo):
    _, alertas = services.registrar_venda(usuario, [{"produto_id": eletrodo.id, "quantidade": 1}], Venda.PIX)
    assert alertas == ["Eletrodo 2,5 mm"]
    assert eletrodo in services.produtos_a_repor()


@pytest.mark.django_db
def test_entrada_soma_estoque_e_tira_produto_da_reposicao(usuario, disco):
    services.registrar_entrada(usuario, disco, 20, Decimal("4.20"))
    disco.refresh_from_db()
    assert disco.estoque_atual == 28
    assert disco.preco_custo == Decimal("4.20")
    assert disco not in services.produtos_a_repor()


@pytest.mark.django_db
def test_api_exige_login(disco):
    from rest_framework.test import APIClient
    resposta = APIClient().post("/api/vendas/", {"itens": [], "forma_pagamento": "pix"}, format="json")
    assert resposta.status_code == 401


@pytest.mark.django_db
def test_api_registra_venda(api, disco, eletrodo):
    resposta = api.post("/api/vendas/", {
        "itens": [{"produto_id": disco.id, "quantidade": "4"}, {"produto_id": eletrodo.id, "quantidade": "1"}],
        "forma_pagamento": "dinheiro"}, format="json")
    assert resposta.status_code == 201
    assert resposta.data["venda"]["valor_total"] == "58.00"
    assert set(resposta.data["repor"]) == {'Disco de corte 7"', "Eletrodo 2,5 mm"}


@pytest.mark.django_db
def test_api_recusa_script_no_nome_do_cliente(api):
    resposta = api.post("/api/clientes/", {"nome": "<script>alert(1)</script>", "telefone": "(00) 1"},
                        format="json")
    assert resposta.status_code == 400


@pytest.mark.django_db
def test_busca_com_texto_de_injecao_e_tratada_como_dado(api, disco):
    resposta = api.get("/api/produtos/", {"busca": "' OR 1=1 --"})
    assert resposta.status_code == 200
    assert resposta.data == []
    assert Produto.objects.count() == 1
