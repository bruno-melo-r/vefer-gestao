# Backend – API Vefer Gestão

API REST em **Python 3.12 + Django 5.2 LTS + Django REST Framework 3.16**, com autenticação JWT (SimpleJWT) e banco **PostgreSQL 16** em produção (SQLite no ambiente local).

## Como executar localmente

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # ajuste os valores; o .env nunca vai para o repositório
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

A API fica em `http://127.0.0.1:8000/api/` e o painel administrativo em `http://127.0.0.1:8000/admin/`.

## Como rodar os testes

```bash
cd backend
pytest
```

Os testes cobrem: total da venda e baixa no estoque, bloqueio por saldo insuficiente, fiado com cliente obrigatório, quitação, alerta de reposição, entrada de mercadoria, lucro bruto mensal, exigência de login, recusa de `<script>` e busca com texto de injeção de SQL.

## Organização (arquitetura em camadas)

| Arquivo | Camada | Responsabilidade |
|---|---|---|
| `estoque/models.py` | Persistência | Produto, Cliente, Venda, ItemVenda, EntradaEstoque |
| `estoque/services.py` | Regras de negócio | Venda com baixa no estoque, entrada, reposição, quitação |
| `estoque/relatorios.py` | Regras de negócio | Faturamento, custo das mercadorias e lucro bruto do mês |
| `estoque/serializers.py` | Controle | Validação de entrada no servidor |
| `estoque/views.py` / `urls.py` | Controle | Endpoints da API |
| `estoque/tests/` | Qualidade | Testes automatizados (pytest) |

## Endpoints

| Método | Rota | Requisito |
|---|---|---|
| POST | `/api/auth/login/` | RNF01 (máx. 5 tentativas/min) |
| GET/POST/PATCH | `/api/produtos/` (`?busca=`) | RF01 |
| POST | `/api/entradas/` | RF02 |
| POST | `/api/vendas/` | RF03, RF05 |
| GET | `/api/produtos/repor/` | RF04 |
| GET | `/api/clientes/fiado/` · POST `/api/vendas/<id>/quitar/` | RF05 |
| GET | `/api/relatorios/mensal/?ano=2026&mes=11` | RF06 |

Todos os endpoints exigem token JWT, exceto o login.
