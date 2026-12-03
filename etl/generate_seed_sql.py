"""
Etapa 4 - Gera supabase/seed.sql idempotente a partir dos dados processados pelo ETL
e das 8 respostas do desafio analitico + IEVS exploratorio.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "etl" / "data" / "processed"
OUT_SQL = ROOT / "supabase" / "seed.sql"


def sql_str(val: str | None) -> str:
    if val is None:
        return "NULL"
    return "'" + val.replace("'", "''") + "'"


def sql_num(val: float | int | None) -> str:
    if val is None:
        return "NULL"
    return str(val)


def build_analyses() -> list[dict[str, str | int]]:
    today = date.today().isoformat()
    return [
        {
            "ordem": 1,
            "categoria": "Desafio Analítico",
            "titulo": "1. Perfil demográfico de Beiru/Tancredo Neves e Pernambués",
            "pergunta_norteadora": "Qual é o perfil demográfico de Beiru/Tancredo Neves e Pernambués?",
            "descricao": (
                "Segundo o Censo 2022 (IBGE), Beiru/Tancredo Neves concentra 38.329 moradores em 15.458 domicílios ocupados "
                "em uma área de apenas 1,64 km², resultando em densidade demográfica de 23.425,5 hab/km² (6,7 vezes a média de Salvador, de 3.486,5 hab/km²). "
                "Pernambués reúne 52.564 moradores em 21.568 domicílios ocupados em 3,21 km² (16.388,4 hab/km²). "
                "Beiru/Tancredo Neves apresenta perfil ligeiramente mais jovem (18,01% de 0 a 14 anos vs. 15,81% em Pernambués) e média de 2,5 moradores por domicílio (vs. 2,4 em Pernambués)."
            ),
            "limitacoes": "Retrato transversal de 2022; não capta mobilidade pendular ou variações pós-censitárias.",
            "escala_referencia": "Bairro (IBGE Censo 2022)",
            "data_criacao": today,
        },
        {
            "ordem": 2,
            "categoria": "Desafio Analítico",
            "titulo": "2. Distribuição dos indicadores de rendimento",
            "pergunta_norteadora": "Como se distribuem os indicadores de rendimento?",
            "descricao": (
                "Ambos os bairros exibem o mesmo rendimento mediano mensal do responsável (R$ 1.212,00, equivalente a 1 salário mínimo vigente em 2022), "
                "abaixo da mediana municipal de Salvador (R$ 1.230,00). Contudo, o rendimento médio diverge: R$ 2.035,87 em Beiru/Tancredo Neves contra R$ 2.316,25 em Pernambués "
                "e R$ 3.160,73 em Salvador. A razão média/mediana (1,68 em Beiru vs. 1,91 em Pernambués e 2,57 em Salvador) indica menor presença de caudas de alta renda em Beiru/Tancredo Neves "
                "e forte compressão na faixa de até 1 salário mínimo."
            ),
            "limitacoes": "Variável refere-se ao rendimento nominal do responsável com rendimento; não capta renda domiciliar per capita total nem informalidade não declarada.",
            "escala_referencia": "Bairro e Município (IBGE Censo 2022)",
            "data_criacao": today,
        },
        {
            "ordem": 3,
            "categoria": "Desafio Analítico",
            "titulo": "3. Condições habitacionais e vulnerabilidade",
            "pergunta_norteadora": "Quais condições habitacionais podem representar vulnerabilidade?",
            "descricao": (
                "Os dois territórios apresentam cobertura formal elevada em água pela rede geral (99,82% em Beiru/Tancredo Neves e 99,74% em Pernambués) "
                "e esgotamento adequado (98,16% e 98,76%, respectivamente, acima da média municipal de 94,86%). "
                "O principal ponto de atenção habitacional aparece na coleta adequada de lixo em Pernambués (95,44%, abaixo dos 97,33% de Beiru e dos 98,05% de Salvador), "
                "o que pode refletir bolsões de acesso precário em vilas, escadarias e setores de favelas urbanas."
            ),
            "limitacoes": "Indicadores censitários medem presença da infraestrutura ou serviço, não regularidade de abastecimento de água, pressão na rede ou frequência semanal da coleta.",
            "escala_referencia": "Bairro e Setor Censitário (IBGE Censo 2022)",
            "data_criacao": today,
        },
        {
            "ordem": 4,
            "categoria": "Desafio Analítico",
            "titulo": "4. Diferenças na infraestrutura urbana do entorno",
            "pergunta_norteadora": "Quais diferenças existem na infraestrutura urbana?",
            "descricao": (
                "A pavimentação viária é semelhante e alta nos dois bairros (99,34% em Beiru/Tancredo Neves e 99,56% em Pernambués). "
                "Já na iluminação pública no entorno há desvantagem relativa em Beiru/Tancredo Neves (97,62% vs. 99,41% em Pernambués). "
                "O contraste mais expressivo está na arborização urbana: 75,23% dos domicílios avaliados em Beiru/Tancredo Neves situam-se em faces sem árvores, "
                "quase 10 pontos percentuais acima de Pernambués (65,66%) e da média de Salvador (65,39%)."
            ),
            "limitacoes": "Questionário de entorno do IBGE aplica-se aos setores elegíveis e observa a face de quadra, sem medir qualidade da luminária ou temperatura microclimática.",
            "escala_referencia": "Bairro (IBGE Censo 2022 — Entorno)",
            "data_criacao": today,
        },
        {
            "ordem": 5,
            "categoria": "Desafio Analítico",
            "titulo": "5. Indicadores para discutir riscos de vulnerabilidade energética",
            "pergunta_norteadora": "Quais indicadores permitem discutir riscos de vulnerabilidade energética?",
            "descricao": (
                "A combinação de rendimento mediano de R$ 1.212,00, adensamento populacional extremo (23.425,5 hab/km² em Beiru/Tancredo Neves) "
                "e 75,23% de entorno sem arborização sugere maior exposição potencial ao desconforto térmico urbano e menor margem orçamentária para climatização residencial. "
                "Na escala territorial dos bairros, esses são proxies de vulnerabilidade socioenergética — reforçados pelo IEVS Exploratório (0,6052 em Beiru/Tancredo Neves, 82º de 169 bairros, contra 0,5788 em Pernambués, 106º)."
            ),
            "limitacoes": "Baixa renda não comprova pobreza energética isoladamente, e ausência de arborização ou iluminação pública não medem continuidade nem gasto domiciliar com energia.",
            "escala_referencia": "Bairro (IBGE Censo 2022 — proxies derivados)",
            "data_criacao": today,
        },
        {
            "ordem": 6,
            "categoria": "Desafio Analítico",
            "titulo": "6. Contextualização pelos dados energéticos e sociais da Bahia",
            "pergunta_norteadora": "Como os dados energéticos da Bahia contextualizam os territórios?",
            "descricao": (
                "Na escala estadual (EPE), a Bahia atingiu 6.239.343 consumidores residenciais em dezembro de 2025, com avanço expressivo da Tarifa Social (Baixa Renda): "
                "de 28,22% das unidades em 2022 (1,63 milhão) para 32,86% em 2025 (2,05 milhões). Além disso, 56,63% dos consumidores residenciais baianos em 2025 (59,94% em 2022) "
                "concentram-se na faixa de até 100 kWh/mês. No IPEA, o IVS da Bahia caiu de 0,403 (2010) para 0,215 (2024), mas o subíndice Renda e Trabalho (0,276) segue bem acima do Brasil (0,178). "
                "Esses dados mostram um contexto estadual de forte dependência tarifária social e restrição de renda, sem extrapolar valores da Bahia para os bairros."
            ),
            "limitacoes": "Dados da EPE e das séries AVS do Ipeadata são estaduais/nacionais e não permitem desagregação direta para Beiru/Tancredo Neves ou Pernambués.",
            "escala_referencia": "Estado da Bahia / Brasil (EPE e IPEA)",
            "data_criacao": today,
        },
        {
            "ordem": 7,
            "categoria": "Desafio Analítico",
            "titulo": "7. Informações adicionais necessárias para medição direta",
            "pergunta_norteadora": "Que informações adicionais seriam necessárias para medir vulnerabilidade energética familiar diretamente?",
            "descricao": (
                "Para medir pobreza energética diretamente no domicílio seriam necessários: (i) gasto mensal real com eletricidade e gás de cozinha (GLP) frente à renda domiciliar disponível (indicador 10% ou LIHC); "
                "(ii) registros da distribuidora (Neoenergia Coelba) por setor/alimentador sobre inadimplência, cortes por falta de pagamento, ligações irregulares e indicadores de continuidade (DEC/FEC); "
                "(iii) cobertura efetiva da Tarifa Social (CadÚnico) por bairro; e (iv) inventário de eficiência energética de eletrodomésticos e conforto térmico interno das habitações."
            ),
            "limitacoes": "Microdados de faturamento e interrupções por unidade consumidora são protegidos por sigilo comercial e de dados pessoais (LGPD).",
            "escala_referencia": "Domiciliar / Alimentador elétrico (lacuna de dados)",
            "data_criacao": today,
        },
        {
            "ordem": 8,
            "categoria": "Desafio Analítico",
            "titulo": "8. Intervenções prioritárias baseadas nas evidências",
            "pergunta_norteadora": "Que intervenções poderiam ser priorizadas, considerando evidências e limitações?",
            "descricao": (
                "Com base nas evidências e limitações identificadas: (1) Arborização urbana e infraestrutura verde prioritária em Beiru/Tancredo Neves (75,23% sem árvores e alta densidade) para mitigar ilhas de calor e reduzir demanda de resfriamento; "
                "(2) Busca ativa do CadÚnico / Tarifa Social e programas de eficiência energética (troca de geladeiras e lâmpadas LED, em consonância com a expansão estadual da Baixa Renda na EPE); "
                "(3) Melhoria da coleta de resíduos em trechos críticos de Pernambués (95,44%) e ampliação da iluminação pública em pontos de déficit em Beiru (2,38% sem cobertura); "
                "(4) Parcerias municipais com a concessionária para monitoramento territorializado de interrupções e consumo sem expor dados individuais."
            ),
            "limitacoes": "Priorização deve ser validada em campo com vistorias locais e participação comunitária antes da alocação orçamentária.",
            "escala_referencia": "Bairro e Setor Censitário (Salvador/BA)",
            "data_criacao": today,
        },
        {
            "ordem": 9,
            "categoria": "Desafio Adicional (IEVS)",
            "titulo": "IEVS Exploratório — Metodologia, Pesos e Sensibilidade",
            "pergunta_norteadora": "Como se comportam Beiru/Tancredo Neves e Pernambués no IEVS Exploratório sob diferentes ponderações?",
            "descricao": (
                "O Índice Exploratório de Vulnerabilidade Socioenergética (IEVS) normaliza (Min-Max entre 169 bairros válidos de Salvador) três dimensões: "
                "Renda (40%, inverso da mediana do responsável), Habitação (30%, déficit médio de água/esgoto/lixo) e Urbana/Térmica (30%, déficit de pavimentação, iluminação e arborização). "
                "No cenário base (40/30/30), Beiru/Tancredo Neves obtém 0,6052 (82º de 169) e Pernambués 0,5788 (106º). "
                "Nos testes de sensibilidade — Pesos Iguais (0,5631 vs. 0,5338; #84 vs. #107), Ênfase em Renda 60/20/20 (0,7313 vs. 0,7137; #77 vs. #104) e Ênfase Urbana 20/30/50 (0,5404 vs. 0,4937; #79 vs. #110) — "
                "a ordenação relativa mantém-se consistente, com Beiru/Tancredo Neves em maior vulnerabilidade relativa."
            ),
            "limitacoes": "AVISO: O IEVS Exploratório não é índice oficial nem medida validada de pobreza energética; serve apenas como síntese relativa exploratória entre bairros de Salvador.",
            "escala_referencia": "169 bairros de Salvador (IBGE Censo 2022)",
            "data_criacao": today,
        },
    ]


def main() -> None:
    dataset = json.loads((PROC / "dataset_consolidado.json").read_text(encoding="utf-8"))
    bairros_geo = (PROC / "salvador_bairros.geojson").read_text(encoding="utf-8")
    setores_geo = (PROC / "target_setores.geojson").read_text(encoding="utf-8")

    lines: list[str] = [
        "-- Seed idempotente gerado por etl/generate_seed_sql.py",
        "BEGIN;",
        "",
        "-- 1. Fontes",
    ]

    for f in dataset["fontes"]:
        lines.append(
            "INSERT INTO fontes (codigo, instituicao, titulo, url, data_acesso, escala_padrao) VALUES ("
            f"{sql_str(f['codigo'])}, {sql_str(f['instituicao'])}, {sql_str(f['titulo'])}, "
            f"{sql_str(f['url'])}, {sql_str(f['data_acesso'])}, {sql_str(f['escala_padrao'])}"
            ") ON CONFLICT (codigo) DO UPDATE SET "
            "instituicao = EXCLUDED.instituicao, titulo = EXCLUDED.titulo, url = EXCLUDED.url, "
            "data_acesso = EXCLUDED.data_acesso, escala_padrao = EXCLUDED.escala_padrao;"
        )

    lines.append("\n-- 2. Territorios (em ordem hierarquica)")
    for t in dataset["territories"]:
        pai_expr = (
            f"(SELECT id FROM territories WHERE codigo_ibge = {sql_str(t['territorio_pai_codigo'])})"
            if t["territorio_pai_codigo"] is not None
            else "NULL"
        )
        lines.append(
            "INSERT INTO territories (codigo_ibge, nome, tipo, territorio_pai_id, area_km2) VALUES ("
            f"{sql_str(t['codigo_ibge'])}, {sql_str(t['nome'])}, {sql_str(t['tipo'])}, "
            f"{pai_expr}, {sql_num(t['area_km2'])}"
            ") ON CONFLICT (codigo_ibge) DO UPDATE SET "
            "nome = EXCLUDED.nome, tipo = EXCLUDED.tipo, territorio_pai_id = EXCLUDED.territorio_pai_id, area_km2 = EXCLUDED.area_km2;"
        )

    lines.append("\n-- 3. Indicadores")
    for ind in dataset["indicadores"]:
        lines.append(
            "INSERT INTO indicadores (codigo, nome, descricao, unidade, dimensao, classificacao, escala_geografica, fonte_id, metodologia, limitacoes) VALUES ("
            f"{sql_str(ind['codigo'])}, {sql_str(ind['nome'])}, {sql_str(ind['descricao'])}, {sql_str(ind['unidade'])}, "
            f"{sql_str(ind['dimensao'])}, {sql_str(ind['classificacao'])}, {sql_str(ind['escala_geografica'])}, "
            f"(SELECT id FROM fontes WHERE codigo = {sql_str(ind['fonte_codigo'])}), "
            f"{sql_str(ind['metodologia'])}, {sql_str(ind['limitacoes'])}"
            ") ON CONFLICT (codigo) DO UPDATE SET "
            "nome = EXCLUDED.nome, descricao = EXCLUDED.descricao, unidade = EXCLUDED.unidade, "
            "dimensao = EXCLUDED.dimensao, classificacao = EXCLUDED.classificacao, "
            "escala_geografica = EXCLUDED.escala_geografica, fonte_id = EXCLUDED.fonte_id, "
            "metodologia = EXCLUDED.metodologia, limitacoes = EXCLUDED.limitacoes;"
        )

    lines.append("\n-- 4. Observacoes")
    lines.append(
        "INSERT INTO observacoes (territorio_id, indicador_id, fonte_id, ano, valor)\n"
        "SELECT t.id, i.id, f.id, v.ano, v.valor\n"
        "FROM (VALUES"
    )
    obs_tuples = [
        f"  ({sql_str(o['territorio_codigo'])}, {sql_str(o['indicador_codigo'])}, {sql_str(o['fonte_codigo'])}, {o['ano']}, {o['valor']})"
        for o in dataset["observacoes"]
    ]
    lines.append(",\n".join(obs_tuples))
    lines.append(
        ") AS v(ter_cod, ind_cod, fnt_cod, ano, valor)\n"
        "JOIN territories t ON t.codigo_ibge = v.ter_cod\n"
        "JOIN indicadores i ON i.codigo = v.ind_cod\n"
        "JOIN fontes f ON f.codigo = v.fnt_cod\n"
        "ON CONFLICT (territorio_id, indicador_id, fonte_id, ano) DO UPDATE SET valor = EXCLUDED.valor;"
    )

    lines.append("\n-- 5. EPE Bahia Anual")
    for e in dataset["epe_bahia_anual"]:
        lines.append(
            "INSERT INTO epe_bahia_anual (ano, consumo_total_mwh, consumo_baixa_renda_mwh, consumo_convencional_mwh, "
            "consumidores_dez_total, consumidores_dez_baixa_renda, consumidores_dez_convencional, pct_baixa_renda_consumidores, "
            "consumo_medio_kwh_mes_total, consumo_medio_kwh_mes_baixa_renda, consumo_medio_kwh_mes_convencional, "
            "pct_consumidores_ate_100kwh, consumo_setor_industrial_mwh, consumo_setor_comercial_mwh, consumo_iluminacao_publica_mwh) VALUES ("
            f"{e['ano']}, {e['consumo_total_mwh']}, {e['consumo_baixa_renda_mwh']}, {e['consumo_convencional_mwh']}, "
            f"{e['consumidores_dez_total']}, {e['consumidores_dez_baixa_renda']}, {e['consumidores_dez_convencional']}, {e['pct_baixa_renda_consumidores']}, "
            f"{e['consumo_medio_kwh_mes_total']}, {e['consumo_medio_kwh_mes_baixa_renda']}, {e['consumo_medio_kwh_mes_convencional']}, "
            f"{e['pct_consumidores_ate_100kwh']}, {e['consumo_setor_industrial_mwh']}, {e['consumo_setor_comercial_mwh']}, {e['consumo_iluminacao_publica_mwh']}"
            ") ON CONFLICT (ano) DO UPDATE SET "
            "consumo_total_mwh = EXCLUDED.consumo_total_mwh, consumo_baixa_renda_mwh = EXCLUDED.consumo_baixa_renda_mwh, "
            "consumo_convencional_mwh = EXCLUDED.consumo_convencional_mwh, consumidores_dez_total = EXCLUDED.consumidores_dez_total, "
            "consumidores_dez_baixa_renda = EXCLUDED.consumidores_dez_baixa_renda, consumidores_dez_convencional = EXCLUDED.consumidores_dez_convencional, "
            "pct_baixa_renda_consumidores = EXCLUDED.pct_baixa_renda_consumidores, consumo_medio_kwh_mes_total = EXCLUDED.consumo_medio_kwh_mes_total, "
            "consumo_medio_kwh_mes_baixa_renda = EXCLUDED.consumo_medio_kwh_mes_baixa_renda, consumo_medio_kwh_mes_convencional = EXCLUDED.consumo_medio_kwh_mes_convencional, "
            "pct_consumidores_ate_100kwh = EXCLUDED.pct_consumidores_ate_100kwh, consumo_setor_industrial_mwh = EXCLUDED.consumo_setor_industrial_mwh, "
            "consumo_setor_comercial_mwh = EXCLUDED.consumo_setor_comercial_mwh, consumo_iluminacao_publica_mwh = EXCLUDED.consumo_iluminacao_publica_mwh;"
        )

    lines.append("\n-- 6. Analises obrigatorias + IEVS exploratorio")
    for a in build_analyses():
        lines.append(
            "INSERT INTO analyses (ordem, categoria, titulo, pergunta_norteadora, descricao, limitacoes, escala_referencia, data_criacao) VALUES ("
            f"{a['ordem']}, {sql_str(str(a['categoria']))}, {sql_str(str(a['titulo']))}, {sql_str(str(a['pergunta_norteadora']))}, "
            f"{sql_str(str(a['descricao']))}, {sql_str(str(a['limitacoes']))}, {sql_str(str(a['escala_referencia']))}, {sql_str(str(a['data_criacao']))}"
            ") ON CONFLICT (ordem) DO UPDATE SET "
            "categoria = EXCLUDED.categoria, titulo = EXCLUDED.titulo, pergunta_norteadora = EXCLUDED.pergunta_norteadora, "
            "descricao = EXCLUDED.descricao, limitacoes = EXCLUDED.limitacoes, escala_referencia = EXCLUDED.escala_referencia;"
        )

    lines.append("\n-- 7. Camadas GeoJSON (Malha oficial IBGE Salvador + Setores dos bairros-alvo)")
    lines.append(
        "INSERT INTO geo_camadas (codigo, titulo, escala, geojson) VALUES ("
        f"'salvador_bairros', 'Bairros Oficiais de Salvador (IBGE Censo 2022)', 'Bairro', {sql_str(bairros_geo)}::jsonb"
        ") ON CONFLICT (codigo) DO UPDATE SET titulo = EXCLUDED.titulo, escala = EXCLUDED.escala, geojson = EXCLUDED.geojson;"
    )
    lines.append(
        "INSERT INTO geo_camadas (codigo, titulo, escala, geojson) VALUES ("
        f"'target_setores', 'Setores Censitários — Beiru/Tancredo Neves e Pernambués', 'Setor Censitário', {sql_str(setores_geo)}::jsonb"
        ") ON CONFLICT (codigo) DO UPDATE SET titulo = EXCLUDED.titulo, escala = EXCLUDED.escala, geojson = EXCLUDED.geojson;"
    )

    lines.append("\nCOMMIT;")
    OUT_SQL.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Seed SQL gerado em {OUT_SQL} ({OUT_SQL.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
