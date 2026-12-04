import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../core/auth.service';

@Component({
  selector: 'app-login',
  imports: [FormsModule],
  template: `
    <section class="pagina">
      <h1>Entrar</h1>
      <form class="cartao formulario" (ngSubmit)="entrar()">
        <div class="campo">
          <label for="usuario">Usuário</label>
          <input id="usuario" name="usuario" autocomplete="username" [(ngModel)]="usuario" required />
        </div>
        <div class="campo">
          <label for="senha">Senha</label>
          <input id="senha" name="senha" type="password" autocomplete="current-password" [(ngModel)]="senha" required />
        </div>
        @if (erro()) {
          <p class="erro" role="alert"><span aria-hidden="true">⚠</span> {{ erro() }}</p>
        }
        <button class="botao botao-principal" type="submit" [disabled]="enviando()">Entrar</button>
      </form>
    </section>
  `,
  styles: `.formulario { display: flex; flex-direction: column; gap: 1rem; }`
})
export class Login {
  private auth = inject(AuthService);
  private router = inject(Router);
  usuario = '';
  senha = '';
  erro = signal('');
  enviando = signal(false);

  async entrar() {
    this.erro.set('');
    this.enviando.set(true);
    try {
      await this.auth.entrar(this.usuario, this.senha);
      this.router.navigate(['/']);
    } catch (e: any) {
      // Mensagem genérica: não informa qual campo está errado (RNF01)
      this.erro.set(e?.status === 429 ? 'Muitas tentativas. Aguarde um minuto.' : 'Usuário ou senha inválidos.');
    } finally {
      this.enviando.set(false);
    }
  }
}
