export type ClassificacaoIndicador = "observado" | "derivado" | "proxy";

export type TipoTerritorio = "pais" | "regiao" | "estado" | "municipio" | "bairro";

export interface Territory {
  id?: number;
  codigo_ibge: string;
  nome: string;
  tipo: TipoTerritorio;
  territorio_pai_id?: number | null;
  territorio_pai_codigo?: string | null;
  area_km2?: number | null;
}

export interface Fonte {
  id?: number;
  codigo: string;
  instituicao: string;
  titulo: string;
  url: string;
  data_acesso: string;
  escala_padrao: string;
}

export interface Indicador {
  id?: number;
  codigo: string;
  nome: string;
  descricao: string;
  unidade: string;
  dimensao: string;
  classificacao: ClassificacaoIndicador;
  escala_geografica: string;
  fonte_id?: number;
  fonte_codigo?: string;
  metodologia: string;
  limitacoes: string;
}

export interface Observacao {
  id?: number;
  territorio_codigo: string;
  territorio_nome: string;
  territorio_tipo: TipoTerritorio;
  indicador_codigo: string;
  indicador_nome: string;
  unidade: string;
  dimensao: string;
  classificacao: ClassificacaoIndicador;
  escala_geografica: string;
  metodologia: string;
  limitacoes: string;
  fonte_codigo: string;
  fonte_instituicao: string;
  fonte_titulo: string;
  fonte_url: string;
  fonte_data_acesso: string;
  ano: number;
  valor: number;
}

export interface AnalysisItem {
  id?: number;
  ordem: number;
  categoria: string;
  titulo: string;
  pergunta_norteadora: string;
  descricao: string;
  limitacoes: string;
  escala_referencia: string;
  data_criacao: string;
}

export interface EpeBahiaAnual {
  ano: number;
  consumo_total_mwh: number;
  consumo_baixa_renda_mwh: number;
  consumo_convencional_mwh: number;
  consumidores_dez_total: number;
  consumidores_dez_baixa_renda: number;
  consumidores_dez_convencional: number;
  pct_baixa_renda_consumidores: number;
  consumo_medio_kwh_mes_total: number;
  consumo_medio_kwh_mes_baixa_renda: number;
  consumo_medio_kwh_mes_convencional: number;
  pct_consumidores_ate_100kwh: number;
  consumo_setor_industrial_mwh: number;
  consumo_setor_comercial_mwh: number;
  consumo_iluminacao_publica_mwh: number;
}

export interface ObservatoryData {
  sourceMode: "supabase" | "snapshot";
  territories: Territory[];
  fontes: Fonte[];
  indicadores: Indicador[];
  observacoes: Observacao[];
  analyses: AnalysisItem[];
  epeBahia: EpeBahiaAnual[];
  bairrosGeoJson: GeoJSON.FeatureCollection;
  setoresGeoJson: GeoJSON.FeatureCollection;
}

export type ScreenId = "visao-geral" | "comparativo" | "mapa" | "energetica" | "metodologia";
