import { useEffect, useMemo, useState } from "react";
import {
  BarChart3,
  BookOpen,
  Database,
  LayoutDashboard,
  Map as MapIcon,
  Zap,
} from "lucide-react";
import { FilterBar } from "./components/FilterBar";
import { ComparativeScreen } from "./screens/ComparativeScreen";
import { EnergyScreen } from "./screens/EnergyScreen";
import { MapScreen } from "./screens/MapScreen";
import { MethodologyScreen } from "./screens/MethodologyScreen";
import { OverviewScreen } from "./screens/OverviewScreen";
import { loadObservatoryData, TARGET_CODES } from "./services/observatoryService";
import type { ObservatoryData, ScreenId } from "./types/observatory";

const NAV_ITEMS: Array<{ id: ScreenId; label: string; icon: typeof LayoutDashboard }> = [
  { id: "visao-geral", label: "1. Visão Geral", icon: LayoutDashboard },
  { id: "comparativo", label: "2. Comparativo Territorial", icon: BarChart3 },
  { id: "mapa", label: "3. Mapa de Vulnerabilidade", icon: MapIcon },
  { id: "energetica", label: "4. Análise Energética (BA)", icon: Zap },
  { id: "metodologia", label: "5. Metodologia e Fontes", icon: BookOpen },
];

export function App() {
  const [data, setData] = useState<ObservatoryData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [screen, setScreen] = useState<ScreenId>("visao-geral");

  const [selectedBairro, setSelectedBairro] = useState<string>(TARGET_CODES.BEIRU);
  const [selectedDimensao, setSelectedDimensao] = useState<string>("TODAS");
  const [selectedFonte, setSelectedFonte] = useState<string>("TODAS");
  const [selectedClassificacao, setSelectedClassificacao] = useState<string>("TODAS");
  const [selectedAno, setSelectedAno] = useState<string>("TODOS");

  useEffect(() => {
    loadObservatoryData()
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : String(err)));
  }, []);

  const dimensoes = useMemo(() => {
    if (!data) return [];
    return Array.from(new Set(data.indicadores.map((i) => i.dimensao)));
  }, [data]);

  const anos = useMemo(() => {
    if (!data) return [];
    return Array.from(new Set(data.observacoes.map((o) => o.ano))).sort((a, b) => b - a);
  }, [data]);

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="topbar-row">
            <div>
              <div className="brand-eyebrow">SENAI CIMATEC • Desenvolvimento Fullstack (AV3)</div>
              <h1 className="brand-title">Observatório de Vulnerabilidade Socioenergética de Salvador</h1>
              <p className="brand-sub">
                Territórios foco: <strong>Beiru / Tancredo Neves</strong> e <strong>Pernambués</strong> • Fontes: IBGE
                (Censo 2022), IPEA (IVS) e EPE (Anuário)
              </p>
            </div>
            <div className={`status-pill ${data?.sourceMode === "supabase" ? "live" : "snapshot"}`}>
              <Database size={14} />
              {!data
                ? "Carregando base..."
                : data.sourceMode === "supabase"
                ? "Conectado ao Supabase (PostgreSQL)"
                : "Preview Local (aguardando VITE_SUPABASE_URL)"}
            </div>
          </div>

          <nav className="nav-tabs" aria-label="Telas do Observatório">
            {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                type="button"
                className={`nav-tab ${screen === id ? "active" : ""}`}
                onClick={() => setScreen(id)}
              >
                <Icon size={16} />
                {label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="main-content">
        {error && (
          <div className="notice-banner warning">
            <strong>Erro ao carregar os dados:</strong> {error}
          </div>
        )}

        {!data && !error && (
          <div className="card" style={{ textAlign: "center", padding: "3rem" }}>
            Carregando indicadores, séries temporais e malhas territoriais...
          </div>
        )}

        {data && (
          <>
            {(screen === "visao-geral" || screen === "comparativo" || screen === "metodologia") && (
              <FilterBar
                selectedBairro={selectedBairro}
                onSelectBairro={setSelectedBairro}
                selectedDimensao={selectedDimensao}
                onSelectDimensao={setSelectedDimensao}
                selectedFonte={selectedFonte}
                onSelectFonte={setSelectedFonte}
                selectedClassificacao={selectedClassificacao}
                onSelectClassificacao={setSelectedClassificacao}
                selectedAno={selectedAno}
                onSelectAno={setSelectedAno}
                dimensoes={dimensoes}
                fontes={data.fontes}
                anos={anos}
              />
            )}

            {screen === "visao-geral" && (
              <OverviewScreen
                data={data}
                selectedBairro={selectedBairro}
                selectedDimensao={selectedDimensao}
                selectedFonte={selectedFonte}
                selectedClassificacao={selectedClassificacao}
                selectedAno={selectedAno}
              />
            )}
            {screen === "comparativo" && (
              <ComparativeScreen data={data} selectedDimensao={selectedDimensao} />
            )}
            {screen === "mapa" && <MapScreen data={data} selectedBairro={selectedBairro} />}
            {screen === "energetica" && <EnergyScreen data={data} />}
            {screen === "metodologia" && (
              <MethodologyScreen
                data={data}
                selectedDimensao={selectedDimensao}
                selectedFonte={selectedFonte}
                selectedClassificacao={selectedClassificacao}
              />
            )}
          </>
        )}
      </main>

      <footer className="footer">
        Observatório de Vulnerabilidade Socioenergética de Salvador • Equipe: Eric Carneiro, Henrique Vieira, João
        Pedro Simas e Pedro Tanajura • Dados oficiais IBGE, IPEA e EPE.
      </footer>
    </div>
  );
}

export default App;
