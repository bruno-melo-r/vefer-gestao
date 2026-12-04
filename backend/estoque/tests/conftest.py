from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from estoque.models import Cliente, Produto


@pytest.fixture(autouse=True)
def sem_redirecionamento_https(settings):
    """Nos testes locais não há HTTPS; em produção o redirecionamento continua ativo."""
    settings.SECURE_SSL_REDIRECT = False


@pytest.fixture
def usuario(db):
    return get_user_model().objects.create_user("socio_teste", password="Senha-Ficticia-2026")


@pytest.fixture
def api(usuario):
    cliente = APIClient()
    cliente.force_authenticate(usuario)
    return cliente


@pytest.fixture
def disco(db):
    return Produto.objects.create(nome='Disco de corte 7"', unidade="un", preco_custo=Decimal("4.00"),
                                  preco_venda=Decimal("6.50"), estoque_atual=8, estoque_minimo=10)


@pytest.fixture
def eletrodo(db):
    return Produto.objects.create(nome="Eletrodo 2,5 mm", unidade="kg", preco_custo=Decimal("20.00"),
                                  preco_venda=Decimal("32.00"), estoque_atual=4, estoque_minimo=5)


@pytest.fixture
def serralheria(db):
    return Cliente.objects.create(nome="Serralheria Modelo", telefone="(00) 00000-0000")
