import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { numero, reais } from '../core/formato';
import { Produto } from '../core/modelos';

type Filtro = 'todos' | 'repor';

/** Sugestão da 1ª validação: tela para consultar o estoque e registrar entradas (RF01, RF02, RF04). */
@Component({
  selector: 'app-estoque',
  imports: [FormsModule, RouterLink],
  template: `
    <section class="pagina">
      <div class="titulo">
        <a class="botao" routerLink="/">← Início</a>
        <h1>Estoque</h1>
      </div>

      <div class="campo">
        <label for="filtro-nome">Buscar produto</label>
        <input id="filtro-nome" type="search" [(ngModel)]="busca" placeholder="Ex.: disco, eletrodo" autocomplete="off" />
      </div>

      <div class="filtros" role="group" aria-label="Mostrar produtos">
        <button type="button" class="botao" [class.ativo]="filtro() === 'todos'" [attr.aria-pressed]="filtro() === 'todos'"
                (click)="filtro.set('todos')">Todos ({{ produtos().length }})</button>
        <button type="button" class="botao" [class.ativo]="filtro() === 'repor'" [attr.aria-pressed]="filtro() === 'repor'"
                (click)="filtro.set('repor')"><span aria-hidden="true">⚠</span> A repor ({{ qtdRepor() }})</button>
      </div>

      @if (mensagem()) {
        <p class="cartao confirmacao" role="status"><span aria-hidden="true">✔</span> {{ mensagem() }}</p>
      }

      <ul class="lista" aria-label="Produtos em estoque">
        @for (p of visiveis(); track p.id) {
          <li class="cartao" [class.baixo]="p.precisa_repor">
            <div class="linha">
              <div>
                <strong>{{ p.nome }}</strong>
                <div class="suave">Mínimo {{ numero(p.estoque_minimo) }} {{ p.unidade }} · custo {{ reais(p.preco_custo) }} · venda {{ reais(p.preco_venda) }}</div>
                @if (p.precisa_repor) {
                  <span class="etiqueta-repor"><span aria-hidden="true">⚠</span> Repor</span>
                } @else {
                  <span class="etiqueta-ok"><span aria-hidden="true">✔</span> Estoque ok</span>
                }
              </div>
              <div class="saldo">
                <span class="suave">Saldo</span>
                <span class="valor">{{ numero(p.estoque_atual) }}</span>
                <span class="suave">{{ p.unidade }}</span>
              </div>
            </div>

            @if (abertoId() === p.id) {
              <form class="entrada" (ngSubmit)="salvar(p)" [attr.aria-label]="'Registrar entrada de ' + p.nome">
                <div class="campos">
                  <div class="campo">
                    <label [for]="'qtd-' + p.id">Quantidade que chegou ({{ p.unidade }})</label>
                    <input [id]="'qtd-' + p.id" name="qtd" type="number" inputmode="decimal" min="0.001" step="any" [(ngModel)]="qtd" required />
                  </div>
                  <div class="campo">
                    <label [for]="'custo-' + p.id">Custo por {{ p.unidade }} (R$)</label>
                    <input [id]="'custo-' + p.id" name="custo" type="number" inputmode="decimal" min="0.01" step="0.01" [(ngModel)]="custo" required />
                  </div>
                </div>
                <div class="campo">
                  <label [for]="'forn-' + p.id">Fornecedor (opcional)</label>
                  <input [id]="'forn-' + p.id" name="fornecedor" maxlength="100" [(ngModel)]="fornecedor" />
                </div>
                @if (erro()) {
                  <p class="erro" role="alert"><span aria-hidden="true">⚠</span> {{ erro() }}</p>
                }
                <div class="acoes">
                  <button class="botao" type="button" (click)="fechar()">Cancelar</button>
                  <button class="botao salvar" type="submit" [disabled]="enviando()">Salvar entrada</button>
                </div>
              </form>
            } @else {
              <button class="botao abrir" type="button" (click)="abrir(p)">＋ Registrar entrada</button>
            }
          </li>
        } @empty {
          <li class="cartao suave">Nenhum produto encontrado.</li>
        }
      </ul>
    </section>
  `,
  styles: `
    .titulo { display: flex; align-items: center; gap: 1rem; }
    .titulo h1 { margin: 0; font-size: 1.5rem; }
    a.botao { text-decoration: none; }
    .filtros { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; }
    .ativo { background: var(--primaria); color: var(--superficie); }
    .lista { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 0.75rem; }
    .baixo { border: 2px solid var(--alerta); }
    .linha { display: flex; justify-content: space-between; gap: 0.75rem; }
    .saldo { display: flex; flex-direction: column; align-items: flex-end; min-width: 4.5rem; }
    .valor { font-size: 1.75rem; font-weight: 700; line-height: 1.1; }
    .etiqueta-ok { display: inline-flex; gap: 0.25rem; margin-top: 0.25rem; font-weight: 600; font-size: 0.875rem; color: var(--sucesso); }
    .etiqueta-repor { margin-top: 0.25rem; }
    .abrir { width: 100%; margin-top: 0.75rem; }
    .entrada { margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px solid var(--borda-suave); display: flex; flex-direction: column; gap: 0.75rem; }
    .campos { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; }
    .acoes { display: grid; grid-template-columns: 1fr 2fr; gap: 0.5rem; }
    .salvar { background: var(--sucesso); border-color: var(--sucesso); color: #ffffff; }
    :host-context(.alto-contraste) .salvar { color: #000000; }
    .confirmacao { border: 2px solid var(--sucesso); font-weight: 600; margin: 0; }
  `
})
export class Estoque {
  private api = inject(ApiService);
  reais = reais;
  numero = numero;

  produtos = signal<Produto[]>([]);
  filtro = signal<Filtro>('todos');
  buscaTexto = signal('');
  abertoId = signal<number | null>(null);
  erro = signal('');
  mensagem = signal('');
  enviando = signal(false);
  qtd: number | null = null;
  custo: number | null = null;
  fornecedor = '';

  qtdRepor = computed(() => this.produtos().filter((p) => p.precisa_repor).length);
  visiveis = computed(() => {
    const termo = this.buscaTexto().trim().toLowerCase();
    return this.produtos()
      .filter((p) => p.ativo)
      .filter((p) => this.filtro() === 'todos' || p.precisa_repor)
      .filter((p) => !termo || p.nome.toLowerCase().includes(termo));
  });

  get busca() { return this.buscaTexto(); }
  set busca(v: string) { this.buscaTexto.set(v); }

  constructor() {
    if (inject(ActivatedRoute).snapshot.queryParamMap.get('filtro') === 'repor') this.filtro.set('repor');
    this.carregar();
  }

  carregar() {
    this.api.produtos().subscribe((p) => this.produtos.set(p));
  }

  abrir(p: Produto) {
    this.abertoId.set(p.id);
    this.qtd = null;
    this.custo = Number(p.preco_custo);
    this.fornecedor = '';
    this.erro.set('');
    this.mensagem.set('');
  }

  fechar() { this.abertoId.set(null); }

  salvar(p: Produto) {
    if (!this.qtd || this.qtd <= 0) { this.erro.set('Informe uma quantidade maior que zero.'); return; }
    if (!this.custo || this.custo <= 0) { this.erro.set('Informe o custo por unidade.'); return; }
    this.enviando.set(true);
    this.api.registrarEntrada(p.id, this.qtd, this.custo, this.fornecedor.trim()).subscribe({
      next: () => {
        this.mensagem.set(`Entrada registrada: +${numero(this.qtd!)} ${p.unidade} de ${p.nome}.`);
        this.abertoId.set(null);
        this.enviando.set(false);
        this.carregar();
      },
      error: (e) => {
        const d = e?.error;
        this.erro.set(d?.detail ?? d?.fornecedor?.[0] ?? 'Não foi possível registrar a entrada. Tente novamente.');
        this.enviando.set(false);
      },
    });
  }
}
