import { TARGET_CODES } from "../services/observatoryService";
import type { ClassificacaoIndicador, Fonte } from "../types/observatory";

interface FilterBarProps {
  selectedBairro: string;
  onSelectBairro: (v: string) => void;
  selectedDimensao: string;
  onSelectDimensao: (v: string) => void;
  selectedFonte: string;
  onSelectFonte: (v: string) => void;
  selectedClassificacao: string;
  onSelectClassificacao: (v: string) => void;
  selectedAno: string;
  onSelectAno: (v: string) => void;
  dimensoes: string[];
  fontes: Fonte[];
  anos: number[];
}

export function FilterBar({
  selectedBairro,
  onSelectBairro,
  selectedDimensao,
  onSelectDimensao,
  selectedFonte,
  onSelectFonte,
  selectedClassificacao,
  onSelectClassificacao,
  selectedAno,
  onSelectAno,
  dimensoes,
  fontes,
  anos,
}: FilterBarProps) {
  return (
    <section className="filter-bar" aria-label="Filtros analíticos">
      <div className="filter-group">
        <label htmlFor="f-bairro">Bairro em foco</label>
        <select id="f-bairro" value={selectedBairro} onChange={(e) => onSelectBairro(e.target.value)}>
          <option value={TARGET_CODES.BEIRU}>Beiru / Tancredo Neves (IBGE 2927408018)</option>
          <option value={TARGET_CODES.PERNAMBUES}>Pernambués (IBGE 2927408117)</option>
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="f-dimensao">Dimensão</label>
        <select id="f-dimensao" value={selectedDimensao} onChange={(e) => onSelectDimensao(e.target.value)}>
          <option value="TODAS">Todas as dimensões</option>
          {dimensoes.map((d) => (
            <option key={d} value={d}>
              {d}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="f-fonte">Fonte oficial</label>
        <select id="f-fonte" value={selectedFonte} onChange={(e) => onSelectFonte(e.target.value)}>
          <option value="TODAS">Todas (IBGE, IPEA, EPE)</option>
          {fontes.map((f) => (
            <option key={f.codigo} value={f.codigo}>
              {f.instituicao} — {f.codigo}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="f-classif">Classificação</label>
        <select
          id="f-classif"
          value={selectedClassificacao}
          onChange={(e) => onSelectClassificacao(e.target.value as ClassificacaoIndicador | "TODAS")}
        >
          <option value="TODAS">Todas</option>
          <option value="observado">Dado observado</option>
          <option value="derivado">Indicador derivado</option>
          <option value="proxy">Proxy / estimativa</option>
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="f-ano">Ano de referência</label>
        <select id="f-ano" value={selectedAno} onChange={(e) => onSelectAno(e.target.value)}>
          <option value="TODOS">Todos os anos disponíveis</option>
          {anos.map((a) => (
            <option key={a} value={String(a)}>
              {a}
            </option>
          ))}
        </select>
      </div>
    </section>
  );
}
