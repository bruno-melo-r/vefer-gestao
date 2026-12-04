# Frontend – Vefer Gestão

Aplicação **Angular 21** (componentes standalone e signals), responsiva para celular e computador, consumindo a API Django.

## Como executar

```bash
# 1) Backend (em outro terminal)
cd backend
DJANGO_DEBUG=True python manage.py migrate
DJANGO_DEBUG=True python manage.py popular_demo --senha "SUA-SENHA-DE-TESTE"   # dados fictícios
DJANGO_DEBUG=True python manage.py runserver

# 2) Frontend
cd frontend
npm install
npm start          # abre em http://localhost:4200 (proxy /api -> 127.0.0.1:8000)
```

Usuário de demonstração: `vinicius`, com a senha informada no comando `popular_demo`.

## Telas

1. **Início** – botão Nova Venda em destaque, aviso de produtos a repor e lucro do mês até agora
2. **Nova Venda** – busca de produto, quantidade com botões − e +, forma de pagamento e fiado com cliente obrigatório
3. **Lucro e reposição** – faturamento, custo, lucro do mês, lista A Repor e fiado a receber

## Acessibilidade (RNFA01)

- Botões com no mínimo 48 x 48 px e foco sempre visível
- Rótulos visíveis em todos os campos e mensagens de erro em texto
- **Tamanho do texto ajustável** (100%, 125%, 150%) pelos botões A− e A+
- **Modo de alto contraste** (fundo preto, texto branco, destaques em amarelo e verde)
- Alertas de reposição com texto, ícone e cor ao mesmo tempo
- Preferências salvas no navegador para o próximo acesso
