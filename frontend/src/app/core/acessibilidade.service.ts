import { Injectable, effect, signal } from '@angular/core';

const TAMANHOS = [100, 125, 150];

/**
 * RNFA01: tamanho de fonte ajustável (100%, 125%, 150%) e modo de alto contraste.
 * A preferência fica salva no navegador para o próximo acesso.
 */
@Injectable({ providedIn: 'root' })
export class AcessibilidadeService {
  readonly tamanho = signal<number>(this.ler('vefer-fonte', 100));
  readonly altoContraste = signal<boolean>(this.ler('vefer-contraste', 0) === 1);

  constructor() {
    effect(() => {
      const raiz = document.documentElement;
      raiz.style.fontSize = `${this.tamanho()}%`;
      raiz.classList.toggle('alto-contraste', this.altoContraste());
      this.salvar('vefer-fonte', this.tamanho());
      this.salvar('vefer-contraste', this.altoContraste() ? 1 : 0);
    });
  }

  aumentar(): void {
    const i = TAMANHOS.indexOf(this.tamanho());
    if (i < TAMANHOS.length - 1) this.tamanho.set(TAMANHOS[i + 1]);
  }

  diminuir(): void {
    const i = TAMANHOS.indexOf(this.tamanho());
    if (i > 0) this.tamanho.set(TAMANHOS[i - 1]);
  }

  alternarContraste(): void {
    this.altoContraste.update((v) => !v);
  }

  get podeAumentar(): boolean { return this.tamanho() < TAMANHOS[TAMANHOS.length - 1]; }
  get podeDiminuir(): boolean { return this.tamanho() > TAMANHOS[0]; }

  private ler(chave: string, padrao: number): number {
    try {
      const v = Number(localStorage.getItem(chave));
      return v ? v : padrao;
    } catch {
      return padrao;
    }
  }

  private salvar(chave: string, valor: number): void {
    try { localStorage.setItem(chave, String(valor)); } catch { /* navegador sem armazenamento */ }
  }
}
