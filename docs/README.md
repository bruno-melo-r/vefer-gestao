# Documentação – Vefer Gestão

## Protótipo

| Tela | Finalidade |
|---|---|
| ![Início](prototipo/tela1-inicio.png) | **Tela 1 – Início:** entrada principal, botão Nova Venda em destaque e aviso de reposição |
| ![Nova Venda](prototipo/tela2-nova-venda.png) | **Tela 2 – Nova Venda:** registro da venda com validação (fiado exige cliente) |
| ![Resultados](prototipo/tela3-resultados.png) | **Tela 3 – Resultados:** lucro do mês, produtos a repor e fiado a receber |

Todos os dados exibidos são fictícios.

## Modelo de dados

| Entidade | Atributos principais |
|---|---|
| **Produto** | id, nome (único), unidade, preco_custo, preco_venda, estoque_atual, estoque_minimo, ativo |
| **Cliente** | id, nome, telefone (único), observacao, ativo |
| **Venda** | id, data_hora, forma_pagamento, valor_total, status_pagamento, data_quitacao, cliente_id, usuario_id |
| **ItemVenda** | id, venda_id, produto_id, quantidade, preco_unitario, custo_unitario, subtotal |
| **EntradaEstoque** | id, produto_id, quantidade, custo_unitario, data_entrada, fornecedor, usuario_id |
| **Usuario** | id, nome, login (único), senha_hash (PBKDF2), ativo |

**Relacionamentos:** Venda 1:N ItemVenda · Produto 1:N ItemVenda · Produto 1:N EntradaEstoque · Cliente 1:N Venda (fiado) · Usuario 1:N Venda/EntradaEstoque

## Cronograma

| Etapa | Período | Horas |
|---|---|---|
| 1. Investigação e diagnóstico | 01/10/2026 – 31/10/2026 | 20 |
| 2. Desenho lógico e prototipação | 01/11/2026 – 31/12/2026 | 40 |
| 3. Codificação e testes | 04/01/2027 – 28/02/2027 | 60 |
| 4. Deploy e validação | 01/03/2027 – 31/03/2027 | 25 |
