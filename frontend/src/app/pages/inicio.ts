import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { NOMES_MESES, reais } from '../core/formato';
import { RelatorioMensal } from '../core/modelos';

@Component({
  selector: 'app-inicio',
  imports: [RouterLink],
  template: `
    <section class="pagina">
      <h1 class="sr-only">Início</h1>
      <a class="botao botao-principal" routerLink="/nova-venda"><span aria-hidden="true">🛒</span> Nova Venda</a>

      @if (qtdRepor() > 0) {
        <a class="aviso" routerLink="/resultados" fragment="repor">
          <span class="icone" aria-hidden="true">⚠</span>
          <span><strong>{{ qtdRepor() }} {{ qtdRepor() === 1 ? 'produto' : 'produtos' }} para repor</strong>
            <span class="suave"> · toque para ver a lista</span></span>
        </a>
      }

      @if (resumo(); as r) {
        <div class="cartao">
          <p class="suave">Lucro de {{ mes(r.mes) }} até agora</p>
          <p class="valor-grande">{{ reais(r.lucro_bruto) }}</p>
          <p class="suave">{{ r.quantidade_vendas }} vendas · faturamento {{ reais(r.faturamento) }}</p>
        </div>
      }

      <nav class="grade" aria-label="Funções do sistema">
        <a class="botao bloco" routerLink="/nova-venda"><span aria-hidden="true">🛒</span>Nova Venda</a>
        <a class="botao bloco alerta" routerLink="/resultados" fragment="repor"><span aria-hidden="true">⚠</span>A Repor</a>
        <a class="botao bloco" routerLink="/resultados" fragment="fiado"><span aria-hidden="true">👤</span>Fiado</a>
        <a class="botao bloco" routerLink="/resultados"><span aria-hidden="true">📊</span>Lucro do Mês</a>
        <a class="botao bloco largo" routerLink="/estoque"><span aria-hidden="true">📦</span>Estoque e entradas</a>
      </nav>
    </section>
  `,
  styles: `
    .aviso { display: flex; gap: 0.75rem; align-items: center; padding: 0.875rem; border-radius: 14px;
             border: 2px solid var(--alerta); background: var(--alerta-fundo); color: var(--texto); text-decoration: none; }
    .icone { color: var(--alerta); font-size: 1.5rem; }
    .grade { display: grid; grid-template-columns: 1fr 1fr; gap: 0.625rem; }
    .bloco { flex-direction: column; min-height: 88px; text-decoration: none; font-size: 1rem; }
    .bloco span { font-size: 1.5rem; }
    .alerta { border-color: var(--alerta); }
    .largo { grid-column: span 2; }
    a.botao-principal { text-decoration: none; }
  `
})
export class Inicio {
  private api = inject(ApiService);
  qtdRepor = signal(0);
  resumo = signal<RelatorioMensal | null>(null);
  reais = reais;

  constructor() {
    const hoje = new Date();
    this.api.produtosARepor().subscribe((p) => this.qtdRepor.set(p.length));
    this.api.relatorio(hoje.getFullYear(), hoje.getMonth() + 1).subscribe((r) => this.resumo.set(r));
  }

  mes(m: number) { return NOMES_MESES[m - 1]; }
}
