import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AlertTriangle } from "lucide-react";
import { TARGET_CODES } from "../services/observatoryService";
import type { ObservatoryData } from "../types/observatory";

interface EnergyScreenProps {
  data: ObservatoryData;
}

export function EnergyScreen({ data }: EnergyScreenProps) {
  const { epeBahia, observacoes } = data;
  const latest = epeBahia[epeBahia.length - 1];

  // Trajetoria IPEA IVS Global e Renda/Trabalho (Bahia vs Nordeste vs Brasil)
  const ivsYears = Array.from(
    new Set(observacoes.filter((o) => o.fonte_codigo === "IPEA_AVS").map((o) => o.ano))
  ).sort((a, b) => a - b);

  const ivsTrajectory = ivsYears.map((ano) => {
    const findVal = (ter: string, ind: string) =>
      observacoes.find(
        (o) => o.territorio_codigo === ter && o.indicador_codigo === ind && o.ano === ano
      )?.valor ?? null;
    return {
      ano,
      IVS_Bahia: findVal(TARGET_CODES.BAHIA, "ivs_global"),
      IVS_Nordeste: findVal(TARGET_CODES.NORDESTE, "ivs_global"),
      IVS_Brasil: findVal(TARGET_CODES.BRASIL, "ivs_global"),
      IVSRT_Bahia: findVal(TARGET_CODES.BAHIA, "ivs_renda_trabalho"),
      IVSIU_Bahia: findVal(TARGET_CODES.BAHIA, "ivs_infraestrutura_urbana"),
    };
  });

  return (
    <div className="section-stack">
      <div className="notice-banner warning">
        <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <strong>Restrição obrigatória de escala (EPE e IPEA):</strong> Todos os indicadores energéticos abaixo
          referem-se exclusivamente ao <strong>Estado da Bahia</strong> (Anuário EPE, 2011–2025) e aos recortes
          estadual/regional/nacional (IPEA AVS). Eles contextualizam o mercado elétrico baiano e a dinâmica da Tarifa
          Social, mas <strong>não</strong> representam consumo medido em Beiru/Tancredo Neves ou Pernambués.
        </div>
      </div>

      {latest && (
        <section className="grid-4">
          <article className="kpi-card">
            <span className="kpi-label">Consumidores Residenciais (Bahia • Dez/{latest.ano})</span>
            <div className="kpi-value">{latest.consumidores_dez_total.toLocaleString("pt-BR")}</div>
            <div className="kpi-meta">
              <span>Fonte: EPE • Escala: Estadual (BA)</span>
            </div>
          </article>
          <article className="kpi-card">
            <span className="kpi-label">Tarifa Social / Baixa Renda (Bahia • Dez/{latest.ano})</span>
            <div className="kpi-value">{latest.pct_baixa_renda_consumidores.toFixed(2)}%</div>
            <div className="kpi-compare">
              <span>{latest.consumidores_dez_baixa_renda.toLocaleString("pt-BR")} unidades consumidoras</span>
            </div>
            <div className="kpi-meta">
              <span>Indicador derivado • EPE</span>
            </div>
          </article>
          <article className="kpi-card">
            <span className="kpi-label">Consumo Médio Baixa Renda (Bahia • {latest.ano})</span>
            <div className="kpi-value">{latest.consumo_medio_kwh_mes_baixa_renda.toFixed(1)} kWh/mês</div>
            <div className="kpi-compare">
              <span>Convencional: {latest.consumo_medio_kwh_mes_convencional.toFixed(1)} kWh/mês</span>
            </div>
            <div className="kpi-meta">
              <span>Indicador derivado • EPE</span>
            </div>
          </article>
          <article className="kpi-card">
            <span className="kpi-label">Consumidores até 100 kWh/mês (Bahia • {latest.ano})</span>
            <div className="kpi-value">{latest.pct_consumidores_ate_100kwh.toFixed(2)}%</div>
            <div className="kpi-meta">
              <span>Proxy estadual de baixo consumo • EPE</span>
            </div>
          </article>
        </section>
      )}

      <section className="grid-2">
        <article className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Consumo Residencial na Bahia: Convencional vs. Baixa Renda (MWh)</h3>
              <p className="card-subtitle">Série histórica anual EPE (2011–2025) — Escala Estadual</p>
            </div>
            <span className="badge badge-observado">EPE • Bahia</span>
          </div>
          <div style={{ width: "100%", height: 310 }}>
            <ResponsiveContainer>
              <BarChart data={epeBahia}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="ano" tick={{ fontSize: 11 }} />
                <YAxis tickFormatter={(v) => `${(v / 1_000_000).toFixed(1)}M`} />
                <Tooltip formatter={(v: number) => `${Math.round(v).toLocaleString("pt-BR")} MWh`} />
                <Legend />
                <Bar
                  dataKey="consumo_convencional_mwh"
                  stackId="a"
                  name="Residencial Convencional (MWh)"
                  fill="#334155"
                />
                <Bar
                  dataKey="consumo_baixa_renda_mwh"
                  stackId="a"
                  name="Residencial Baixa Renda / Tarifa Social (MWh)"
                  fill="#d97706"
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Participação Tarifa Social (%) &amp; Consumo Médio Mensal (kWh)</h3>
              <p className="card-subtitle">Expansão da Tarifa Social na Bahia de 23,1% (2015) para 32,9% (2025)</p>
            </div>
            <span className="badge badge-derivado">EPE • Bahia</span>
          </div>
          <div style={{ width: "100%", height: 310 }}>
            <ResponsiveContainer>
              <LineChart data={epeBahia}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="ano" tick={{ fontSize: 11 }} />
                <YAxis yAxisId="left" unit="%" domain={[0, 50]} />
                <YAxis yAxisId="right" orientation="right" unit=" kWh" domain={[60, 150]} />
                <Tooltip />
                <Legend />
                <Line
                  yAxisId="left"
                  type="monotone"
                  dataKey="pct_baixa_renda_consumidores"
                  name="% UCs Baixa Renda"
                  stroke="#d97706"
                  strokeWidth={2.5}
                />
                <Line
                  yAxisId="right"
                  type="monotone"
                  dataKey="consumo_medio_kwh_mes_baixa_renda"
                  name="Média Baixa Renda (kWh/mês)"
                  stroke="#0d9488"
                  strokeWidth={2}
                />
                <Line
                  yAxisId="right"
                  type="monotone"
                  dataKey="consumo_medio_kwh_mes_convencional"
                  name="Média Convencional (kWh/mês)"
                  stroke="#334155"
                  strokeWidth={2}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </article>
      </section>

      <article className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Contextualização Social (IPEA): Índice de Vulnerabilidade Social (2000–2024)</h3>
            <p className="card-subtitle">
              Comparativo Bahia vs. Nordeste vs. Brasil — Escala estadual/regional/nacional (Ipeadata AVS)
            </p>
          </div>
          <span className="badge badge-escala">Escala: BA / NE / BR</span>
        </div>
        <div style={{ width: "100%", height: 300 }}>
          <ResponsiveContainer>
            <AreaChart data={ivsTrajectory}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="ano" tick={{ fontSize: 11 }} />
              <YAxis domain={[0, 0.7]} />
              <Tooltip formatter={(v: number) => (v !== null ? v.toFixed(3) : "—")} />
              <Legend />
              <Area type="monotone" dataKey="IVS_Bahia" name="IVS Global Bahia" stroke="#d97706" fill="#fef3c7" strokeWidth={2.5} />
              <Area type="monotone" dataKey="IVS_Nordeste" name="IVS Global Nordeste" stroke="#0d9488" fill="#ccfbf1" fillOpacity={0.35} strokeWidth={2} />
              <Area type="monotone" dataKey="IVS_Brasil" name="IVS Global Brasil" stroke="#334155" fill="#e2e8f0" fillOpacity={0.35} strokeWidth={2} />
              <Line type="monotone" dataKey="IVSRT_Bahia" name="IVS Renda & Trabalho (Bahia)" stroke="#dc2626" strokeDasharray="4 4" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </article>
    </div>
  );
}
