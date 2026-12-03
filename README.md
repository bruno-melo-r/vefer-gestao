# Vefer Gestão

Sistema web de **controle de estoque, vendas e lucro** para microempreendedores, desenvolvido como MVP para a **Distribuidora Vefer**, revenda de insumos para serralheria (arames, discos de corte, eletrodos, thinner e zarcão) em Passos (MG).

Projeto acadêmico da disciplina **Projeto de Software** do curso de Análise e Desenvolvimento de Sistemas.

## Problema

A distribuidora controla estoque e vendas de forma manual, com caderno, WhatsApp e memória. Por isso, os sócios:

- não sabem com segurança o **lucro do mês**;
- perdem vendas por **falta de produtos** de alto giro;
- correm risco de esquecer valores nas **vendas a prazo (fiado)**.

## Funcionalidades do MVP

| ID | Requisito | Prioridade |
|---|---|---|
| RF01 | Cadastro de produtos com custo, preço de venda e estoque mínimo | Obrigatório |
| RF02 | Registro de entradas de mercadoria | Obrigatório |
| RF03 | Registro de vendas com baixa automática no estoque | Obrigatório |
| RF04 | Alerta de produtos abaixo do estoque mínimo | Obrigatório |
| RF05 | Controle de vendas a prazo (fiado) por cliente | Obrigatório |
| RF06 | Relatório mensal de faturamento, custo e lucro bruto | Obrigatório |
| RF07 | Ranking dos produtos mais vendidos | Desejável |
| RF08 | Exportação do relatório mensal em PDF | Desejável |

**Fora do escopo:** emissão de NF-e/NFC-e, integrações bancárias e de pagamento, loja virtual e aplicativo nativo.

## Arquitetura e tecnologias

Arquitetura **monolítica em camadas** (princípio MVC):

- **Apresentação:** Angular 21 + Angular Material, instalável como PWA
- **API e regras de negócio:** Python 3.12, Django 5.2 LTS, Django REST Framework 3.16, SimpleJWT
- **Persistência:** PostgreSQL 16 (Django ORM)
- **Testes:** pytest + pytest-django

## Estrutura do repositório

```
vefer-gestao/
├── backend/     # API Django (em desenvolvimento)
├── frontend/    # Aplicação Angular (em desenvolvimento)
├── docs/        # Protótipo, modelo de dados e requisitos
└── README.md
```

## Segurança e acessibilidade

- Senhas armazenadas apenas como hash (PBKDF2 nativo do Django)
- Consultas parametrizadas pelo ORM, validação no servidor e autenticação por token JWT
- Interface seguindo WCAG 2.1 AA: áreas de toque de 48 px, rótulos visíveis, contraste mínimo de 4,5:1 e alertas com texto, ícone e cor

## ODS

Alinhado ao **ODS 8 – Trabalho Decente e Crescimento Econômico** (metas 8.2 e 8.3), ao fortalecer a gestão de uma microempresa local.

## Status

🚧 Em desenvolvimento: fase de planejamento e prototipação concluída.

---

Todos os dados usados no protótipo e nos testes são fictícios.
