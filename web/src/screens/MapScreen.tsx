import { useEffect, useMemo, useRef, useState } from "react";
import L from "leaflet";
import { Layers, LocateFixed } from "lucide-react";
import { TARGET_CODES } from "../services/observatoryService";
import type { ObservatoryData } from "../types/observatory";

interface MapScreenProps {
  data: ObservatoryData;
  selectedBairro: string;
}

type ThemeLayerKey =
  | "ievs_exploratorio"
  | "renda_mediana_responsavel"
  | "pct_sem_arborizacao"
  | "densidade_demografica"
  | "pct_iluminacao_publica"
  | "pct_lixo_adequado";

interface ThemeConfig {
  label: string;
  unit: string;
  invertScale: boolean; // true = valores menores sao piores (ex.: renda, iluminacao, lixo)
  breaks: [number, number, number, number];
}

const THEME_CONFIGS: Record<ThemeLayerKey, ThemeConfig> = {
  ievs_exploratorio: {
    label: "IEVS Exploratório (0–1, maior = maior vulnerabilidade)",
    unit: "",
    invertScale: false,
    breaks: [0.45, 0.55, 0.65, 0.75],
  },
  pct_sem_arborizacao: {
    label: "Entorno sem arborização (%, proxy de carga térmica)",
    unit: "%",
    invertScale: false,
    breaks: [45, 60, 70, 80],
  },
  densidade_demografica: {
    label: "Densidade demográfica (hab/km²)",
    unit: " hab/km²",
    invertScale: false,
    breaks: [5000, 10000, 16000, 22000],
  },
  renda_mediana_responsavel: {
    label: "Rendimento mediano do responsável (R$)",
    unit: " R$",
    invertScale: true,
    breaks: [1212, 1600, 2500, 4500],
  },
  pct_iluminacao_publica: {
    label: "Entorno com iluminação pública (%)",
    unit: "%",
    invertScale: true,
    breaks: [95, 97.5, 98.8, 99.5],
  },
  pct_lixo_adequado: {
    label: "Coleta adequada de lixo (%)",
    unit: "%",
    invertScale: true,
    breaks: [94, 96.5, 98, 99.2],
  },
};

const PALETTE = ["#fef08a", "#fdba74", "#f97316", "#dc2626", "#7f1d1d"];

function pickColor(val: number | undefined | null, cfg: ThemeConfig): string {
  if (val === undefined || val === null || Number.isNaN(val)) return "#cbd5e1";
  const b = cfg.breaks;
  let idx = 0;
  if (val > b[3]) idx = 4;
  else if (val > b[2]) idx = 3;
  else if (val > b[1]) idx = 2;
  else if (val > b[0]) idx = 1;
  return cfg.invertScale ? PALETTE[4 - idx] : PALETTE[idx];
}

export function MapScreen({ data, selectedBairro }: MapScreenProps) {
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const bairroLayerRef = useRef<L.GeoJSON | null>(null);
  const setorLayerRef = useRef<L.GeoJSON | null>(null);

  const [theme, setTheme] = useState<ThemeLayerKey>("ievs_exploratorio");
  const [showSetores, setShowSetores] = useState(true);
  const [clickedInfo, setClickedInfo] = useState<Record<string, unknown> | null>(null);

  const cfg = THEME_CONFIGS[theme];

  const legendItems = useMemo(() => {
    const b = cfg.breaks;
    const labels = [
      `≤ ${b[0].toLocaleString("pt-BR")}${cfg.unit}`,
      `${b[0].toLocaleString("pt-BR")} – ${b[1].toLocaleString("pt-BR")}${cfg.unit}`,
      `${b[1].toLocaleString("pt-BR")} – ${b[2].toLocaleString("pt-BR")}${cfg.unit}`,
      `${b[2].toLocaleString("pt-BR")} – ${b[3].toLocaleString("pt-BR")}${cfg.unit}`,
      `> ${b[3].toLocaleString("pt-BR")}${cfg.unit}`,
    ];
    return labels.map((lbl, i) => ({
      label: lbl,
      color: cfg.invertScale ? PALETTE[4 - i] : PALETTE[i],
    }));
  }, [cfg]);

  useEffect(() => {
    if (!mapContainerRef.current || mapInstanceRef.current) return;

    const map = L.map(mapContainerRef.current, {
      center: [-12.956, -38.458],
      zoom: 12,
    });

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors | Malha: IBGE Censo 2022",
      maxZoom: 18,
    }).addTo(map);

    mapInstanceRef.current = map;

    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;

    if (bairroLayerRef.current) {
      map.removeLayer(bairroLayerRef.current);
    }
    if (setorLayerRef.current) {
      map.removeLayer(setorLayerRef.current);
    }

    const bairroLayer = L.geoJSON(data.bairrosGeoJson, {
      style: (feature) => {
        const props = (feature?.properties ?? {}) as Record<string, unknown>;
        const cd = String(props.cd_bairro ?? "");
        const isBeiru = cd === TARGET_CODES.BEIRU;
        const isPerna = cd === TARGET_CODES.PERNAMBUES;
        const val = props[theme] as number | undefined;

        return {
          fillColor: pickColor(val, cfg),
          fillOpacity: isBeiru || isPerna ? 0.72 : 0.45,
          color: isBeiru ? "#b45309" : isPerna ? "#0f766e" : "#475569",
          weight: isBeiru || isPerna ? 3 : 0.9,
        };
      },
      onEachFeature: (feature, layer) => {
        const p = (feature.properties ?? {}) as Record<string, unknown>;
        const val = p[theme];
        const formatted =
          typeof val === "number" ? `${val.toLocaleString("pt-BR")}${cfg.unit}` : "Sem dado";
        layer.bindTooltip(
          `<strong>${p.nm_bairro}</strong><br/>${cfg.label.split("(")[0].trim()}: <b>${formatted}</b>`,
          { sticky: true }
        );
        layer.on("click", () => {
          setClickedInfo({ tipo: "Bairro", ...p });
        });
      },
    }).addTo(map);

    bairroLayerRef.current = bairroLayer;

    if (showSetores) {
      const setorLayer = L.geoJSON(data.setoresGeoJson, {
        style: (feature) => {
          const p = (feature?.properties ?? {}) as Record<string, unknown>;
          const isBeiru = p.cd_bairro === TARGET_CODES.BEIRU;
          const dens = Number(p.densidade_demografica ?? 0);
          return {
            fillColor: dens > 35000 ? "#991b1b" : dens > 20000 ? "#ea580c" : "#fbbf24",
            fillOpacity: 0.48,
            color: isBeiru ? "#78350f" : "#115e59",
            weight: 1.1,
            dashArray: "3 2",
          };
        },
        onEachFeature: (feature, layer) => {
          const p = (feature.properties ?? {}) as Record<string, unknown>;
          const fcu = p.nm_fcu ? `<br/>Comunidade/FCU: <b>${p.nm_fcu}</b>` : "";
          layer.bindTooltip(
            `<strong>Setor ${p.cd_setor}</strong> (${p.nm_bairro})<br/>Pop.: ${p.pop_total ?? "—"} | Dens.: ${p.densidade_demografica ?? "—"} hab/km²${fcu}`,
            { sticky: true }
          );
          layer.on("click", () => {
            setClickedInfo({ tipo: "Setor Censitário", ...p });
          });
        },
      }).addTo(map);

      setorLayerRef.current = setorLayer;
    }
  }, [data, theme, cfg, showSetores]);

  const zoomToTarget = (cdBairro: string | "ALL") => {
    const map = mapInstanceRef.current;
    if (!map) return;

    if (cdBairro === "ALL") {
      if (bairroLayerRef.current) {
        map.fitBounds(bairroLayerRef.current.getBounds(), { padding: [20, 20] });
      }
      return;
    }

    const matches = data.bairrosGeoJson.features.filter(
      (f) => String((f.properties as Record<string, unknown>)?.cd_bairro) === cdBairro
    );
    if (matches.length > 0) {
      const temp = L.geoJSON({ type: "FeatureCollection", features: matches } as GeoJSON.FeatureCollection);
      map.fitBounds(temp.getBounds(), { padding: [35, 35] });
    }
  };

  useEffect(() => {
    if (selectedBairro) {
      zoomToTarget(selectedBairro);
    }
  }, [selectedBairro]);

  return (
    <div className="section-stack">
      <div className="map-layout">
        <aside className="card" style={{ display: "flex", flexDirection: "column", gap: "0.95rem" }}>
          <div>
            <h3 className="card-title">Camadas e Controles</h3>
            <p className="card-subtitle">
              Limites oficiais IBGE (173 bairros) + 172 setores censitários dos territórios-alvo
            </p>
          </div>

          <div className="filter-group" style={{ flex: "none" }}>
            <label htmlFor="map-theme">Variável coroplética (bairros)</label>
            <select
              id="map-theme"
              value={theme}
              onChange={(e) => setTheme(e.target.value as ThemeLayerKey)}
            >
              {Object.entries(THEME_CONFIGS).map(([k, v]) => (
                <option key={k} value={k}>
                  {v.label}
                </option>
              ))}
            </select>
          </div>

          <label style={{ display: "flex", alignItems: "center", gap: "0.5rem", fontSize: "0.85rem", cursor: "pointer" }}>
            <input
              type="checkbox"
              checked={showSetores}
              onChange={(e) => setShowSetores(e.target.checked)}
            />
            <Layers size={16} />
            Exibir setores censitários de Beiru e Pernambués (172)
          </label>

          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem" }}>
            <button type="button" className="btn primary" onClick={() => zoomToTarget(TARGET_CODES.BEIRU)}>
              <LocateFixed size={14} /> Beiru/Tancredo Neves
            </button>
            <button type="button" className="btn primary" onClick={() => zoomToTarget(TARGET_CODES.PERNAMBUES)}>
              <LocateFixed size={14} /> Pernambués
            </button>
            <button type="button" className="btn" onClick={() => zoomToTarget("ALL")}>
              Salvador inteiro
            </button>
          </div>

          <div>
            <strong style={{ fontSize: "0.8rem" }}>Legenda — {cfg.label}</strong>
            <div className="legend-scale">
              {legendItems.map((it) => (
                <div className="legend-item" key={it.label}>
                  <span className="legend-swatch" style={{ background: it.color }} />
                  <span>{it.label}</span>
                </div>
              ))}
              <div className="legend-item">
                <span className="legend-swatch" style={{ background: "#cbd5e1" }} />
                <span>Dado suprimido/ausente</span>
              </div>
            </div>
          </div>

          {clickedInfo && (
            <div
              style={{
                background: "#f8fafc",
                border: "1px solid #cbd5e1",
                borderRadius: "0.55rem",
                padding: "0.75rem",
                fontSize: "0.8rem",
              }}
            >
              <div style={{ fontWeight: 700, marginBottom: "0.3rem" }}>
                {String(clickedInfo.tipo)}: {String(clickedInfo.nm_bairro ?? clickedInfo.cd_setor)}
              </div>
              {clickedInfo.cd_setor ? (
                <>
                  <div>Setor: <code>{String(clickedInfo.cd_setor)}</code></div>
                  <div>População: {Number(clickedInfo.pop_total ?? 0).toLocaleString("pt-BR")}</div>
                  <div>Domicílios ocupados: {Number(clickedInfo.domicilios_ocupados ?? 0).toLocaleString("pt-BR")}</div>
                  <div>Densidade: {String(clickedInfo.densidade_demografica ?? "—")} hab/km²</div>
                  {clickedInfo.nm_fcu ? <div>FCU: <strong>{String(clickedInfo.nm_fcu)}</strong></div> : null}
                </>
              ) : (
                <>
                  <div>População: {Number(clickedInfo.pop_total ?? 0).toLocaleString("pt-BR")}</div>
                  <div>Renda mediana: R$ {Number(clickedInfo.renda_mediana_responsavel ?? 0).toLocaleString("pt-BR")}</div>
                  <div>Sem arborização: {String(clickedInfo.pct_sem_arborizacao ?? "—")}%</div>
                  <div>Ilum. pública: {String(clickedInfo.pct_iluminacao_publica ?? "—")}%</div>
                  <div>IEVS exploratório: {String(clickedInfo.ievs_exploratorio ?? "—")}</div>
                </>
              )}
            </div>
          )}
        </aside>

        <div className="card" style={{ padding: "0.75rem" }}>
          <div ref={mapContainerRef} className="map-container" />
        </div>
      </div>
    </div>
  );
}
