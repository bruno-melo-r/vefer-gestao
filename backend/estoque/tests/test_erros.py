"""Testes do tratamento centralizado de erros (RNF02)."""
import pytest

from estoque import services
from estoque.excecoes import MENSAGEM_GENERICA


@pytest.mark.django_db
def test_regra_de_negocio_vira_400_com_mensagem_clara(api, disco):
    resposta = api.post("/api/vendas/", {"itens": [{"produto_id": disco.id, "quantidade": "15"}],
                                         "forma_pagamento": "pix"}, format="json")
    assert resposta.status_code == 400
    assert "Saldo insuficiente" in resposta.data["detail"]


@pytest.mark.django_db
def test_erro_inesperado_nao_expoe_detalhes_tecnicos(api, disco, monkeypatch):
    def falha(*args, **kwargs):
        raise RuntimeError("SELECT * FROM estoque_produto -- detalhe interno")

    monkeypatch.setattr(services, "registrar_venda", falha)
    resposta = api.post("/api/vendas/", {"itens": [{"produto_id": disco.id, "quantidade": "1"}],
                                         "forma_pagamento": "pix"}, format="json")
    assert resposta.status_code == 500
    assert resposta.data == {"detail": MENSAGEM_GENERICA}
    assert "SELECT" not in str(resposta.content)


@pytest.mark.django_db
def test_quitar_venda_ja_paga_retorna_400(api, usuario, disco):
    venda, _ = services.registrar_venda(usuario, [{"produto_id": disco.id, "quantidade": 1}], "pix")
    resposta = api.post(f"/api/vendas/{venda.id}/quitar/")
    assert resposta.status_code == 400
    assert resposta.data["detail"] == "Esta venda já está paga."
