"""Testes da infraestrutura de produção: health check, interface e preparação do ambiente."""
import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APIClient

from estoque.models import Produto, Venda


@pytest.mark.django_db
def test_health_check_publico_confere_banco():
    resposta = APIClient().get("/api/health/")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok", "banco": "ok"}


@pytest.mark.django_db
def test_rota_da_interface_entrega_index(settings, tmp_path):
    (tmp_path / "index.html").write_text("<app-root></app-root>")
    settings.FRONTEND_DIST = tmp_path
    resposta = APIClient().get("/nova-venda")
    assert resposta.status_code == 200
    assert b"<app-root>" in b"".join(resposta.streaming_content)


@pytest.mark.django_db
def test_preparar_ambiente_cria_socio_e_dados_sem_duplicar(monkeypatch):
    monkeypatch.setenv("SOCIO_USUARIO", "socio_teste")
    monkeypatch.setenv("SOCIO_SENHA", "Senha-Ficticia-2026")
    monkeypatch.setenv("DADOS_DEMO", "True")
    call_command("preparar_ambiente")
    call_command("preparar_ambiente")  # segundo deploy não duplica nem apaga
    usuario = get_user_model().objects.get(username="socio_teste")
    assert usuario.check_password("Senha-Ficticia-2026")
    assert Produto.objects.count() == 6
    assert Venda.objects.count() == 7
