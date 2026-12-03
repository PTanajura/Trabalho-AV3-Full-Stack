import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AlertTriangle, Info } from "lucide-react";
import { TARGET_CODES } from "../services/observatoryService";
import type { Observacao, ObservatoryData } from "../types/observatory";
import { classificacaoLabel, formatMetricValue, getObsValue } from "../utils/formatters";

interface OverviewScreenProps {
  data: ObservatoryData;
  selectedBairro: string;
  selectedDimensao: string;
  selectedFonte: string;
  selectedClassificacao: string;
  selectedAno: string;
}

const HIGHLIGHT_CODES = [
  "pop_total",
  "domicilios_ocupados",
  "densidade_demografica",
  "renda_media_responsavel",
  "renda_mediana_responsavel",
  "pct_iluminacao_publica",
  "pct_sem_arborizacao",
  "ievs_exploratorio",
];

export function OverviewScreen({
  data,
  selectedBairro,
  selectedDimensao,
  selectedFonte,
  selectedClassificacao,
  selectedAno,
}: OverviewScreenProps) {
  const { observacoes, analyses } = data;
  const isBeiru = selectedBairro === TARGET_CODES.BEIRU;
  const focusName = isBeiru ? "Beiru / Tancredo Neves" : "Pernambués";
  const peerCode = isBeiru ? TARGET_CODES.PERNAMBUES : TARGET_CODES.BEIRU;
  const peerName = isBeiru ? "Pernambués" : "Beiru / Tancredo Neves";

  const cards = HIGHLIGHT_CODES.map((code) => {
    const obsFocus = getObsValue(observacoes, selectedBairro, code, 2022);
    const obsPeer = getObsValue(observacoes, peerCode, code, 2022);
    const obsSsa = getObsValue(observacoes, TARGET_CODES.SALVADOR, code, 2022);
    return { code, obsFocus, obsPeer, obsSsa };
  }).filter((c) => c.obsFocus);

  const radarIndicators = [
    { key: "pct_agua_rede_geral", label: "Água Rede" },
    { key: "pct_esgoto_adequado", label: "Esgoto Adeq." },
    { key: "pct_lixo_adequado", label: "Coleta Lixo" },
    { key: "pct_via_pavimentada", label: "Pavimentação" },
    { key: "pct_iluminacao_publica", label: "Ilum. Pública" },
    { key: "taxa_alfabetizacao_15_mais", label: "Alfabetização" },
  ];

  const radarData = radarIndicators.map((item) => ({
    dimensao: item.label,
    Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, item.key, 2022)?.valor ?? 0,
    Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, item.key, 2022)?.valor ?? 0,
    Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, item.key, 2022)?.valor ?? 0,
  }));

  const deficitData = [
    {
      indicador: "Sem arborização (entorno)",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_sem_arborizacao", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_sem_arborizacao", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_sem_arborizacao", 2022)?.valor ?? 0,
    },
    {
      indicador: "Déficit coleta de lixo",
      Beiru: Number((100 - (getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_lixo_adequado", 2022)?.valor ?? 100)).toFixed(2)),
      Pernambues: Number((100 - (getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_lixo_adequado", 2022)?.valor ?? 100)).toFixed(2)),
      Salvador: Number((100 - (getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_lixo_adequado", 2022)?.valor ?? 100)).toFixed(2)),
    },
    {
      indicador: "Déficit ilum. pública",
      Beiru: Number((100 - (getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_iluminacao_publica", 2022)?.valor ?? 100)).toFixed(2)),
      Pernambues: Number((100 - (getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_iluminacao_publica", 2022)?.valor ?? 100)).toFixed(2)),
      Salvador: Number((100 - (getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_iluminacao_publica", 2022)?.valor ?? 100)).toFixed(2)),
    },
    {
      indicador: "Déficit esgoto adequado",
      Beiru: Number((100 - (getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_esgoto_adequado", 2022)?.valor ?? 100)).toFixed(2)),
      Pernambues: Number((100 - (getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_esgoto_adequado", 2022)?.valor ?? 100)).toFixed(2)),
      Salvador: Number((100 - (getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_esgoto_adequado", 2022)?.valor ?? 100)).toFixed(2)),
    },
  ];

  // Observacoes filtradas para tabela exploratoria do bairro selecionado (e contexto estadual quando filtrado)
  const filteredObs: Observacao[] = observacoes.filter((o) => {
    const terMatch =
      o.territorio_codigo === selectedBairro ||
      (selectedFonte !== "IBGE_CENSO_2022" &&
        (o.territorio_codigo === TARGET_CODES.BAHIA || o.territorio_codigo === TARGET_CODES.SALVADOR));
    if (!terMatch) return false;
    if (selectedDimensao !== "TODAS" && o.dimensao !== selectedDimensao) return false;
    if (selectedFonte !== "TODAS" && o.fonte_codigo !== selectedFonte) return false;
    if (selectedClassificacao !== "TODAS" && o.classificacao !== selectedClassificacao) return false;
    if (selectedAno !== "TODOS" && String(o.ano) !== selectedAno) return false;
    return true;
  });

  return (
    <div className="section-stack">
      <div className="notice-banner info">
        <Info size={18} style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <strong>Foco territorial ativo: {focusName}</strong> — O IBGE Censo 2022 unifica oficialmente{" "}
          <em>Beiru / Tancredo Neves</em> sob o código <code>2927408018</code>. Indicadores do{" "}
          <strong>IPEA</strong> e da <strong>EPE</strong> referem-se às escalas estadual/regional/nacional e não são
          atribuídos diretamente aos bairros.
        </div>
      </div>

      <section className="grid-4" aria-label="Indicadores-chave">
        {cards.map(({ code, obsFocus, obsPeer, obsSsa }) => {
          if (!obsFocus) return null;
          return (
            <article className="kpi-card" key={code}>
              <div style={{ display: "flex", justifyContent: "space-between", gap: "0.5rem" }}>
                <span className="kpi-label">{obsFocus.indicador_nome}</span>
                <span className={`badge badge-${obsFocus.classificacao}`}>
                  {classificacaoLabel(obsFocus.classificacao)}
                </span>
              </div>
              <div className="kpi-value">{formatMetricValue(obsFocus.valor, obsFocus.unidade)}</div>
              <div className="kpi-compare">
                <span>
                  {peerName}:{" "}
                  <strong>{obsPeer ? formatMetricValue(obsPeer.valor, obsPeer.unidade) : "—"}</strong>
                </span>
                {obsSsa && (
                  <span>
                    • Salvador: <strong>{formatMetricValue(obsSsa.valor, obsSsa.unidade)}</strong>
                  </span>
                )}
              </div>
              <div className="kpi-meta">
                <span>Fonte: {obsFocus.fonte_instituicao}</span>
                <span>• Ano: {obsFocus.ano}</span>
                <span>• Escala: {obsFocus.escala_geografica}</span>
              </div>
            </article>
          );
        })}
      </section>

      <section className="grid-2">
        <article className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Perfil de Cobertura Habitacional, Urbana e Educacional (2022)</h3>
              <p className="card-subtitle">
                Fonte: IBGE Censo 2022 (% de cobertura em domicílios/entorno e alfabetização 15+)
              </p>
            </div>
            <span className="badge badge-escala">Escala: Bairro vs. Município</span>
          </div>
          <div style={{ width: "100%", height: 320 }}>
            <ResponsiveContainer>
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="dimensao" tick={{ fontSize: 12 }} />
                <PolarRadiusAxis domain={[85, 100]} tick={{ fontSize: 10 }} />
                <Radar name="Beiru / Tancredo Neves" dataKey="Beiru" stroke="#d97706" fill="#d97706" fillOpacity={0.25} />
                <Radar name="Pernambués" dataKey="Pernambues" stroke="#0d9488" fill="#0d9488" fillOpacity={0.22} />
                <Radar name="Salvador (Município)" dataKey="Salvador" stroke="#475569" fill="#475569" fillOpacity={0.08} />
                <Legend />
                <Tooltip formatter={(v: number) => `${v.toFixed(2)}%`} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Déficits Urbanos e Exposição Térmica no Entorno (2022)</h3>
              <p className="card-subtitle">
                Destaque para ausência de arborização (75,23% em Beiru/Tancredo Neves) e coleta de lixo em Pernambués
              </p>
            </div>
            <span className="badge badge-proxy">Inclui proxies de entorno</span>
          </div>
          <div style={{ width: "100%", height: 320 }}>
            <ResponsiveContainer>
              <BarChart data={deficitData} layout="vertical" margin={{ left: 20, right: 20 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" unit="%" />
                <YAxis type="category" dataKey="indicador" width={160} tick={{ fontSize: 12 }} />
                <Tooltip formatter={(v: number) => `${v.toFixed(2)}%`} />
                <Legend />
                <Bar dataKey="Beiru" name="Beiru / Tancredo Neves" fill="#d97706" radius={[0, 4, 4, 0]} />
                <Bar dataKey="Pernambues" name="Pernambués" fill="#0d9488" radius={[0, 4, 4, 0]} />
                <Bar dataKey="Salvador" name="Salvador" fill="#64748b" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>
      </section>

      <article className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">
              Consulta Estruturada por Filtros ({filteredObs.length} registros exibidos)
            </h3>
            <p className="card-subtitle">
              Registros consultados diretamente do modelo relacional (território, fonte, período e classificação)
            </p>
          </div>
        </div>
        <div className="table-wrap" style={{ maxHeight: 340, overflowY: "auto" }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Território</th>
                <th>Dimensão</th>
                <th>Indicador</th>
                <th>Classificação</th>
                <th>Fonte / Escala</th>
                <th className="num">Ano</th>
                <th className="num">Valor</th>
              </tr>
            </thead>
            <tbody>
              {filteredObs.slice(0, 80).map((o, idx) => (
                <tr key={`${o.territorio_codigo}-${o.indicador_codigo}-${o.ano}-${idx}`}>
                  <td>
                    <strong>{o.territorio_nome}</strong>
                  </td>
                  <td>{o.dimensao}</td>
                  <td>{o.indicador_nome}</td>
                  <td>
                    <span className={`badge badge-${o.classificacao}`}>
                      {classificacaoLabel(o.classificacao)}
                    </span>
                  </td>
                  <td>
                    {o.fonte_instituicao} <span style={{ color: "#64748b" }}>({o.escala_geografica})</span>
                  </td>
                  <td className="num">{o.ano}</td>
                  <td className="num">
                    <strong>{formatMetricValue(o.valor, o.unidade)}</strong>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>

      <section className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Síntese Analítica — Desafio Obrigatório (8 Questões + IEVS Exploratório)</h3>
            <p className="card-subtitle">
              Conclusões fundamentadas persistidas na tabela <code>analyses</code>, com explicitação de escala e limitações
            </p>
          </div>
        </div>
        <div className="notice-banner warning" style={{ marginBottom: "1rem" }}>
          <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <strong>Nota de rigor metodológico:</strong> baixa renda isoladamente não comprova pobreza energética
            familiar, e iluminação pública no entorno não mede continuidade nem qualidade do fornecimento elétrico
            residencial.
          </div>
        </div>
        <div className="grid-2">
          {analyses.map((a) => (
            <article
              key={a.ordem}
              className={`analysis-card ${a.categoria.includes("IEVS") ? "ievs" : ""}`}
            >
              <div style={{ display: "flex", justifyContent: "space-between", gap: "0.5rem", marginBottom: "0.35rem" }}>
                <span className="badge badge-escala">{a.escala_referencia}</span>
                <span style={{ fontSize: "0.74rem", color: "#64748b" }}>{a.categoria}</span>
              </div>
              <h4 style={{ fontSize: "0.95rem", marginBottom: "0.35rem" }}>{a.titulo}</h4>
              <p style={{ fontSize: "0.84rem", margin: "0 0 0.45rem", color: "#1e293b" }}>{a.descricao}</p>
              <p style={{ fontSize: "0.77rem", margin: 0, color: "#64748b" }}>
                <strong>Limitações:</strong> {a.limitacoes}
              </p>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
