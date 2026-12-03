import { isSupabaseConfigured, supabase } from "../lib/supabase";
import type {
  AnalysisItem,
  EpeBahiaAnual,
  Fonte,
  Indicador,
  Observacao,
  ObservatoryData,
  Territory,
} from "../types/observatory";

export const TARGET_CODES = {
  BEIRU: "2927408018",
  PERNAMBUES: "2927408117",
  SALVADOR: "2927408",
  BAHIA: "29",
  NORDESTE: "2",
  BRASIL: "0",
} as const;

async function fetchAllFromView(): Promise<Observacao[]> {
  if (!supabase) return [];
  const all: Observacao[] = [];
  const pageSize = 1000;
  let from = 0;

  while (true) {
    const { data, error } = await supabase
      .from("vw_observacoes_completas")
      .select("*")
      .order("id", { ascending: true })
      .range(from, from + pageSize - 1);

    if (error) throw error;
    if (!data || data.length === 0) break;
    const mapped = (data as Array<Observacao & { codigo_ibge?: string }>).map((row) => ({
      ...row,
      territorio_codigo: String(row.codigo_ibge ?? row.territorio_codigo ?? ""),
    }));
    all.push(...mapped);
    if (data.length < pageSize) break;
    from += pageSize;
  }
  return all;
}

async function fetchFromSupabase(): Promise<ObservatoryData> {
  if (!supabase) throw new Error("Supabase não configurado");

  const [terRes, fntRes, indRes, anaRes, epeRes, geoRes, observacoes] = await Promise.all([
    supabase.from("territories").select("*").order("nome"),
    supabase.from("fontes").select("*").order("id"),
    supabase.from("indicadores").select("*").order("dimensao, codigo"),
    supabase.from("analyses").select("*").order("ordem"),
    supabase.from("epe_bahia_anual").select("*").order("ano"),
    supabase.from("geo_camadas").select("codigo, geojson"),
    fetchAllFromView(),
  ]);

  for (const res of [terRes, fntRes, indRes, anaRes, epeRes, geoRes]) {
    if (res.error) throw res.error;
  }

  const fontes = (fntRes.data ?? []) as Fonte[];
  const fonteMap = new Map(fontes.map((f) => [f.id, f.codigo]));
  const indicadores = ((indRes.data ?? []) as Indicador[]).map((ind) => ({
    ...ind,
    fonte_codigo: ind.fonte_id ? fonteMap.get(ind.fonte_id) : ind.fonte_codigo,
  }));

  const geoMap = new Map(
    (geoRes.data ?? []).map((g: { codigo: string; geojson: GeoJSON.FeatureCollection }) => [
      g.codigo,
      g.geojson,
    ])
  );

  const bairrosGeoJson = geoMap.get("salvador_bairros");
  const setoresGeoJson = geoMap.get("target_setores");
  if (!bairrosGeoJson || !setoresGeoJson) {
    throw new Error("Camadas geográficas não encontradas na tabela geo_camadas.");
  }

  return {
    sourceMode: "supabase",
    territories: (terRes.data ?? []) as Territory[],
    fontes,
    indicadores,
    observacoes,
    analyses: (anaRes.data ?? []) as AnalysisItem[],
    epeBahia: (epeRes.data ?? []) as EpeBahiaAnual[],
    bairrosGeoJson,
    setoresGeoJson,
  };
}

async function fetchFromSnapshot(): Promise<ObservatoryData> {
  const [datasetRes, bairrosRes, setoresRes, analysesRes] = await Promise.all([
    fetch("/data/dataset_consolidado.json"),
    fetch("/data/salvador_bairros.geojson"),
    fetch("/data/target_setores.geojson"),
    fetch("/data/analyses_seed.json"),
  ]);

  if (!datasetRes.ok || !bairrosRes.ok || !setoresRes.ok || !analysesRes.ok) {
    throw new Error("Falha ao carregar snapshot local em /data/.");
  }

  const dataset = await datasetRes.json();
  const bairrosGeoJson = (await bairrosRes.json()) as GeoJSON.FeatureCollection;
  const setoresGeoJson = (await setoresRes.json()) as GeoJSON.FeatureCollection;
  const analyses = (await analysesRes.json()) as AnalysisItem[];

  const territories = dataset.territories as Territory[];
  const fontes = dataset.fontes as Fonte[];
  const indicadores = dataset.indicadores as Indicador[];

  const terMap = new Map(territories.map((t) => [t.codigo_ibge, t]));
  const fntMap = new Map(fontes.map((f) => [f.codigo, f]));
  const indMap = new Map(indicadores.map((i) => [i.codigo, i]));

  const observacoes: Observacao[] = (
    dataset.observacoes as Array<{
      territorio_codigo: string;
      indicador_codigo: string;
      fonte_codigo: string;
      ano: number;
      valor: number;
    }>
  ).map((o, idx) => {
    const t = terMap.get(o.territorio_codigo)!;
    const i = indMap.get(o.indicador_codigo)!;
    const f = fntMap.get(o.fonte_codigo)!;
    return {
      id: idx + 1,
      territorio_codigo: o.territorio_codigo,
      territorio_nome: t.nome,
      territorio_tipo: t.tipo,
      indicador_codigo: o.indicador_codigo,
      indicador_nome: i.nome,
      unidade: i.unidade,
      dimensao: i.dimensao,
      classificacao: i.classificacao,
      escala_geografica: i.escala_geografica,
      metodologia: i.metodologia,
      limitacoes: i.limitacoes,
      fonte_codigo: o.fonte_codigo,
      fonte_instituicao: f.instituicao,
      fonte_titulo: f.titulo,
      fonte_url: f.url,
      fonte_data_acesso: f.data_acesso,
      ano: o.ano,
      valor: o.valor,
    };
  });

  return {
    sourceMode: "snapshot",
    territories,
    fontes,
    indicadores,
    observacoes,
    analyses,
    epeBahia: dataset.epe_bahia_anual as EpeBahiaAnual[],
    bairrosGeoJson,
    setoresGeoJson,
  };
}

export async function loadObservatoryData(): Promise<ObservatoryData> {
  if (isSupabaseConfigured) {
    return fetchFromSupabase();
  }
  return fetchFromSnapshot();
}
