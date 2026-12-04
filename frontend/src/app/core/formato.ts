const moeda = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

export function reais(valor: string | number): string {
  return moeda.format(Number(valor));
}

export function numero(valor: string | number): string {
  return Number(valor).toLocaleString('pt-BR', { maximumFractionDigits: 3 });
}

export const NOMES_MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
  'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];
