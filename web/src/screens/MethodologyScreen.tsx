import { ExternalLink, ShieldAlert } from "lucide-react";
import type { ObservatoryData } from "../types/observatory";
import { classificacaoLabel } from "../utils/formatters";

interface MethodologyScreenProps {
  data: ObservatoryData;
  selectedDimensao: string;
  selectedFonte: string;
  selectedClassificacao: string;
}

export function MethodologyScreen({
  data,
  selectedDimensao,
  selectedFonte,
  selectedClassificacao,
}: MethodologyScreenProps) {
  const { fontes, indicadores } = data;

  const filteredInds = indicadores.filter((ind) => {
    if (selectedDimensao !== "TODAS" && ind.dimensao !== selectedDimensao) return false;
    if (selectedFonte !== "TODAS" && ind.fonte_codigo !== selectedFonte) return false;
    if (selectedClassificacao !== "TODAS" && ind.classificacao !== selectedClassificacao) return false;
    return true;
  });

  return (
    <div className="section-stack">
      <div className="notice-banner info">
        <ShieldAlert size={18} style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <strong>Equivalência geográfica e rastreabilidade:</strong> No Censo 2022 do IBGE,{" "}
          <strong>Beiru / Tancredo Neves</strong> forma um território único oficial (<code>2927408018</code>,
          subdistrito São Caetano), comparado diretamente com <strong>Pernambués</strong> (<code>2927408117</code>) e{" "}
          <strong>Salvador</strong> (<code>2927408</code>). Dados de <strong>IPEA</strong> e <strong>EPE</strong>{" "}
          permanecem estritamente em suas escalas originais (Estado da Bahia / Região / Brasil).
        </div>
      </div>

      <article className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Fontes Oficiais e Arquivos Utilizados</h3>
            <p className="card-subtitle">Metadados cadastrados na tabela <code>fontes</code> do PostgreSQL/Supabase</p>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Código</th>
                <th>Instituição</th>
                <th>Título / Conjunto de Dados</th>
                <th>Escala Disponível</th>
                <th>Acesso</th>
                <th>Link Oficial</th>
              </tr>
            </thead>
            <tbody>
              {fontes.map((f) => (
                <tr key={f.codigo}>
                  <td><code>{f.codigo}</code></td>
                  <td><strong>{f.instituicao}</strong></td>
                  <td>{f.titulo}</td>
                  <td>{f.escala_padrao}</td>
                  <td>{f.data_acesso}</td>
                  <td>
                    <a
                      href={f.url}
                      target="_blank"
                      rel="noreferrer"
                      style={{ display: "inline-flex", alignItems: "center", gap: 4, color: "#1d4ed8" }}
                    >
                      Acessar <ExternalLink size={13} />
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>

      <article className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Dicionário Completo de Indicadores ({filteredInds.length} exibidos)</h3>
            <p className="card-subtitle">
              Classificação explícita (observado, derivado ou proxy), fórmula/variáveis oficiais e limitações
            </p>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Código</th>
                <th>Nome &amp; Descrição</th>
                <th>Dimensão</th>
                <th>Classificação</th>
                <th>Unidade / Escala</th>
                <th>Fórmula / Metodologia</th>
                <th>Limitações</th>
              </tr>
            </thead>
            <tbody>
              {filteredInds.map((ind) => (
                <tr key={ind.codigo}>
                  <td><code>{ind.codigo}</code></td>
                  <td>
                    <strong>{ind.nome}</strong>
                    <div style={{ fontSize: "0.78rem", color: "#475569", marginTop: 2 }}>{ind.descricao}</div>
                  </td>
                  <td>{ind.dimensao}</td>
                  <td>
                    <span className={`badge badge-${ind.classificacao}`}>
                      {classificacaoLabel(ind.classificacao)}
                    </span>
                  </td>
                  <td>
                    <div><strong>{ind.unidade}</strong></div>
                    <div style={{ fontSize: "0.76rem", color: "#64748b" }}>{ind.escala_geografica}</div>
                  </td>
                  <td><code>{ind.metodologia}</code></td>
                  <td style={{ fontSize: "0.8rem", color: "#475569" }}>{ind.limitacoes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>
    </div>
  );
}
