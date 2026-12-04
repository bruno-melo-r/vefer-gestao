"""Executado a cada deploy: cria o usuário do sócio e, se pedido, dados de demonstração.

Variáveis de ambiente:
  SOCIO_USUARIO / SOCIO_SENHA  -> cria o usuário se ainda não existir (a senha nunca fica no código)
  DADOS_DEMO=True              -> cria dados fictícios somente se o banco ainda não tiver produtos
Nunca apaga dados existentes.
"""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from estoque.models import Produto

from .popular_demo import criar_dados_demo


class Command(BaseCommand):
    help = "Prepara o ambiente de produção sem apagar dados."

    @transaction.atomic
    def handle(self, *args, **opcoes):
        nome = os.environ.get("SOCIO_USUARIO")
        senha = os.environ.get("SOCIO_SENHA")
        if not (nome and senha):
            self.stdout.write("SOCIO_USUARIO/SOCIO_SENHA não definidos: nenhum usuário criado.")
            return

        Usuario = get_user_model()
        usuario, criado = Usuario.objects.get_or_create(username=nome)
        if criado:
            usuario.set_password(senha)
            usuario.save()
            self.stdout.write(self.style.SUCCESS(f"Usuário '{nome}' criado."))

        if os.environ.get("DADOS_DEMO") == "True" and not Produto.objects.exists():
            criar_dados_demo(usuario)
            self.stdout.write(self.style.SUCCESS("Dados fictícios de demonstração criados."))
