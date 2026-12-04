import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Cliente, FiadoCliente, FormaPagamento, Produto, RelatorioMensal } from './modelos';

/** Único ponto de comunicação com a API: as telas não fazem cálculos de negócio. */
@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);

  produtos(busca = '') {
    return this.http.get<Produto[]>('/api/produtos/', { params: busca ? { busca } : {} });
  }

  produtosARepor() {
    return this.http.get<Produto[]>('/api/produtos/repor/');
  }

  clientes() {
    return this.http.get<Cliente[]>('/api/clientes/');
  }

  fiado() {
    return this.http.get<FiadoCliente[]>('/api/clientes/fiado/');
  }

  registrarVenda(itens: { produto_id: number; quantidade: number }[], forma_pagamento: FormaPagamento,
                 cliente_id: number | null) {
    return this.http.post<{ venda: { id: number; valor_total: string }; repor: string[] }>(
      '/api/vendas/', { itens, forma_pagamento, cliente_id });
  }

  registrarEntrada(produto: number, quantidade: number, custo_unitario: number, fornecedor: string) {
    return this.http.post('/api/entradas/', { produto, quantidade, custo_unitario, fornecedor });
  }

  relatorio(ano: number, mes: number) {
    return this.http.get<RelatorioMensal>('/api/relatorios/mensal/', { params: { ano, mes } });
  }
}
