import { Routes } from '@angular/router';
import { authGuard } from './core/auth.guard';

export const routes: Routes = [
  { path: 'login', loadComponent: () => import('./pages/login').then((m) => m.Login), title: 'Entrar – Vefer Gestão' },
  { path: '', canActivate: [authGuard], loadComponent: () => import('./pages/inicio').then((m) => m.Inicio), title: 'Início – Vefer Gestão' },
  { path: 'nova-venda', canActivate: [authGuard], loadComponent: () => import('./pages/nova-venda').then((m) => m.NovaVenda), title: 'Nova Venda – Vefer Gestão' },
  { path: 'estoque', canActivate: [authGuard], loadComponent: () => import('./pages/estoque').then((m) => m.Estoque), title: 'Estoque – Vefer Gestão' },
  { path: 'resultados', canActivate: [authGuard], loadComponent: () => import('./pages/resultados').then((m) => m.Resultados), title: 'Lucro e reposição – Vefer Gestão' },
  { path: '**', redirectTo: '' },
];
