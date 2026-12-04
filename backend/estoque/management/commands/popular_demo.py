"""Cria dados FICTÍCIOS para demonstração e testes de usabilidade.

Uso: python manage.py popular_demo
Nunca use em produção: apaga produtos, clientes e vendas existentes.
"""
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from estoque import services
from estoque.models import Cliente, EntradaEstoque, Produto, Venda

PRODUTOS = [
    # nome, unidade, custo, venda, estoque mínimo, quantidade comprada
    ('Disco de corte 7"', "un", "4.00", "6.50", 10, 30),
    ("Disco flap 4.1/2\"", "un", "5.20", "8.90", 6, 20),
    ("Eletrodo 2,5 mm", "kg", "20.00", "32.00", 5, 12),
    ("Arame recozido 18", "kg", "12.00", "19.90", 5, 25),
    ("Thinner 900 ml", "un", "9.00", "14.00", 4, 15),
    ("Zarcão 900 ml", "un", "9.50", "15.00", 4, 6),
]

VENDAS = [
    # (itens [(produto, qtd)], forma, cliente)
    ([('Disco de corte 7"', 10), ("Eletrodo 2,5 mm", 3)], "dinheiro", None),
    ([("Arame recozido 18", 6), ("Thinner 900 ml", 2)], "pix", None),
    ([('Disco de corte 7"', 8), ("Zarcão 900 ml", 2)], "a_prazo", "Serralheria Modelo"),
    ([("Eletrodo 2,5 mm", 4), ('Disco flap 4.1/2"', 5)], "cartao", None),
    ([('Disco de corte 7"', 8), ("Thinner 900 ml", 3)], "a_prazo", "Oficina Exemplo"),
    ([("Eletrodo 2,5 mm", 2), ("Zarcão 900 ml", 2)], "a_prazo", "Serralheria Modelo"),
    ([("Arame recozido 18", 4), ('Disco flap 4.1/2"', 3)], "pix", None),
]


def criar_dados_demo(usuario):
    """Cria produtos, clientes e vendas fictícios usando as regras de negócio reais."""
    produtos = {}
    for nome, unidade, custo, venda, minimo, comprado in PRODUTOS:
        p = Produto.objects.create(nome=nome, unidade=unidade, preco_custo=Decimal(custo),
                                   preco_venda=Decimal(venda), estoque_minimo=minimo)
        services.registrar_entrada(usuario, p, comprado, Decimal(custo), "Fornecedor Exemplo")
        produtos[nome] = p

    clientes = {
        "Serralheria Modelo": Cliente.objects.create(nome="Serralheria Modelo", telefone="(00) 0000-0001"),
        "Oficina Exemplo": Cliente.objects.create(nome="Oficina Exemplo", telefone="(00) 0000-0002"),
    }

    for itens, forma, cliente in VENDAS:
        services.registrar_venda(
            usuario, [{"produto_id": produtos[n].id, "quantidade": q} for n, q in itens],
            forma, clientes.get(cliente))


class Command(BaseCommand):
    help = "Popula o banco com dados fictícios de demonstração."

    def add_arguments(self, parser):
        parser.add_argument("--senha", required=True, help="Senha do usuário de demonstração.")

    @transaction.atomic
    def handle(self, *args, **opcoes):
        from django.conf import settings
        if not settings.DEBUG:
            raise CommandError("popular_demo só pode ser usado com DJANGO_DEBUG=True.")

        Venda.objects.all().delete()
        EntradaEstoque.objects.all().delete()
        Produto.objects.all().delete()
        Cliente.objects.all().delete()

        Usuario = get_user_model()
        usuario, _ = Usuario.objects.get_or_create(username="vinicius", defaults={"first_name": "Vinicius"})
        usuario.set_password(opcoes["senha"])
        usuario.save()

        criar_dados_demo(usuario)

        self.stdout.write(self.style.SUCCESS(
            f"Dados fictícios criados: {Produto.objects.count()} produtos, {Venda.objects.count()} vendas."))
