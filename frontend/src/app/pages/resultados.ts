import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { NOMES_MESES, numero, reais } from '../core/formato';
import { FiadoCliente, Produto, RelatorioMensal } from '../core/modelos';

@Component({
  selector: 'app-resultados',
  imports: [FormsModule, RouterLink],
  template: `
    <section class="pagina">
      <div class="titulo">
        <a class="botao" routerLink="/">← Início</a>
        <h1>Lucro e reposição</h1>
      </div>

      <div class="campo">
        <label for="mes">Mês</label>
        <select id="mes" [(ngModel)]="periodo" (ngModelChange)="carregarRelatorio()">
          @for (p of periodos; track p.chave) { <option [ngValue]="p.chave">{{ p.rotulo }}</option> }
        </select>
      </div>

      @if (relatorio(); as r) {
        <div class="cartao"><p class="suave">Faturamento</p><p class="valor-grande">{{ reais(r.faturamento) }}</p></div>
        <div class="cartao"><p class="suave">Custo das mercadorias</p><p class="valor-grande">{{ reais(r.custo_mercadorias) }}</p></div>
        <div class="cartao lucro" [class.prejuizo]="+r.lucro_bruto < 0">
          <p class="suave">{{ +r.lucro_bruto < 0 ? 'Prejuízo do mês' : 'Lucro do mês' }}</p>
          <p class="valor-grande">{{ reais(r.lucro_bruto) }}</p>
          <p class="suave">Lucro = faturamento − custo dos produtos vendidos · {{ r.quantidade_vendas }} vendas</p>
        </div>
      }

      <section id="repor" class="cartao" aria-labelledby="titulo-repor">
        <h2 id="titulo-repor"><span aria-hidden="true">⚠</span> A Repor ({{ repor().length }})</h2>
        @for (p of repor(); track p.id) {
          <div class="linha-lista">
            <div><strong>{{ p.nome }}</strong>
              <div class="suave">Saldo {{ numero(p.estoque_atual) }} {{ p.unidade }} · mínimo {{ numero(p.estoque_minimo) }} {{ p.unidade }}</div>
              <span class="etiqueta-repor"><span aria-hidden="true">⚠</span> Repor</span>
            </div>
          </div>
        } @empty { <p class="suave">Nenhum produto abaixo do estoque mínimo.</p> }
      </section>

      <section id="fiado" class="cartao" aria-labelledby="titulo-fiado">
        <h2 id="titulo-fiado">Fiado a receber: {{ reais(totalFiado()) }}</h2>
        @for (f of fiado(); track f.cliente__id) {
          <div class="linha-lista"><strong>{{ f.cliente__nome }}</strong><strong>{{ reais(f.total) }}</strong></div>
        } @empty { <p class="suave">Nenhum valor em aberto.</p> }
      </section>
    </section>
  `,
  styles: `
    .titulo { display: flex; align-items: center; gap: 1rem; }
    .titulo h1 { margin: 0; font-size: 1.5rem; }
    a.botao { text-decoration: none; }
    .cartao p { margin: 0.125rem 0; }
    .lucro { border: 3px solid var(--sucesso); }
    .prejuizo { border-color: var(--erro); }
    h2 { font-size: 1.125rem; margin: 0 0 0.5rem; }
    .linha-lista { display: flex; justify-content: space-between; align-items: center; padding: 0.625rem 0; border-top: 1px solid var(--borda-suave); }
  `
})
export class Resultados {
  private api = inject(ApiService);
  reais = reais;
  numero = numero;
  relatorio = signal<RelatorioMensal | null>(null);
  repor = signal<Produto[]>([]);
  fiado = signal<FiadoCliente[]>([]);
  totalFiado = signal(0);
  periodos: { chave: string; rotulo: string }[] = [];
  periodo = '';

  constructor() {
    const hoje = new Date();
    for (let i = 0; i < 6; i++) {
      const d = new Date(hoje.getFullYear(), hoje.getMonth() - i, 1);
      this.periodos.push({ chave: `${d.getFullYear()}-${d.getMonth() + 1}`,
                           rotulo: `${NOMES_MESES[d.getMonth()]} de ${d.getFullYear()}` });
    }
    this.periodo = this.periodos[0].chave;
    this.carregarRelatorio();
    this.api.produtosARepor().subscribe((p) => this.repor.set(p));
    this.api.fiado().subscribe((f) => {
      this.fiado.set(f);
      this.totalFiado.set(f.reduce((s, x) => s + Number(x.total), 0));
    });
  }

  carregarRelatorio() {
    const [ano, mes] = this.periodo.split('-').map(Number);
    this.api.relatorio(ano, mes).subscribe((r) => this.relatorio.set(r));
  }
}
