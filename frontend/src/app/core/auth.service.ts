import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { firstValueFrom } from 'rxjs';

/** RNF01: o token de acesso fica só na memória da aplicação, nunca no localStorage. */
@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private router = inject(Router);
  private token = signal<string | null>(null);
  readonly usuario = signal<string>('');
  readonly autenticado = computed(() => this.token() !== null);

  get tokenAtual(): string | null {
    return this.token();
  }

  async entrar(username: string, password: string): Promise<void> {
    const resposta = await firstValueFrom(
      this.http.post<{ access: string }>('/api/auth/login/', { username, password })
    );
    this.token.set(resposta.access);
    this.usuario.set(username);
  }

  sair(): void {
    this.token.set(null);
    this.usuario.set('');
    this.router.navigate(['/login']);
  }
}
