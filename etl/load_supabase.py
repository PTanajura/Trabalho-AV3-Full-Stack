"""
Etapa 4 - Script opcional de carga via API REST do Supabase usando service_role key
(variaveis de ambiente SUPABASE_URL e SUPABASE_SERVICE_ROLE_KEY).
Nunca expor SUPABASE_SERVICE_ROLE_KEY no frontend!
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import requests

from generate_seed_sql import build_analyses

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "etl" / "data" / "processed"


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def upsert_rest(base_url: str, headers: dict[str, str], table: str, rows: list[dict], on_conflict: str) -> list[dict]:
    if not rows:
        return []
    url = f"{base_url}/rest/v1/{table}?on_conflict={on_conflict}"
    h = {**headers, "Prefer": "resolution=merge-duplicates,return=representation"}
    out: list[dict] = []
    batch_size = 500
    for i in range(0, len(rows), batch_size):
        resp = requests.post(url, headers=h, json=rows[i : i + batch_size], timeout=60)
        resp.raise_for_status()
        out.extend(resp.json())
    return out


def main() -> None:
    load_env_file(ROOT / ".env")
    load_env_file(ROOT / "etl" / ".env")

    base_url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    service_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
    if not base_url or not service_key:
        raise SystemExit(
            "Defina SUPABASE_URL e SUPABASE_SERVICE_ROLE_KEY no ambiente (ou em etl/.env) antes de executar."
        )

    headers = {
        "apikey": service_key,
        "Authorization": f"Bearer {service_key}",
        "Content-Type": "application/json",
    }

    dataset = json.loads((PROC / "dataset_consolidado.json").read_text(encoding="utf-8"))
    bairros_geo = json.loads((PROC / "salvador_bairros.geojson").read_text(encoding="utf-8"))
    setores_geo = json.loads((PROC / "target_setores.geojson").read_text(encoding="utf-8"))

    fontes_db = upsert_rest(base_url, headers, "fontes", dataset["fontes"], "codigo")
    fonte_id = {r["codigo"]: r["id"] for r in fontes_db}

    # Territorios sem pai primeiro, depois com pai
    ter_no_pai = [
        {"codigo_ibge": t["codigo_ibge"], "nome": t["nome"], "tipo": t["tipo"], "area_km2": t["area_km2"]}
        for t in dataset["territories"]
        if t["territorio_pai_codigo"] is None
    ]
    upsert_rest(base_url, headers, "territories", ter_no_pai, "codigo_ibge")

    # Buscar mapa atual de IDs
    all_ter = requests.get(f"{base_url}/rest/v1/territories?select=id,codigo_ibge", headers=headers, timeout=30).json()
    ter_id = {r["codigo_ibge"]: r["id"] for r in all_ter}

    # Inserir niveis restantes na ordem hierarquica
    for tipo in ("regiao", "estado", "municipio", "bairro"):
        batch = [
            {
                "codigo_ibge": t["codigo_ibge"],
                "nome": t["nome"],
                "tipo": t["tipo"],
                "territorio_pai_id": ter_id.get(t["territorio_pai_codigo"]),
                "area_km2": t["area_km2"],
            }
            for t in dataset["territories"]
            if t["tipo"] == tipo
        ]
        res = upsert_rest(base_url, headers, "territories", batch, "codigo_ibge")
        for r in res:
            ter_id[r["codigo_ibge"]] = r["id"]

    ind_rows = [
        {
            "codigo": ind["codigo"],
            "nome": ind["nome"],
            "descricao": ind["descricao"],
            "unidade": ind["unidade"],
            "dimensao": ind["dimensao"],
            "classificacao": ind["classificacao"],
            "escala_geografica": ind["escala_geografica"],
            "fonte_id": fonte_id[ind["fonte_codigo"]],
            "metodologia": ind["metodologia"],
            "limitacoes": ind["limitacoes"],
        }
        for ind in dataset["indicadores"]
    ]
    ind_db = upsert_rest(base_url, headers, "indicadores", ind_rows, "codigo")
    ind_id = {r["codigo"]: r["id"] for r in ind_db}

    obs_rows = [
        {
            "territorio_id": ter_id[o["territorio_codigo"]],
            "indicador_id": ind_id[o["indicador_codigo"]],
            "fonte_id": fonte_id[o["fonte_codigo"]],
            "ano": o["ano"],
            "valor": o["valor"],
        }
        for o in dataset["observacoes"]
    ]
    upsert_rest(base_url, headers, "observacoes", obs_rows, "territorio_id,indicador_id,fonte_id,ano")
    upsert_rest(base_url, headers, "epe_bahia_anual", dataset["epe_bahia_anual"], "ano")
    upsert_rest(base_url, headers, "analyses", build_analyses(), "ordem")
    upsert_rest(
        base_url,
        headers,
        "geo_camadas",
        [
            {
                "codigo": "salvador_bairros",
                "titulo": "Bairros Oficiais de Salvador (IBGE Censo 2022)",
                "escala": "Bairro",
                "geojson": bairros_geo,
            },
            {
                "codigo": "target_setores",
                "titulo": "Setores Censitários — Beiru/Tancredo Neves e Pernambués",
                "escala": "Setor Censitário",
                "geojson": setores_geo,
            },
        ],
        "codigo",
    )
    print(f"Carga concluida no Supabase: {len(ter_id)} territorios, {len(ind_id)} indicadores, {len(obs_rows)} observacoes.")


if __name__ == "__main__":
    main()
