export interface Produto {
  id: number;
  nome: string;
  unidade: string;
  preco_custo: string;
  preco_venda: string;
  estoque_atual: string;
  estoque_minimo: string;
  ativo: boolean;
  precisa_repor: boolean;
}

export interface Cliente {
  id: number;
  nome: string;
  telefone: string;
}

export interface FiadoCliente {
  cliente__id: number;
  cliente__nome: string;
  total: string;
}

export interface RelatorioMensal {
  ano: number;
  mes: number;
  faturamento: string;
  custo_mercadorias: string;
  lucro_bruto: string;
  quantidade_vendas: number;
}

export type FormaPagamento = 'dinheiro' | 'pix' | 'cartao' | 'a_prazo';

export interface ItemCarrinho {
  produto: Produto;
  quantidade: number;
}
