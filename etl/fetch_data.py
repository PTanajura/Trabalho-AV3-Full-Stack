"""
Etapa 3 (ETL) - Download idempotente das bases oficiais (IBGE Censo 2022, IPEA AVS e EPE Anuario).
"""
from __future__ import annotations

import json
from pathlib import Path
import requests

RAW_DIR = Path(__file__).resolve().parent / "data" / "raw"

IBGE_FILES = {
    # Dicionarios
    "ibge_dicionario_setores.xlsx": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/dicionario_de_dados_agregados_por_setores_censitarios_20261113.xlsx",
    "ibge_dicionario_renda.xlsx": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/dicionario_de_dados_renda_responsavel_20260508.xlsx",
    "ibge_dicionario_entorno.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/dicionarios_de_dados_entorno.zip",
    # Agregados por Bairro (eixo principal)
    "ibge_bairros_basico.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Bairro_csv/Agregados_por_bairros_basico_BR_20260520.zip",
    "ibge_bairros_demografia.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Bairro_csv/Agregados_por_bairros_demografia_BR.zip",
    "ibge_bairros_alfabetizacao.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Bairro_csv/Agregados_por_bairros_alfabetizacao_BR.zip",
    "ibge_bairros_domicilio1.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Bairro_csv/Agregados_por_bairros_caracteristicas_domicilio1_BR_20261021.zip",
    "ibge_bairros_domicilio2.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Bairro_csv/Agregados_por_bairros_caracteristicas_domicilio2_BR_20250417.zip",
    "ibge_bairros_domicilio3.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Bairro_csv/Agregados_por_bairros_caracteristicas_domicilio3_BR_20250417.zip",
    "ibge_bairros_renda.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/Agregados_por_bairros_renda_responsavel_BR_20260508_csv.zip",
    "ibge_bairros_entorno.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/Agregados_por_Bairro_csv/Agregados_por_bairros_entorno_domic%c3%adlios_BR.zip",
    # Agregados por Municipio (referencia oficial de Salvador)
    "ibge_mun_basico.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Municipio_csv/Agregados_por_municipios_basico_BR_20260520.zip",
    "ibge_mun_demografia.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Municipio_csv/Agregados_por_municipios_demografia_BR.zip",
    "ibge_mun_alfabetizacao.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Municipio_csv/Agregados_por_municipios_alfabetizacao_BR.zip",
    "ibge_mun_domicilio1.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Municipio_csv/Agregados_por_municipios_caracteristicas_domicilio1_BR_20261021.zip",
    "ibge_mun_domicilio2.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Municipio_csv/Agregados_por_municipios_caracteristicas_domicilio2_BR_20250417.zip",
    "ibge_mun_renda.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/Agregados_por_municipios_renda_responsavel_BR_20260508_csv.zip",
    "ibge_mun_entorno.zip": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/Agregados_por_Municipio_csv/Agregados_por_municipios_entorno_domic%c3%adlios_BR.zip",
    # Malhas geograficas com atributos (Bahia)
    "BA_bairros_CD2022.gpkg": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/malha_com_atributos/bairros/gpkg/UF/BA/BA_bairros_CD2022.gpkg",
    "BA_setores_CD2022.gpkg": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/malha_com_atributos/setores/gpkg/UF/BA/BA_setores_CD2022.gpkg",
    # EPE
    "epe_dados_brutos.xlsx": "https://www.epe.gov.br/sites-pt/publicacoes-dados-abertos/dados-abertos/Documents/Dados%20brutos.xlsx",
}

IPEA_SERIES = ["AVS_IVS", "AVS_IVSIU", "AVS_IVSCH", "AVS_IVSRT"]


def download_file(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        print(f"[SKIP] {dest.name} ({dest.stat().st_size:,} bytes)")
        return
    print(f"[GET]  {dest.name} ...")
    with requests.get(url, stream=True, timeout=180, headers={"User-Agent": "Mozilla/5.0"}) as r:
        r.raise_for_status()
        tmp = dest.with_suffix(dest.suffix + ".part")
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=131072):
                if chunk:
                    f.write(chunk)
        tmp.replace(dest)
    print(f"[OK]   {dest.name} ({dest.stat().st_size:,} bytes)")


def fetch_ipeadata() -> None:
    for code in IPEA_SERIES:
        dest = RAW_DIR / f"ipea_{code}.json"
        if dest.exists() and dest.stat().st_size > 0:
            print(f"[SKIP] {dest.name}")
            continue
        print(f"[GET]  {dest.name} ...")
        meta_url = f"https://www.ipeadata.gov.br/api/odata4/Metadados('{code}')"
        vals_url = f"https://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{code}')"
        meta = requests.get(meta_url, timeout=60).json()
        vals = requests.get(vals_url, timeout=60).json()
        payload = {
            "metadados": meta.get("value", []),
            "valores": vals.get("value", []),
        }
        dest.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        print(f"[OK]   {dest.name} ({len(payload['valores'])} registros)")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in IBGE_FILES.items():
        download_file(url, RAW_DIR / fname)
    fetch_ipeadata()
    print("Download de fontes oficiais concluido.")


if __name__ == "__main__":
    main()
