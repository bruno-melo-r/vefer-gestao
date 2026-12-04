import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { numero, reais } from '../core/formato';
import { Cliente, FormaPagamento, ItemCarrinho, Produto } from '../core/modelos';

@Component({
  selector: 'app-nova-venda',
  imports: [FormsModule, RouterLink],
  template: `
    <section class="pagina">
      <div class="titulo">
        <a class="botao" routerLink="/">← Início</a>
        <h1>Nova Venda</h1>
      </div>

      @if (confirmacao(); as c) {
        <div class="cartao sucesso" role="status">
          <p class="valor-grande"><span aria-hidden="true">✔</span> Venda registrada</p>
          <p>Total: <strong>{{ reais(c.total) }}</strong></p>
          @for (nome of c.repor; track nome) {
            <p><span class="etiqueta-repor"><span aria-hidden="true">⚠</span> Repor</span> {{ nome }} atingiu o estoque mínimo</p>
          }
          <div class="acoes">
            <button class="botao" type="button" (click)="novaVenda()">Nova venda</button>
            <a class="botao" routerLink="/">Início</a>
          </div>
        </div>
      } @else {
        <div class="campo">
          <label for="busca">Buscar produto</label>
          <input id="busca" type="search" [(ngModel)]="busca" (ngModelChange)="buscar()"
                 placeholder="Ex.: disco, eletrodo" autocomplete="off" />
        </div>

        @if (resultados().length) {
          <ul class="lista cartao" aria-label="Produtos encontrados">
            @for (p of resultados(); track p.id) {
              <li>
                <button class="botao produto" type="button" (click)="adicionar(p)">
                  <span><strong>{{ p.nome }}</strong><br>
                    <span class="suave">{{ reais(p.preco_venda) }} / {{ p.unidade }} · {{ numero(p.estoque_atual) }} em estoque</span></span>
                  <span aria-hidden="true">＋</span>
                </button>
              </li>
            }
          </ul>
        }

        <div class="cartao">
          <h2>Itens da venda</h2>
          @for (item of itens(); track item.produto.id) {
            <div class="item">
              <div class="linha">
                <div><strong>{{ item.produto.nome }}</strong><br>
                  <span class="suave">{{ reais(item.produto.preco_venda) }} / {{ item.produto.unidade }} · {{ numero(item.produto.estoque_atual) }} em estoque</span></div>
                <strong>{{ reais(subtotal(item)) }}</strong>
              </div>
              <div class="linha">
                <div class="qtd" role="group" [attr.aria-label]="'Quantidade de ' + item.produto.nome">
                  <button class="botao" type="button" (click)="alterar(item, -1)" [attr.aria-label]="'Diminuir ' + item.produto.nome">−</button>
                  <span class="valor-qtd" aria-live="polite">{{ numero(item.quantidade) }}</span>
                  <button class="botao" type="button" (click)="alterar(item, 1)" [attr.aria-label]="'Aumentar ' + item.produto.nome">+</button>
                </div>
                <button class="botao" type="button" (click)="remover(item)">🗑 Remover</button>
              </div>
              @if (item.quantidade > estoque(item)) {
                <p class="erro" role="alert"><span aria-hidden="true">⚠</span>
                  Saldo insuficiente: há {{ numero(item.produto.estoque_atual) }} {{ item.produto.unidade }} de {{ item.produto.nome }}.</p>
              }
            </div>
          } @empty {
            <p class="suave">Nenhum produto adicionado. Use a busca acima.</p>
          }
        </div>

        <fieldset class="cartao">
          <legend>Forma de pagamento</legend>
          <div class="formas">
            @for (f of formas; track f.valor) {
              <button type="button" class="botao forma" [class.selecionada]="forma() === f.valor"
                      [attr.aria-pressed]="forma() === f.valor" (click)="escolherForma(f.valor)">
                @if (forma() === f.valor) { <span aria-hidden="true">✔</span> } {{ f.rotulo }}
              </button>
            }
          </div>
          @if (forma() === 'a_prazo') {
            <div class="campo cliente">
              <label for="cliente">Cliente (obrigatório no fiado)</label>
              <select id="cliente" [(ngModel)]="clienteId" [class.invalido]="erroCliente()"
                      [attr.aria-invalid]="erroCliente()" aria-describedby="erro-cliente">
                <option [ngValue]="null">Escolha o cliente</option>
                @for (c of clientes(); track c.id) { <option [ngValue]="c.id">{{ c.nome }}</option> }
              </select>
              @if (erroCliente()) {
                <p id="erro-cliente" class="erro" role="alert"><span aria-hidden="true">⚠</span> Escolha o cliente para vender fiado.</p>
              }
            </div>
          }
        </fieldset>

        @if (erroServidor()) {
          <p class="erro" role="alert"><span aria-hidden="true">⚠</span> {{ erroServidor() }}</p>
        }

        <div class="rodape cartao">
          <div class="linha"><span>Total</span><span class="valor-grande">{{ reais(total()) }}</span></div>
          <button class="botao botao-principal" type="button" (click)="finalizar()"
                  [disabled]="!itens().length || enviando()">Finalizar Venda</button>
        </div>
      }
    </section>
  `,
  styles: `
    .titulo { display: flex; align-items: center; gap: 1rem; }
    .titulo h1 { margin: 0; font-size: 1.5rem; }
    a.botao { text-decoration: none; }
    .lista { list-style: none; margin: 0; padding: 0.5rem; display: flex; flex-direction: column; gap: 0.5rem; }
    .produto { width: 100%; justify-content: space-between; text-align: left; padding: 0.5rem 0.75rem; border-color: var(--borda); color: var(--texto); font-weight: 400; }
    h2 { font-size: 1.125rem; margin: 0 0 0.75rem; }
    .item { padding: 0.75rem 0; border-top: 1px solid var(--borda-suave); }
    .linha { display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; margin-top: 0.5rem; }
    .qtd { display: flex; align-items: center; gap: 0.5rem; }
    .valor-qtd { min-width: 2.5rem; text-align: center; font-size: 1.25rem; font-weight: 700; }
    fieldset { border: 1px solid var(--borda-suave); }
    legend { font-weight: 600; padding: 0 0.25rem; }
    .formas { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; }
    .forma { border-color: var(--borda); color: var(--texto); }
    .selecionada { border-width: 3px; border-color: var(--primaria); background: color-mix(in srgb, var(--primaria) 12%, var(--superficie)); }
    .cliente { margin-top: 0.75rem; }
    .invalido { border-color: var(--erro) !important; border-width: 3px !important; }
    .rodape { display: flex; flex-direction: column; gap: 0.75rem; }
    .sucesso { border: 3px solid var(--sucesso); }
    .acoes { display: flex; gap: 0.5rem; }
  `
})
export class NovaVenda {
  private api = inject(ApiService);
  reais = reais;
  numero = numero;

  formas: { valor: FormaPagamento; rotulo: string }[] = [
    { valor: 'dinheiro', rotulo: 'Dinheiro' }, { valor: 'pix', rotulo: 'Pix' },
    { valor: 'cartao', rotulo: 'Cartão' }, { valor: 'a_prazo', rotulo: 'Fiado' },
  ];

  busca = '';
  clienteId: number | null = null;
  resultados = signal<Produto[]>([]);
  clientes = signal<Cliente[]>([]);
  itens = signal<ItemCarrinho[]>([]);
  forma = signal<FormaPagamento | null>(null);
  erroCliente = signal(false);
  erroServidor = signal('');
  enviando = signal(false);
  confirmacao = signal<{ total: string; repor: string[] } | null>(null);
  total = computed(() => this.itens().reduce((s, i) => s + this.subtotal(i), 0));

  constructor() {
    this.api.clientes().subscribe((c) => this.clientes.set(c));
  }

  buscar() {
    const termo = this.busca.trim();
    if (termo.length < 2) { this.resultados.set([]); return; }
    this.api.produtos(termo).subscribe((p) => this.resultados.set(p.filter((x) => x.ativo)));
  }

  adicionar(p: Produto) {
    const existente = this.itens().find((i) => i.produto.id === p.id);
    if (existente) { this.alterar(existente, 1); } else { this.itens.update((l) => [...l, { produto: p, quantidade: 1 }]); }
    this.busca = '';
    this.resultados.set([]);
  }

  alterar(item: ItemCarrinho, delta: number) {
    const nova = item.quantidade + delta;
    if (nova <= 0) { this.remover(item); return; }
    this.itens.update((l) => l.map((i) => (i === item ? { ...i, quantidade: nova } : i)));
  }

  remover(item: ItemCarrinho) { this.itens.update((l) => l.filter((i) => i !== item)); }
  subtotal(i: ItemCarrinho) { return Math.round(i.quantidade * Number(i.produto.preco_venda) * 100) / 100; }
  estoque(i: ItemCarrinho) { return Number(i.produto.estoque_atual); }

  escolherForma(f: FormaPagamento) {
    this.forma.set(f);
    this.erroCliente.set(false);
  }

  finalizar() {
    this.erroServidor.set('');
    if (!this.forma()) { this.erroServidor.set('Escolha a forma de pagamento.'); return; }
    if (this.forma() === 'a_prazo' && !this.clienteId) { this.erroCliente.set(true); return; }
    this.enviando.set(true);
    const itens = this.itens().map((i) => ({ produto_id: i.produto.id, quantidade: i.quantidade }));
    this.api.registrarVenda(itens, this.forma()!, this.forma() === 'a_prazo' ? this.clienteId : null).subscribe({
      next: (r) => { this.confirmacao.set({ total: r.venda.valor_total, repor: r.repor }); this.enviando.set(false); },
      error: (e) => {
        // A validação definitiva é do servidor (RNF02); a tela só mostra a mensagem
        const d = e?.error;
        this.erroServidor.set(d?.detail ?? d?.cliente_id?.[0] ?? 'Não foi possível registrar a venda. Tente novamente.');
        this.enviando.set(false);
      },
    });
  }

  novaVenda() {
    this.itens.set([]); this.forma.set(null); this.clienteId = null; this.confirmacao.set(null);
  }
}
