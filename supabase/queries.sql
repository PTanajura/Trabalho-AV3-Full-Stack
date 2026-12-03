-- Consultas SQL de verificacao e analise (Etapa 4)
-- Filtrando por bairro, ano, fonte e dimensao, respeitando a escala geografica.

-- 1. Comparativo direto entre Beiru / Tancredo Neves, Pernambues e Salvador (Censo 2022)
SELECT
  dimensao,
  indicador_codigo,
  indicador_nome,
  unidade,
  classificacao,
  MAX(CASE WHEN codigo_ibge = '2927408018' THEN valor END) AS beiru_tancredo_neves,
  MAX(CASE WHEN codigo_ibge = '2927408117' THEN valor END) AS pernambues,
  MAX(CASE WHEN codigo_ibge = '2927408' THEN valor END) AS salvador_municipio
FROM vw_observacoes_completas
WHERE ano = 2022
  AND fonte_codigo = 'IBGE_CENSO_2022'
  AND codigo_ibge IN ('2927408018', '2927408117', '2927408')
GROUP BY dimensao, indicador_codigo, indicador_nome, unidade, classificacao
ORDER BY dimensao, indicador_codigo;

-- 2. Ranking dos 15 bairros mais vulneraveis segundo o IEVS Exploratorio (Salvador, 2022)
SELECT
  RANK() OVER (ORDER BY valor DESC) AS posicao_ievs,
  territorio_nome,
  codigo_ibge,
  ROUND(valor::numeric, 4) AS ievs_exploratorio
FROM vw_observacoes_completas
WHERE indicador_codigo = 'ievs_exploratorio'
  AND ano = 2022
ORDER BY valor DESC
LIMIT 15;

-- 3. Evolucao do IVS (IPEA) na Bahia, Nordeste e Brasil (escala estadual/regional/nacional)
SELECT
  ano,
  territorio_nome,
  indicador_codigo,
  ROUND(valor::numeric, 4) AS valor
FROM vw_observacoes_completas
WHERE fonte_codigo = 'IPEA_AVS'
  AND ano IN (2000, 2010, 2015, 2022, 2023, 2024)
ORDER BY indicador_codigo, ano, territorio_nome;

-- 4. Contexto energetico residencial da Bahia (EPE, escala estadual)
SELECT
  ano,
  consumo_total_mwh,
  consumo_baixa_renda_mwh,
  consumidores_dez_total,
  consumidores_dez_baixa_renda,
  pct_baixa_renda_consumidores,
  consumo_medio_kwh_mes_baixa_renda,
  consumo_medio_kwh_mes_convencional
FROM epe_bahia_anual
ORDER BY ano DESC;

-- 5. Filtro por dimensao especifica (ex.: Habitacional e Urbana nos bairros-alvo)
SELECT
  territorio_nome,
  dimensao,
  indicador_nome,
  valor,
  unidade,
  fonte_instituicao,
  ano
FROM vw_observacoes_completas
WHERE dimensao IN ('Habitacional', 'Urbana', 'Socioenergética')
  AND codigo_ibge IN ('2927408018', '2927408117')
  AND ano = 2022
ORDER BY dimensao, indicador_nome, territorio_nome;
