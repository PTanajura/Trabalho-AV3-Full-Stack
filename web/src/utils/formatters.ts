import type { ClassificacaoIndicador, Observacao } from "../types/observatory";

export function formatMetricValue(valor: number | null | undefined, unidade: string): string {
  if (valor === null || valor === undefined || Number.isNaN(valor)) return "—";
  if (unidade === "R$") {
    return valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 2 });
  }
  if (unidade === "%") {
    return `${valor.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}%`;
  }
  if (unidade === "índice (0-1)") {
    return valor.toLocaleString("pt-BR", { minimumFractionDigits: 4, maximumFractionDigits: 4 });
  }
  if (unidade === "razão") {
    return valor.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 3 });
  }
  if (unidade === "pessoas" || unidade === "domicílios" || unidade === "unidades") {
    return Math.round(valor).toLocaleString("pt-BR");
  }
  if (unidade === "MWh") {
    return `${valor.toLocaleString("pt-BR", { maximumFractionDigits: 0 })} MWh`;
  }
  return `${valor.toLocaleString("pt-BR", { maximumFractionDigits: 2 })} ${unidade}`;
}

export function classificacaoLabel(c: ClassificacaoIndicador): string {
  if (c === "observado") return "Dado observado";
  if (c === "derivado") return "Indicador derivado";
  return "Proxy / estimativa";
}

export function getObsValue(
  observacoes: Observacao[],
  territorioCodigo: string,
  indicadorCodigo: string,
  ano?: number
): Observacao | undefined {
  return observacoes.find(
    (o) =>
      o.territorio_codigo === territorioCodigo &&
      o.indicador_codigo === indicadorCodigo &&
      (ano === undefined || o.ano === ano)
  );
}
