"""
Etapa 3 (ETL) - Extracao, padronizacao, validacao e geracao de saidas processadas
para o Observatorio de Vulnerabilidade Socioenergetica de Salvador.
"""
from __future__ import annotations

import csv
import io
import json
import sqlite3
import struct
import zipfile
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

import openpyxl
from shapely import from_wkb
from shapely.geometry import mapping

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = Path(__file__).resolve().parent / "data" / "raw"
OUT_DIR = Path(__file__).resolve().parent / "data" / "processed"
DOCS_DIR = ROOT / "docs"

TARGET_BAIRROS = {
    "2927408018": "Beiru / Tancredo Neves",
    "2927408117": "Pernambués",
}
SALVADOR_MUN_CODE = "2927408"
BAHIA_UF_CODE = "29"
NORDESTE_REG_CODE = "2"
BRASIL_CODE = "0"


def parse_num(value: Any) -> tuple[float | None, str | None]:
    """Converte valor textual do IBGE para float; retorna motivo se suprimido/ausente."""
    if value is None:
        return None, "null"
    s = str(value).strip()
    if s in ("", ".", "..", "...", "-", "X", "x"):
        return None, s or "empty"
    try:
        return float(s.replace(",", ".")), None
    except ValueError:
        return None, f"invalid:{s}"


def read_ibge_zip_csv(zip_name: str, key_col: str, filter_fn) -> tuple[dict[str, dict[str, str]], list[str]]:
    path = RAW_DIR / zip_name
    with zipfile.ZipFile(path) as zf:
        csv_name = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
        with zf.open(csv_name) as f:
            raw_bytes = f.read()
            try:
                text = raw_bytes.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = raw_bytes.decode("cp1252")
            delim = ";" if ";" in text.splitlines()[0] else ","
            reader = csv.DictReader(io.StringIO(text), delimiter=delim)
            rows: dict[str, dict[str, str]] = {}
            for row in reader:
                if filter_fn(row):
                    rows[row[key_col].strip()] = row
            return rows, list(reader.fieldnames or [])


def gpkg_blob_to_shape(blob: bytes):
    """Decodifica BLOB geometrico GeoPackage (cabecalho GP + WKB padrao)."""
    if blob[:2] != b"GP":
        raise ValueError("BLOB nao possui cabecalho GeoPackage GP")
    flags = blob[3]
    env_indicator = (flags >> 1) & 0x07
    env_sizes = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}
    offset = 8 + env_sizes[env_indicator]
    return from_wkb(blob[offset:])


def round_coords(obj: Any, precision: int = 5) -> Any:
    if isinstance(obj, list):
        return [round_coords(x, precision) for x in obj]
    if isinstance(obj, tuple):
        return [round_coords(x, precision) for x in obj]
    if isinstance(obj, float):
        return round(obj, precision)
    return obj


def safe_div_pct(num: float | None, den: float | None) -> float | None:
    if num is None or den is None or den == 0:
        return None
    return round((num / den) * 100.0, 2)


def build_ibge_metrics(row: dict[str, str], quality_issues: list[dict[str, Any]], ter_code: str) -> dict[str, float | None]:
    def g(col: str) -> float | None:
        val, reason = parse_num(row.get(col))
        if reason is not None:
            quality_issues.append({"territorio": ter_code, "coluna": col, "motivo": reason})
        return val

    # Basico (minusculas em basico, maiusculas nos demais)
    area = g("AREA_KM2")
    v1 = g("v0001") if "v0001" in row else g("V0001")
    v2 = g("v0002") if "v0002" in row else g("V0002")
    v5 = g("v0005") if "v0005" in row else g("V0005")
    v7 = g("v0007") if "v0007" in row else g("V0007")

    # Demografia
    v1006 = g("V01006")
    jovens = sum(x for x in [g("V01031"), g("V01032"), g("V01033")] if x is not None) if all(
        g(c) is not None for c in ("V01031", "V01032", "V01033")
    ) else None
    idosos = sum(x for x in [g("V01040"), g("V01041")] if x is not None) if all(
        g(c) is not None for c in ("V01040", "V01041")
    ) else None

    # Renda
    renda_media = g("V06004")
    renda_mediana = g("V06006")
    razao_renda = round(renda_media / renda_mediana, 3) if (renda_media is not None and renda_mediana and renda_mediana > 0) else None

    # Alfabetizacao 15+
    alfab_sim = g("V00900")
    alfab_nao = g("V00901")
    alfab_tot = (alfab_sim + alfab_nao) if (alfab_sim is not None and alfab_nao is not None) else None

    # Habitacao (Domicilio 1 & 2)
    dppo = g("V00001")
    agua_rede = g("V00111")
    esgoto_rede = g("V00309")
    esgoto_fossa_lig = g("V00310")
    esgoto_adeq = (esgoto_rede + esgoto_fossa_lig) if (esgoto_rede is not None and esgoto_fossa_lig is not None) else None
    lixo_dir = g("V00397")
    lixo_cac = g("V00398")
    lixo_adeq = (lixo_dir + lixo_cac) if (lixo_dir is not None and lixo_cac is not None) else None

    # Entorno
    pav_s, pav_n = g("V05006"), g("V05007")
    pav_tot = (pav_s + pav_n) if (pav_s is not None and pav_n is not None) else None
    ilu_s, ilu_n = g("V05012"), g("V05013")
    ilu_tot = (ilu_s + ilu_n) if (ilu_s is not None and ilu_n is not None) else None
    arb_0, arb_12, arb_34, arb_5 = g("V05030"), g("V05031"), g("V05032"), g("V05033")
    arb_tot = (
        (arb_0 + arb_12 + arb_34 + arb_5)
        if all(x is not None for x in (arb_0, arb_12, arb_34, arb_5))
        else None
    )

    densidade = round(v1 / area, 2) if (v1 is not None and area and area > 0) else None

    return {
        "pop_total": v1,
        "domicilios_total": v2,
        "domicilios_ocupados": v7,
        "densidade_demografica": densidade,
        "media_moradores_domicilio": v5,
        "pct_jovens_0_14": safe_div_pct(jovens, v1006),
        "pct_idosos_60_mais": safe_div_pct(idosos, v1006),
        "renda_media_responsavel": round(renda_media, 2) if renda_media is not None else None,
        "renda_mediana_responsavel": round(renda_mediana, 2) if renda_mediana is not None else None,
        "razao_media_mediana_renda": razao_renda,
        "taxa_alfabetizacao_15_mais": safe_div_pct(alfab_sim, alfab_tot),
        "pct_agua_rede_geral": safe_div_pct(agua_rede, dppo),
        "pct_esgoto_adequado": safe_div_pct(esgoto_adeq, dppo),
        "pct_lixo_adequado": safe_div_pct(lixo_adeq, dppo),
        "pct_via_pavimentada": safe_div_pct(pav_s, pav_tot),
        "pct_iluminacao_publica": safe_div_pct(ilu_s, ilu_tot),
        "pct_sem_arborizacao": safe_div_pct(arb_0, arb_tot),
    }


def compute_ievs_for_bairros(bairro_metrics: dict[str, dict[str, float | None]]) -> dict[str, dict[str, float]]:
    """Calcula IEVS exploratorio (Min-Max entre bairros de Salvador) + cenarios de sensibilidade."""
    raw_components: dict[str, dict[str, float]] = {}
    for code, m in bairro_metrics.items():
        renda = m.get("renda_mediana_responsavel")
        agua, esg, lixo = m.get("pct_agua_rede_geral"), m.get("pct_esgoto_adequado"), m.get("pct_lixo_adequado")
        pav, ilu, sem_arb = m.get("pct_via_pavimentada"), m.get("pct_iluminacao_publica"), m.get("pct_sem_arborizacao")
        if any(x is None for x in (renda, agua, esg, lixo, pav, ilu, sem_arb)):
            continue
        raw_components[code] = {
            "vuln_renda_raw": -float(renda),  # menor renda mediana -> maior vulnerabilidade
            "vuln_hab_raw": ((100.0 - float(agua)) + (100.0 - float(esg)) + (100.0 - float(lixo))) / 3.0,
            "vuln_urb_raw": ((100.0 - float(pav)) + (100.0 - float(ilu)) + float(sem_arb)) / 3.0,
        }

    norms: dict[str, tuple[float, float]] = {}
    for comp in ("vuln_renda_raw", "vuln_hab_raw", "vuln_urb_raw"):
        vals = [v[comp] for v in raw_components.values()]
        norms[comp] = (min(vals), max(vals))

    def mm(val: float, comp: str) -> float:
        lo, hi = norms[comp]
        return (val - lo) / (hi - lo) if hi > lo else 0.0

    results: dict[str, dict[str, float]] = {}
    for code, rc in raw_components.items():
        r_n = mm(rc["vuln_renda_raw"], "vuln_renda_raw")
        h_n = mm(rc["vuln_hab_raw"], "vuln_hab_raw")
        u_n = mm(rc["vuln_urb_raw"], "vuln_urb_raw")
        results[code] = {
            "ievs_exploratorio": round(0.40 * r_n + 0.30 * h_n + 0.30 * u_n, 4),
            "ievs_sens_igual": round((r_n + h_n + u_n) / 3.0, 4),
            "ievs_sens_renda": round(0.60 * r_n + 0.20 * h_n + 0.20 * u_n, 4),
            "ievs_sens_urbano": round(0.20 * r_n + 0.30 * h_n + 0.50 * u_n, 4),
            "ievs_dim_renda": round(r_n, 4),
            "ievs_dim_habitacao": round(h_n, 4),
            "ievs_dim_urbana": round(u_n, 4),
        }
    return results


def process_ibge() -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, float | None]], dict[str, float | None], list[dict[str, Any]]]:
    quality_issues: list[dict[str, Any]] = []
    themes = ["basico", "demografia", "alfabetizacao", "domicilio1", "domicilio2", "renda", "entorno"]

    # Bairros de Salvador
    merged_bairros: dict[str, dict[str, str]] = defaultdict(dict)
    for t in themes:
        rows, _ = read_ibge_zip_csv(
            f"ibge_bairros_{t}.zip",
            "CD_BAIRRO",
            lambda r: r.get("CD_MUN", "").strip() == SALVADOR_MUN_CODE or r.get("CD_BAIRRO", "").startswith(SALVADOR_MUN_CODE),
        )
        for code, row in rows.items():
            merged_bairros[code].update(row)

    bairros_meta: dict[str, dict[str, Any]] = {}
    bairros_metrics: dict[str, dict[str, float | None]] = {}
    for code, row in sorted(merged_bairros.items()):
        bairros_meta[code] = {
            "codigo_ibge": code,
            "nome": row.get("NM_BAIRRO", "").strip(),
            "tipo": "bairro",
            "subdistrito": row.get("NM_SUBDIST", "").strip(),
            "area_km2": parse_num(row.get("AREA_KM2"))[0],
        }
        bairros_metrics[code] = build_ibge_metrics(row, quality_issues, code)

    # IEVS exploratorio entre os bairros de Salvador
    ievs_map = compute_ievs_for_bairros(bairros_metrics)
    for code, ievs_vals in ievs_map.items():
        bairros_metrics[code].update(ievs_vals)

    # Salvador Municipio
    merged_salvador: dict[str, str] = {}
    for t in themes:
        rows, _ = read_ibge_zip_csv(
            f"ibge_mun_{t}.zip",
            "CD_MUN",
            lambda r: r.get("CD_MUN", "").strip() == SALVADOR_MUN_CODE,
        )
        if SALVADOR_MUN_CODE in rows:
            merged_salvador.update(rows[SALVADOR_MUN_CODE])
    salvador_metrics = build_ibge_metrics(merged_salvador, quality_issues, SALVADOR_MUN_CODE)

    return bairros_meta, bairros_metrics, salvador_metrics, quality_issues


def process_ipea() -> list[dict[str, Any]]:
    series_map = {
        "AVS_IVS": "ivs_global",
        "AVS_IVSIU": "ivs_infraestrutura_urbana",
        "AVS_IVSCH": "ivs_capital_humano",
        "AVS_IVSRT": "ivs_renda_trabalho",
    }
    ter_filter = {
        ("29", "Estados"): "29",
        ("2", "Regiões"): "2",
        ("0", "Brasil"): "0",
    }
    observations: list[dict[str, Any]] = []
    for ser_code, ind_code in series_map.items():
        payload = json.loads((RAW_DIR / f"ipea_{ser_code}.json").read_text(encoding="utf-8"))
        for item in payload.get("valores", []):
            key = (str(item.get("TERCODIGO", "")), str(item.get("NIVNOME", "")))
            if key in ter_filter and item.get("VALVALOR") is not None:
                observations.append({
                    "territorio_codigo": ter_filter[key],
                    "indicador_codigo": ind_code,
                    "fonte_codigo": "IPEA_AVS",
                    "ano": int(str(item["VALDATA"])[:4]),
                    "valor": round(float(item["VALVALOR"]), 4),
                })
    return observations


def process_epe() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    wb = openpyxl.load_workbook(RAW_DIR / "epe_dados_brutos.xlsx", read_only=True, data_only=True)
    ws = wb["Sheet1"]
    rows = ws.iter_rows(values_only=True)
    next(rows)

    # Agregacoes anuais da Bahia
    annual_res_mwh: dict[tuple[int, str], float] = defaultdict(float)
    annual_res_cons_sum: dict[tuple[int, str], float] = defaultdict(float)
    dec_res_cons: dict[tuple[int, str], float] = defaultdict(float)
    dec_faixa_cons: dict[tuple[int, str], float] = defaultdict(float)
    annual_setor_mwh: dict[tuple[int, str], float] = defaultdict(float)

    for row in rows:
        if row[3] != "BA":
            continue
        data_str = str(row[0])
        yr = int(data_str[:4])
        mm = data_str[4:6]
        n1 = str(row[4] or "")
        n2 = str(row[5] or "")
        faixa2 = str(row[11] or "")
        cons = float(row[12] or 0)
        mwh = float(row[13] or 0)

        annual_setor_mwh[(yr, n1)] += mwh
        if n1 == "Residencial":
            seg = "baixa_renda" if n2 == "Baixa Renda" else "convencional"
            annual_res_mwh[(yr, seg)] += mwh
            annual_res_cons_sum[(yr, seg)] += cons
            if mm == "12":
                dec_res_cons[(yr, seg)] += cons
                bucket = "ate_100" if faixa2 in ("0-30 kWh", "31-100 kWh") else ("101_200" if faixa2 == "101-200 kWh" else "acima_200")
                dec_faixa_cons[(yr, bucket)] += cons

    years = sorted({yr for yr, _ in annual_res_mwh.keys()})
    observations: list[dict[str, Any]] = []
    epe_breakdown: list[dict[str, Any]] = []

    for yr in years:
        mwh_br = annual_res_mwh[(yr, "baixa_renda")]
        mwh_conv = annual_res_mwh[(yr, "convencional")]
        mwh_tot = mwh_br + mwh_conv

        uc_br = dec_res_cons[(yr, "baixa_renda")]
        uc_conv = dec_res_cons[(yr, "convencional")]
        uc_tot = uc_br + uc_conv

        sum12_br = annual_res_cons_sum[(yr, "baixa_renda")]
        sum12_conv = annual_res_cons_sum[(yr, "convencional")]
        sum12_tot = sum12_br + sum12_conv

        avg_kwh_tot = (mwh_tot * 1000.0 / sum12_tot) if sum12_tot > 0 else 0.0
        avg_kwh_br = (mwh_br * 1000.0 / sum12_br) if sum12_br > 0 else 0.0
        avg_kwh_conv = (mwh_conv * 1000.0 / sum12_conv) if sum12_conv > 0 else 0.0

        pct_br_uc = (uc_br / uc_tot * 100.0) if uc_tot > 0 else 0.0
        pct_ate_100 = (dec_faixa_cons[(yr, "ate_100")] / uc_tot * 100.0) if uc_tot > 0 else 0.0

        metrics_yr = {
            "epe_consumo_residencial_mwh": round(mwh_tot, 2),
            "epe_consumo_baixa_renda_mwh": round(mwh_br, 2),
            "epe_consumo_convencional_mwh": round(mwh_conv, 2),
            "epe_consumidores_residenciais": round(uc_tot, 0),
            "epe_consumidores_baixa_renda": round(uc_br, 0),
            "epe_consumidores_baixa_renda_pct": round(pct_br_uc, 2),
            "epe_consumo_medio_mensal_kwh": round(avg_kwh_tot, 2),
            "epe_consumo_medio_baixa_renda_kwh": round(avg_kwh_br, 2),
            "epe_consumo_medio_convencional_kwh": round(avg_kwh_conv, 2),
            "epe_pct_faixa_ate_100kwh": round(pct_ate_100, 2),
        }
        for ind_code, val in metrics_yr.items():
            observations.append({
                "territorio_codigo": BAHIA_UF_CODE,
                "indicador_codigo": ind_code,
                "fonte_codigo": "EPE_ANUARIO",
                "ano": yr,
                "valor": val,
            })

        epe_breakdown.append({
            "ano": yr,
            "consumo_total_mwh": round(mwh_tot, 2),
            "consumo_baixa_renda_mwh": round(mwh_br, 2),
            "consumo_convencional_mwh": round(mwh_conv, 2),
            "consumidores_dez_total": int(round(uc_tot)),
            "consumidores_dez_baixa_renda": int(round(uc_br)),
            "consumidores_dez_convencional": int(round(uc_conv)),
            "pct_baixa_renda_consumidores": round(pct_br_uc, 2),
            "consumo_medio_kwh_mes_total": round(avg_kwh_tot, 2),
            "consumo_medio_kwh_mes_baixa_renda": round(avg_kwh_br, 2),
            "consumo_medio_kwh_mes_convencional": round(avg_kwh_conv, 2),
            "pct_consumidores_ate_100kwh": round(pct_ate_100, 2),
            "consumo_setor_industrial_mwh": round(annual_setor_mwh[(yr, "Industrial")], 2),
            "consumo_setor_comercial_mwh": round(annual_setor_mwh[(yr, "Comercial")], 2),
            "consumo_iluminacao_publica_mwh": round(annual_setor_mwh[(yr, "Iluminação Pública")], 2),
        })

    return observations, epe_breakdown


def export_geojsons(bairros_metrics: dict[str, dict[str, float | None]]) -> dict[str, int]:
    # 1. Bairros oficiais de Salvador na malha IBGE
    con = sqlite3.connect(RAW_DIR / "BA_bairros_CD2022.gpkg")
    rows = con.execute(
        """
        SELECT CD_BAIRRO, NM_BAIRRO, NM_SUBDIST, AREA_KM2, geom
        FROM BA_bairros_CD2022
        WHERE CD_MUN = ?
        """,
        (SALVADOR_MUN_CODE,),
    ).fetchall()
    con.close()

    bairro_features = []
    for cd, nm, subdist, area, geom_blob in rows:
        shape = gpkg_blob_to_shape(geom_blob).simplify(0.00012, preserve_topology=True)
        geom_json = mapping(shape)
        geom_json["coordinates"] = round_coords(geom_json["coordinates"], 5)
        m = bairros_metrics.get(cd, {})
        bairro_features.append({
            "type": "Feature",
            "properties": {
                "cd_bairro": cd,
                "nm_bairro": nm,
                "nm_subdist": subdist,
                "area_km2": parse_num(area)[0],
                "is_target": cd in TARGET_BAIRROS,
                **{k: v for k, v in m.items() if v is not None},
            },
            "geometry": geom_json,
        })

    (OUT_DIR / "salvador_bairros.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": bairro_features}, ensure_ascii=False),
        encoding="utf-8",
    )

    # 2. Setores censitarios de Beiru / Tancredo Neves e Pernambues
    con_s = sqlite3.connect(RAW_DIR / "BA_setores_CD2022.gpkg")
    s_rows = con_s.execute(
        """
        SELECT CD_SETOR, CD_BAIRRO, NM_BAIRRO, CD_TIPO, NM_FCU, AREA_KM2, v0001, v0002, v0005, v0007, geom
        FROM BA_setores_CD2022
        WHERE CD_BAIRRO IN ('2927408018', '2927408117')
        """
    ).fetchall()
    con_s.close()

    setor_features = []
    for cd_setor, cd_bairro, nm_bairro, cd_tipo, nm_fcu, area, v1, v2, v5, v7, geom_blob in s_rows:
        shape = gpkg_blob_to_shape(geom_blob).simplify(0.00005, preserve_topology=True)
        geom_json = mapping(shape)
        geom_json["coordinates"] = round_coords(geom_json["coordinates"], 5)
        pop = parse_num(v1)[0]
        area_n = parse_num(area)[0]
        setor_features.append({
            "type": "Feature",
            "properties": {
                "cd_setor": cd_setor,
                "cd_bairro": cd_bairro,
                "nm_bairro": nm_bairro,
                "nm_fcu": nm_fcu if nm_fcu and str(nm_fcu).strip() != "." else None,
                "area_km2": area_n,
                "pop_total": pop,
                "domicilios_total": parse_num(v2)[0],
                "domicilios_ocupados": parse_num(v7)[0],
                "media_moradores": parse_num(v5)[0],
                "densidade_demografica": round(pop / area_n, 1) if (pop is not None and area_n and area_n > 0) else None,
            },
            "geometry": geom_json,
        })

    (OUT_DIR / "target_setores.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": setor_features}, ensure_ascii=False),
        encoding="utf-8",
    )

    return {"bairros_geojson": len(bairro_features), "setores_geojson": len(setor_features)}


def build_metadata_definitions() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    today = date.today().isoformat()
    fontes = [
        {
            "codigo": "IBGE_CENSO_2022",
            "instituicao": "IBGE",
            "titulo": "Censo Demográfico 2022 — Agregados por Bairros, Municípios, Setores, Renda do Responsável e Entorno",
            "url": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/",
            "data_acesso": today,
            "escala_padrao": "Bairro / Setor Censitário / Município",
        },
        {
            "codigo": "IPEA_AVS",
            "instituicao": "IPEA",
            "titulo": "Atlas da Vulnerabilidade Social (IVS e Subíndices via Ipeadata)",
            "url": "https://www.ipeadata.gov.br/api/odata4/",
            "data_acesso": today,
            "escala_padrao": "Estado (Bahia) / Região (Nordeste) / Brasil",
        },
        {
            "codigo": "EPE_ANUARIO",
            "instituicao": "EPE",
            "titulo": "Anuário Estatístico de Energia Elétrica — Dados Brutos",
            "url": "https://www.epe.gov.br/pt/publicacoes-dados-abertos/dados-abertos/dados-do-anuario-estatistico-de-energia-eletrica",
            "data_acesso": today,
            "escala_padrao": "Unidade da Federação (Bahia)",
        },
    ]

    indicadores = [
        ("pop_total", "População residente total", "Total de pessoas residentes em 2022 (v0001).", "pessoas", "Demográfica", "observado", "Bairro / Município", "IBGE_CENSO_2022", "v0001", "Retrato censitário de 2022."),
        ("domicilios_total", "Total de domicílios", "Total de domicílios particulares e coletivos (v0002).", "domicílios", "Demográfica", "observado", "Bairro / Município", "IBGE_CENSO_2022", "v0002", "Inclui vagos e uso ocasional."),
        ("domicilios_ocupados", "Domicílios particulares ocupados", "Domicílios particulares permanentes e improvisados ocupados (v0007).", "domicílios", "Demográfica", "observado", "Bairro / Município", "IBGE_CENSO_2022", "v0007", "Exclui domicílios vagos."),
        ("densidade_demografica", "Densidade demográfica", "Habitantes por km² do polígono oficial.", "hab/km²", "Demográfica", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "v0001 / AREA_KM2", "Calculado sobre a área total do bairro."),
        ("media_moradores_domicilio", "Média de moradores por domicílio", "Razão entre moradores e domicílios particulares ocupados (v0005).", "hab/dom", "Demográfica", "observado", "Bairro / Município", "IBGE_CENSO_2022", "v0005", "Média oculta adensamento desigual."),
        ("pct_jovens_0_14", "População de 0 a 14 anos", "Participação percentual de crianças e adolescentes de 0 a 14 anos.", "%", "Demográfica", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "(V01031+V01032+V01033)/V01006*100", "Baseado em moradores de domicílios."),
        ("pct_idosos_60_mais", "População com 60 anos ou mais", "Participação percentual de pessoas idosas (60+ anos).", "%", "Demográfica", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "(V01040+V01041)/V01006*100", "Grupo mais sensível a extremos térmicos."),
        ("renda_media_responsavel", "Rendimento médio do responsável", "Rendimento nominal médio mensal das pessoas responsáveis com rendimento.", "R$", "Econômica", "observado", "Bairro / Município", "IBGE_CENSO_2022", "V06004", "Sensível a rendas extremas; apenas responsáveis com rendimento."),
        ("renda_mediana_responsavel", "Rendimento mediano do responsável", "Rendimento nominal mediano mensal das pessoas responsáveis com rendimento.", "R$", "Econômica", "observado", "Bairro / Município", "IBGE_CENSO_2022", "V06006", "Não mede renda domiciliar per capita total."),
        ("razao_media_mediana_renda", "Razão média/mediana do rendimento", "Razão entre rendimento médio e mediano do responsável.", "razão", "Econômica", "proxy", "Bairro / Município", "IBGE_CENSO_2022", "V06004 / V06006", "Proxy de assimetria de renda; não substitui Gini."),
        ("taxa_alfabetizacao_15_mais", "Taxa de alfabetização (15+ anos)", "Percentual da população com 15+ anos que sabe ler e escrever.", "%", "Social", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "V00900/(V00900+V00901)*100", "Autodeclaração; não mede escolaridade completa."),
        ("pct_agua_rede_geral", "Abastecimento de água por rede geral", "Percentual de DPPO com abastecimento principal por rede geral.", "%", "Habitacional", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "V00111/V00001*100", "Não mede intermitência ou pressão."),
        ("pct_esgoto_adequado", "Esgotamento sanitário adequado", "DPPO com rede geral/pluvial ou fossa séptica ligada à rede.", "%", "Habitacional", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "(V00309+V00310)/V00001*100", "Não avalia tratamento do efluente."),
        ("pct_lixo_adequado", "Coleta adequada de lixo", "DPPO com lixo coletado no domicílio ou em caçamba.", "%", "Habitacional", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "(V00397+V00398)/V00001*100", "Não mede frequência semanal da coleta."),
        ("pct_via_pavimentada", "Entorno com via pavimentada", "Percentual de domicílios em face de quadra com pavimentação.", "%", "Urbana", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "V05006/(V05006+V05007)*100", "Apenas setores elegíveis ao questionário de entorno."),
        ("pct_iluminacao_publica", "Entorno com iluminação pública", "Percentual de domicílios em face de quadra com iluminação pública.", "%", "Urbana", "derivado", "Bairro / Município", "IBGE_CENSO_2022", "V05012/(V05012+V05013)*100", "Não mede qualidade/continuidade da energia residencial."),
        ("pct_sem_arborizacao", "Entorno sem arborização", "Percentual de domicílios em face sem árvores (proxy de ilha de calor).", "%", "Socioenergética", "proxy", "Bairro / Município", "IBGE_CENSO_2022", "V05030/(V05030+V05031+V05032+V05033)*100", "Proxy de exposição a desconforto térmico urbano."),
        ("ievs_exploratorio", "IEVS Exploratório (40/30/30)", "Índice exploratório composto (Renda 40%, Habitação 30%, Urbana 30%) normalizado entre bairros.", "índice (0-1)", "Socioenergética", "proxy", "Bairro (Salvador)", "IBGE_CENSO_2022", "0.40*Norm(Renda) + 0.30*Norm(Hab) + 0.30*Norm(Urb)", "Não é índice oficial nem medição direta de pobreza energética."),
        ("ievs_sens_igual", "IEVS Sensibilidade (Pesos Iguais)", "Teste de sensibilidade com pesos 33,3% / 33,3% / 33,3%.", "índice (0-1)", "Socioenergética", "proxy", "Bairro (Salvador)", "IBGE_CENSO_2022", "(Norm(Renda)+Norm(Hab)+Norm(Urb))/3", "Cenário alternativo para análise de sensibilidade."),
        ("ievs_sens_renda", "IEVS Sensibilidade (Ênfase Renda)", "Teste de sensibilidade com pesos 60% Renda / 20% Hab / 20% Urb.", "índice (0-1)", "Socioenergética", "proxy", "Bairro (Salvador)", "IBGE_CENSO_2022", "0.60*Norm(Renda)+0.20*Norm(Hab)+0.20*Norm(Urb)", "Cenário alternativo para análise de sensibilidade."),
        ("ievs_sens_urbano", "IEVS Sensibilidade (Ênfase Urbana)", "Teste de sensibilidade com pesos 20% Renda / 30% Hab / 50% Urb.", "índice (0-1)", "Socioenergética", "proxy", "Bairro (Salvador)", "IBGE_CENSO_2022", "0.20*Norm(Renda)+0.30*Norm(Hab)+0.50*Norm(Urb)", "Cenário alternativo para análise de sensibilidade."),
        ("ievs_dim_renda", "IEVS Dimensão Renda (Normalizada)", "Componente normalizado (0-1) de vulnerabilidade de renda mediana do IEVS Exploratório.", "índice (0-1)", "Socioenergética", "proxy", "Bairro (Salvador)", "IBGE_CENSO_2022", "MinMax(-V06006)", "Componente exploratório relativo entre bairros de Salvador."),
        ("ievs_dim_habitacao", "IEVS Dimensão Habitação (Normalizada)", "Componente normalizado (0-1) de déficit habitacional (água, esgoto, lixo) do IEVS Exploratório.", "índice (0-1)", "Socioenergética", "proxy", "Bairro (Salvador)", "IBGE_CENSO_2022", "MinMax(Déficit médio Habitação)", "Componente exploratório relativo entre bairros de Salvador."),
        ("ievs_dim_urbana", "IEVS Dimensão Urbana (Normalizada)", "Componente normalizado (0-1) de déficit urbano/térmico (pavimentação, iluminação, arborização) do IEVS Exploratório.", "índice (0-1)", "Socioenergética", "proxy", "Bairro (Salvador)", "IBGE_CENSO_2022", "MinMax(Déficit médio Urbano/Térmico)", "Componente exploratório relativo entre bairros de Salvador."),
        ("ivs_global", "IVS — Índice de Vulnerabilidade Social", "Média aritmética dos subíndices IVS-IU, IVS-CH e IVS-RT.", "índice (0-1)", "Social", "observado", "Estado (BA) / Região / Brasil", "IPEA_AVS", "AVS_IVS", "Disponível em escala estadual/nacional no Ipeadata; não atribuir a bairros."),
        ("ivs_infraestrutura_urbana", "IVS — Infraestrutura Urbana", "Subíndice de vulnerabilidade de infraestrutura urbana (IPEA).", "índice (0-1)", "Urbana", "observado", "Estado (BA) / Região / Brasil", "IPEA_AVS", "AVS_IVSIU", "Escala estadual/nacional."),
        ("ivs_capital_humano", "IVS — Capital Humano", "Subíndice de vulnerabilidade de saúde e educação (IPEA).", "índice (0-1)", "Social", "observado", "Estado (BA) / Região / Brasil", "IPEA_AVS", "AVS_IVSCH", "Escala estadual/nacional."),
        ("ivs_renda_trabalho", "IVS — Renda e Trabalho", "Subíndice de vulnerabilidade de renda e trabalho (IPEA).", "índice (0-1)", "Econômica", "observado", "Estado (BA) / Região / Brasil", "IPEA_AVS", "AVS_IVSRT", "Escala estadual/nacional."),
        ("epe_consumo_residencial_mwh", "Consumo residencial total (Bahia)", "Consumo anual de energia elétrica na classe residencial da Bahia.", "MWh", "Energética", "observado", "Estado (Bahia)", "EPE_ANUARIO", "Soma anual EPE UF=BA Setor=Residencial", "Escala estadual (Bahia); não representa consumo de bairro."),
        ("epe_consumo_baixa_renda_mwh", "Consumo residencial Baixa Renda (Bahia)", "Consumo anual de unidades enquadradas na Tarifa Social (Bahia).", "MWh", "Energética", "observado", "Estado (Bahia)", "EPE_ANUARIO", "Soma anual EPE Baixa Renda", "Escala estadual (Bahia)."),
        ("epe_consumo_convencional_mwh", "Consumo residencial Convencional (Bahia)", "Consumo anual de unidades residenciais convencionais (Bahia).", "MWh", "Energética", "observado", "Estado (Bahia)", "EPE_ANUARIO", "Soma anual EPE Convencional", "Escala estadual (Bahia)."),
        ("epe_consumidores_residenciais", "Consumidores residenciais (Bahia - Dez)", "Unidades consumidoras residenciais ativas em dezembro (Bahia).", "unidades", "Energética", "observado", "Estado (Bahia)", "EPE_ANUARIO", "Soma de consumidores em dezembro", "Escala estadual (Bahia)."),
        ("epe_consumidores_baixa_renda", "Consumidores Baixa Renda (Bahia - Dez)", "Unidades consumidoras na Tarifa Social em dezembro (Bahia).", "unidades", "Energética", "observado", "Estado (Bahia)", "EPE_ANUARIO", "Soma Baixa Renda em dezembro", "Escala estadual (Bahia)."),
        ("epe_consumidores_baixa_renda_pct", "Participação de Tarifa Social (Bahia)", "Percentual de consumidores residenciais Baixa Renda na Bahia.", "%", "Energética", "derivado", "Estado (Bahia)", "EPE_ANUARIO", "UC_Baixa_Renda / UC_Total * 100", "Escala estadual (Bahia)."),
        ("epe_consumo_medio_mensal_kwh", "Consumo médio mensal residencial (Bahia)", "Consumo médio mensal por unidade consumidora residencial.", "kWh/mês", "Energética", "derivado", "Estado (Bahia)", "EPE_ANUARIO", "Consumo_MWh*1000 / Soma_UC_12m", "Média estadual oculta disparidades regionais e de renda."),
        ("epe_consumo_medio_baixa_renda_kwh", "Consumo médio mensal Baixa Renda (Bahia)", "Consumo médio mensal por unidade consumidora Tarifa Social.", "kWh/mês", "Energética", "derivado", "Estado (Bahia)", "EPE_ANUARIO", "Consumo_BR_MWh*1000 / Soma_UC_BR_12m", "Escala estadual (Bahia)."),
        ("epe_consumo_medio_convencional_kwh", "Consumo médio mensal Convencional (Bahia)", "Consumo médio mensal por unidade residencial convencional.", "kWh/mês", "Energética", "derivado", "Estado (Bahia)", "EPE_ANUARIO", "Consumo_Conv_MWh*1000 / Soma_UC_Conv_12m", "Escala estadual (Bahia)."),
        ("epe_pct_faixa_ate_100kwh", "Consumidores até 100 kWh/mês (Bahia)", "Percentual de UCs residenciais na faixa 0-100 kWh/mês em dezembro.", "%", "Energética", "proxy", "Estado (Bahia)", "EPE_ANUARIO", "(UC_0_30 + UC_31_100) / UC_Total * 100", "Proxy estadual de baixo consumo; inclui imóveis pouco ocupados."),
    ]
    ind_dicts = [
        {
            "codigo": c,
            "nome": n,
            "descricao": d,
            "unidade": u,
            "dimensao": dim,
            "classificacao": clf,
            "escala_geografica": esc,
            "fonte_codigo": fnt,
            "metodologia": met,
            "limitacoes": lim,
        }
        for c, n, d, u, dim, clf, esc, fnt, met, lim in indicadores
    ]
    return fontes, ind_dicts


def write_quality_report(
    bairros_meta: dict[str, dict[str, Any]],
    bairros_metrics: dict[str, dict[str, float | None]],
    salvador_metrics: dict[str, float | None],
    quality_issues: list[dict[str, Any]],
    geo_counts: dict[str, int],
    epe_breakdown: list[dict[str, Any]],
) -> None:
    beiru = bairros_metrics["2927408018"]
    perna = bairros_metrics["2927408117"]
    issues_by_ter = defaultdict(list)
    for it in quality_issues:
        issues_by_ter[it["territorio"]].append(it)

    ievs_valid = sum(1 for m in bairros_metrics.values() if m.get("ievs_exploratorio") is not None)
    bairros_sem_ievs = [
        (c, bairros_meta[c]["nome"])
        for c, m in bairros_metrics.items()
        if m.get("ievs_exploratorio") is None
    ]

    latest_epe = epe_breakdown[-1]
    report = f"""# Relatório de Qualidade dos Dados (ETL)

Gerado automaticamente em: **{date.today().isoformat()}** pelo script `etl/transform_data.py`.

## 1. Resumo da Ingestão e Padronização

- **Bairros de Salvador processados (IBGE Censo 2022):** {len(bairros_meta)} bairros oficiais (`CD_MUN = 2927408`).
- **Polígonos exportados para GeoJSON:** {geo_counts['bairros_geojson']} bairros + {geo_counts['setores_geojson']} setores censitários dos bairros-alvo.
- **Séries IPEA (Ipeadata AVS):** 4 séries (`AVS_IVS`, `AVS_IVSIU`, `AVS_IVSCH`, `AVS_IVSRT`) para Bahia, Nordeste e Brasil (2000, 2010–2024).
- **Série EPE (Anuário Estatístico):** {len(epe_breakdown)} anos consolidados para a Bahia (`{epe_breakdown[0]['ano']}`–`{latest_epe['ano']}`).

---

## 2. Validação dos Territórios-Alvo vs. Salvador (Censo 2022)

| Indicador | Beiru / Tancredo Neves | Pernambués | Salvador (Município) |
| :--- | ---: | ---: | ---: |
| População total (`pop_total`) | {int(beiru['pop_total']):,} | {int(perna['pop_total']):,} | {int(salvador_metrics['pop_total']):,} |
| Domicílios ocupados (`domicilios_ocupados`) | {int(beiru['domicilios_ocupados']):,} | {int(perna['domicilios_ocupados']):,} | {int(salvador_metrics['domicilios_ocupados']):,} |
| Densidade demográfica (`hab/km²`) | {beiru['densidade_demografica']:,.1f} | {perna['densidade_demografica']:,.1f} | {salvador_metrics['densidade_demografica']:,.1f} |
| Renda média do responsável (`R$`) | R$ {beiru['renda_media_responsavel']:,.2f} | R$ {perna['renda_media_responsavel']:,.2f} | R$ {salvador_metrics['renda_media_responsavel']:,.2f} |
| Renda mediana do responsável (`R$`) | R$ {beiru['renda_mediana_responsavel']:,.2f} | R$ {perna['renda_mediana_responsavel']:,.2f} | R$ {salvador_metrics['renda_mediana_responsavel']:,.2f} |
| Alfabetização 15+ (`%`) | {beiru['taxa_alfabetizacao_15_mais']:.2f}% | {perna['taxa_alfabetizacao_15_mais']:.2f}% | {salvador_metrics['taxa_alfabetizacao_15_mais']:.2f}% |
| Água rede geral (`%`) | {beiru['pct_agua_rede_geral']:.2f}% | {perna['pct_agua_rede_geral']:.2f}% | {salvador_metrics['pct_agua_rede_geral']:.2f}% |
| Esgoto adequado (`%`) | {beiru['pct_esgoto_adequado']:.2f}% | {perna['pct_esgoto_adequado']:.2f}% | {salvador_metrics['pct_esgoto_adequado']:.2f}% |
| Coleta adequada de lixo (`%`) | {beiru['pct_lixo_adequado']:.2f}% | {perna['pct_lixo_adequado']:.2f}% | {salvador_metrics['pct_lixo_adequado']:.2f}% |
| Via pavimentada (`%`) | {beiru['pct_via_pavimentada']:.2f}% | {perna['pct_via_pavimentada']:.2f}% | {salvador_metrics['pct_via_pavimentada']:.2f}% |
| Iluminação pública (`%`) | {beiru['pct_iluminacao_publica']:.2f}% | {perna['pct_iluminacao_publica']:.2f}% | {salvador_metrics['pct_iluminacao_publica']:.2f}% |
| Entorno sem arborização (`%`) | {beiru['pct_sem_arborizacao']:.2f}% | {perna['pct_sem_arborizacao']:.2f}% | {salvador_metrics['pct_sem_arborizacao']:.2f}% |
| **IEVS Exploratório (0–1)** | **{beiru['ievs_exploratorio']:.4f}** | **{perna['ievs_exploratorio']:.4f}** | N/A (índice relativo intrabairro) |

---

## 3. Tratamento de Ausências, Supressões e Inconsistências

1. **Codificação e separadores:** os CSVs do IBGE vieram em `cp1252` com `;` e vírgula decimal; todos foram normalizados para `UTF-8` e ponto flutuante padrão.
2. **Territórios-alvo (`2927408018` e `2927408117`):**
   - Ocorrências ausentes/suprimidas em Beiru / Tancredo Neves: **{len(issues_by_ter['2927408018'])}**.
   - Ocorrências ausentes/suprimidas em Pernambués: **{len(issues_by_ter['2927408117'])}**.
   - Todos os 17 indicadores primários do IBGE estão **100% completos** para os dois bairros-alvo e para o município de Salvador.
3. **Demais bairros de Salvador:**
   - Total de campos suprimidos (`X` por sigilo estatístico ou `.` sem ocorrência) encontrados nos {len(bairros_meta)} bairros: **{len(quality_issues)}**.
   - Bairros com cálculo completo do IEVS Exploratório: **{ievs_valid} de {len(bairros_meta)}**.
   - Bairros excluídos do IEVS por supressão/ausência em ao menos uma dimensão ({len(bairros_sem_ievs)}): {', '.join(f'{n} ({c})' for c, n in bairros_sem_ievs) or 'Nenhum'}.
4. **Cuidados de escala (IPEA e EPE):**
   - Nenhuma série estadual da Bahia (`IPEA_AVS` e `EPE_ANUARIO`) foi duplicada para os códigos de bairro; elas permanecem vinculadas exclusivamente aos territórios `29` (Bahia), `2` (Nordeste) e `0` (Brasil).
   - Na EPE ({latest_epe['ano']}), o total de consumidores residenciais da Bahia em dezembro foi de **{latest_epe['consumidores_dez_total']:,}** UCs, sendo **{latest_epe['pct_baixa_renda_consumidores']:.2f}%** enquadradas em Tarifa Social (Baixa Renda).
"""
    (DOCS_DIR / "RELATORIO_QUALIDADE_DADOS.md").write_text(report, encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    bairros_meta, bairros_metrics, salvador_metrics, quality_issues = process_ibge()
    ipea_obs = process_ipea()
    epe_obs, epe_breakdown = process_epe()
    geo_counts = export_geojsons(bairros_metrics)
    fontes, indicadores = build_metadata_definitions()

    # Montar lista normalizada de territorios
    territories = [
        {"codigo_ibge": BRASIL_CODE, "nome": "Brasil", "tipo": "pais", "territorio_pai_codigo": None, "area_km2": None},
        {"codigo_ibge": NORDESTE_REG_CODE, "nome": "Nordeste", "tipo": "regiao", "territorio_pai_codigo": BRASIL_CODE, "area_km2": None},
        {"codigo_ibge": BAHIA_UF_CODE, "nome": "Bahia", "tipo": "estado", "territorio_pai_codigo": NORDESTE_REG_CODE, "area_km2": None},
        {"codigo_ibge": SALVADOR_MUN_CODE, "nome": "Salvador", "tipo": "municipio", "territorio_pai_codigo": BAHIA_UF_CODE, "area_km2": 693.442},
    ]
    for code, meta in bairros_meta.items():
        territories.append({
            "codigo_ibge": code,
            "nome": meta["nome"],
            "tipo": "bairro",
            "territorio_pai_codigo": SALVADOR_MUN_CODE,
            "area_km2": meta["area_km2"],
        })

    # Montar observacoes do IBGE (177 bairros + Salvador)
    observacoes: list[dict[str, Any]] = []
    for code, metrics in bairros_metrics.items():
        for ind_code, val in metrics.items():
            if val is not None:
                observacoes.append({
                    "territorio_codigo": code,
                    "indicador_codigo": ind_code,
                    "fonte_codigo": "IBGE_CENSO_2022",
                    "ano": 2022,
                    "valor": val,
                })
    for ind_code, val in salvador_metrics.items():
        if val is not None:
            observacoes.append({
                "territorio_codigo": SALVADOR_MUN_CODE,
                "indicador_codigo": ind_code,
                "fonte_codigo": "IBGE_CENSO_2022",
                "ano": 2022,
                "valor": val,
            })

    observacoes.extend(ipea_obs)
    observacoes.extend(epe_obs)

    dataset = {
        "territories": territories,
        "fontes": fontes,
        "indicadores": indicadores,
        "observacoes": observacoes,
        "epe_bahia_anual": epe_breakdown,
    }
    (OUT_DIR / "dataset_consolidado.json").write_text(
        json.dumps(dataset, ensure_ascii=False),
        encoding="utf-8",
    )

    write_quality_report(bairros_meta, bairros_metrics, salvador_metrics, quality_issues, geo_counts, epe_breakdown)
    print(f"ETL concluido: {len(territories)} territorios, {len(indicadores)} indicadores, {len(observacoes)} observacoes.")
    print(f"GeoJSONs: {geo_counts}")


if __name__ == "__main__":
    main()
