"""Views de infraestrutura: saúde do sistema (monitoramento) e entrega da interface Angular."""
from django.conf import settings
from django.db import connection
from django.http import FileResponse, Http404, JsonResponse
from django.views.decorators.cache import never_cache


@never_cache
def health(request):
    """GET /api/health/ – usado pelo UptimeRobot. Confere a API e o banco de dados."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return JsonResponse({"status": "ok", "banco": "ok"})
    except Exception:
        return JsonResponse({"status": "erro", "banco": "indisponível"}, status=503)


@never_cache
def spa(request, *args, **kwargs):
    """Entrega o index.html do Angular para qualquer rota da interface (/, /nova-venda, /estoque...)."""
    index = settings.FRONTEND_DIST / "index.html"
    if not index.exists():
        raise Http404("Interface não compilada.")
    return FileResponse(open(index, "rb"), content_type="text/html")
