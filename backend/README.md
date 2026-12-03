# Backend – API Vefer Gestão

API REST em **Python 3.12 + Django 5.2 LTS + Django REST Framework 3.16**, com autenticação JWT (SimpleJWT) e banco **PostgreSQL 16**.

## Camadas previstas

- `api/` – endpoints e serializers (controle e validação)
- `services/` – regras de negócio (venda com baixa no estoque, alerta de estoque mínimo, cálculo do lucro)
- `models/` – entidades Produto, Cliente, Venda, ItemVenda, EntradaEstoque (Django ORM)
- `tests/` – testes automatizados com pytest + pytest-django

## Endpoints planejados

| Método | Rota | Requisito |
|---|---|---|
| GET/POST | `/produtos` | RF01 |
| POST | `/entradas` | RF02 |
| POST | `/vendas` | RF03, RF05 |
| GET | `/produtos/repor` | RF04 |
| GET | `/clientes/fiado` | RF05 |
| GET | `/relatorios/mensal` | RF06 |

🚧 Implementação prevista na etapa 3 do cronograma (jan–fev/2027).
