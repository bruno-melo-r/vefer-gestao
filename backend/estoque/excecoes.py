"""Tratamento centralizado de erros da API (RNF02).

- Erros de regra de negócio viram 400 com a mensagem clara para o sócio.
- Erros inesperados viram 500 com mensagem genérica: nenhum detalhe técnico
  (rastreamento, tabela, consulta) é enviado ao navegador; ele fica só no log.
"""
import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .services import RegraDeNegocioError

logger = logging.getLogger("vefer.api")

MENSAGEM_GENERICA = "Ocorreu um erro inesperado. Tente novamente ou fale com o suporte."


def tratar_excecao(exc, context):
    if isinstance(exc, RegraDeNegocioError):
        return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    resposta = exception_handler(exc, context)  # erros conhecidos do DRF (400, 401, 404...)
    if resposta is not None:
        return resposta

    view = context.get("view")
    logger.exception("Erro inesperado em %s", view.__class__.__name__ if view else "API")
    return Response({"detail": MENSAGEM_GENERICA}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
