import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { TARGET_CODES } from "../services/observatoryService";
import type { ObservatoryData } from "../types/observatory";
import { classificacaoLabel, formatMetricValue, getObsValue } from "../utils/formatters";

interface ComparativeScreenProps {
  data: ObservatoryData;
  selectedDimensao: string;
}

export function ComparativeScreen({ data, selectedDimensao }: ComparativeScreenProps) {
  const { observacoes, indicadores } = data;

  const ibgeIndicators = indicadores.filter(
    (ind) =>
      ind.fonte_codigo === "IBGE_CENSO_2022" &&
      (selectedDimensao === "TODAS" || ind.dimensao === selectedDimensao)
  );

  const rendaChartData = [
    {
      metrica: "Renda média do responsável",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "renda_media_responsavel", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "renda_media_responsavel", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "renda_media_responsavel", 2022)?.valor ?? 0,
    },
    {
      metrica: "Renda mediana do responsável",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "renda_mediana_responsavel", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "renda_mediana_responsavel", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "renda_mediana_responsavel", 2022)?.valor ?? 0,
    },
  ];

  const coberturaChartData = [
    {
      indicador: "Água rede",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_agua_rede_geral", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_agua_rede_geral", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_agua_rede_geral", 2022)?.valor ?? 0,
    },
    {
      indicador: "Esgoto adeq.",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_esgoto_adequado", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_esgoto_adequado", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_esgoto_adequado", 2022)?.valor ?? 0,
    },
    {
      indicador: "Lixo adeq.",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_lixo_adequado", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_lixo_adequado", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_lixo_adequado", 2022)?.valor ?? 0,
    },
    {
      indicador: "Pavimentação",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_via_pavimentada", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_via_pavimentada", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_via_pavimentada", 2022)?.valor ?? 0,
    },
    {
      indicador: "Ilum. pública",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_iluminacao_publica", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_iluminacao_publica", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_iluminacao_publica", 2022)?.valor ?? 0,
    },
    {
      indicador: "Sem árvores",
      Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, "pct_sem_arborizacao", 2022)?.valor ?? 0,
      Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, "pct_sem_arborizacao", 2022)?.valor ?? 0,
      Salvador: getObsValue(observacoes, TARGET_CODES.SALVADOR, "pct_sem_arborizacao", 2022)?.valor ?? 0,
    },
  ];

  const ievsScenarios = [
    { codigo: "ievs_exploratorio", label: "Base (40/30/30)" },
    { codigo: "ievs_sens_igual", label: "Pesos Iguais (33/33/33)" },
    { codigo: "ievs_sens_renda", label: "Ênfase Renda (60/20/20)" },
    { codigo: "ievs_sens_urbano", label: "Ênfase Urbana (20/30/50)" },
  ];

  const ievsChartData = ievsScenarios.map((sc) => ({
    cenario: sc.label,
    Beiru: getObsValue(observacoes, TARGET_CODES.BEIRU, sc.codigo, 2022)?.valor ?? 0,
    Pernambues: getObsValue(observacoes, TARGET_CODES.PERNAMBUES, sc.codigo, 2022)?.valor ?? 0,
    IlhaDeMare: getObsValue(observacoes, "2927408162", sc.codigo, 2022)?.valor ?? 0,
    HortoFlorestal: getObsValue(observacoes, "2927408167", sc.codigo, 2022)?.valor ?? 0,
  }));

  return (
    <div className="section-stack">
      <section className="grid-2">
        <article className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Rendimento Nominal do Responsável (R$ — Censo 2022)</h3>
              <p className="card-subtitle">
                Média vs. mediana evidencia assimetria intrabairro e compressão em 1 salário mínimo (R$ 1.212)
              </p>
            </div>
            <span className="badge badge-observado">IBGE • 2022</span>
          </div>
          <div style={{ width: "100%", height: 300 }}>
            <ResponsiveContainer>
              <BarChart data={rendaChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="metrica" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip
                  formatter={(v: number) =>
                    v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" })
                  }
                />
                <Legend />
                <Bar dataKey="Beiru" name="Beiru / Tancredo Neves" fill="#d97706" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Pernambues" name="Pernambués" fill="#0d9488" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Salvador" name="Salvador (Município)" fill="#475569" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Infraestrutura Habitacional e Entorno Urbano (% — Censo 2022)</h3>
              <p className="card-subtitle">Comparação direta de cobertura e ausência de arborização entre territórios</p>
            </div>
            <span className="badge badge-derivado">IBGE • 2022</span>
          </div>
          <div style={{ width: "100%", height: 300 }}>
            <ResponsiveContainer>
              <BarChart data={coberturaChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="indicador" tick={{ fontSize: 11 }} />
                <YAxis unit="%" domain={[0, 100]} />
                <Tooltip formatter={(v: number) => `${v.toFixed(2)}%`} />
                <Legend />
                <Bar dataKey="Beiru" name="Beiru / Tancredo Neves" fill="#d97706" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Pernambues" name="Pernambués" fill="#0d9488" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Salvador" name="Salvador" fill="#64748b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>
      </section>

      <article className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">IEVS Exploratório &amp; Análise de Sensibilidade (169 Bairros de Salvador)</h3>
            <p className="card-subtitle">
              Índice exploratório não oficial combinando Renda, Habitação e Condições Urbanas/Térmicas sob 4 ponderações
            </p>
          </div>
          <span className="badge badge-proxy">Exploratório • Não oficial</span>
        </div>
        <div style={{ width: "100%", height: 300 }}>
          <ResponsiveContainer>
            <BarChart data={ievsChartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="cenario" tick={{ fontSize: 12 }} />
              <YAxis domain={[0, 1]} />
              <Tooltip formatter={(v: number) => v.toFixed(4)} />
              <Legend />
              <Bar dataKey="IlhaDeMare" name="Ilha de Maré (#1 maior)" fill="#dc2626" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Beiru" name="Beiru / Tancredo Neves (#77–84)" fill="#d97706" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Pernambues" name="Pernambués (#104–110)" fill="#0d9488" radius={[4, 4, 0, 0]} />
              <Bar dataKey="HortoFlorestal" name="Horto Florestal (#169 menor)" fill="#16a34a" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </article>

      <article className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Tabela Comparativa Completa — Diferenças Absolutas e Relativas (2022)</h3>
            <p className="card-subtitle">
              Comparação direta Beiru / Tancredo Neves vs. Pernambués e referência municipal de Salvador
            </p>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Dimensão</th>
                <th>Indicador</th>
                <th>Tipo</th>
                <th className="num">Beiru / Tancredo Neves</th>
                <th className="num">Pernambués</th>
                <th className="num">Diferença (Beiru - Pern.)</th>
                <th className="num">Salvador (Mun.)</th>
              </tr>
            </thead>
            <tbody>
              {ibgeIndicators.map((ind) => {
                const vBeiru = getObsValue(observacoes, TARGET_CODES.BEIRU, ind.codigo, 2022)?.valor;
                const vPerna = getObsValue(observacoes, TARGET_CODES.PERNAMBUES, ind.codigo, 2022)?.valor;
                const vSsa = getObsValue(observacoes, TARGET_CODES.SALVADOR, ind.codigo, 2022)?.valor;

                let diffLabel = "—";
                if (vBeiru !== undefined && vPerna !== undefined) {
                  const diff = vBeiru - vPerna;
                  const sign = diff > 0 ? "+" : "";
                  if (ind.unidade === "%") {
                    diffLabel = `${sign}${diff.toFixed(2)} p.p.`;
                  } else {
                    const pct = vPerna !== 0 ? ((diff / vPerna) * 100).toFixed(1) : "0.0";
                    diffLabel = `${sign}${formatMetricValue(diff, ind.unidade)} (${sign}${pct}%)`;
                  }
                }

                return (
                  <tr key={ind.codigo}>
                    <td>{ind.dimensao}</td>
                    <td>
                      <strong>{ind.nome}</strong>
                    </td>
                    <td>
                      <span className={`badge badge-${ind.classificacao}`}>
                        {classificacaoLabel(ind.classificacao)}
                      </span>
                    </td>
                    <td className="num">
                      <span className="badge badge-beiru">{formatMetricValue(vBeiru, ind.unidade)}</span>
                    </td>
                    <td className="num">
                      <span className="badge badge-perna">{formatMetricValue(vPerna, ind.unidade)}</span>
                    </td>
                    <td className="num">{diffLabel}</td>
                    <td className="num">{formatMetricValue(vSsa, ind.unidade)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </article>
    </div>
  );
}
