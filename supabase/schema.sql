-- Observatorio de Vulnerabilidade Socioenergetica de Salvador
-- Esquema PostgreSQL / Supabase (Etapa 4)

CREATE TABLE IF NOT EXISTS territories (
  id BIGSERIAL PRIMARY KEY,
  codigo_ibge TEXT UNIQUE NOT NULL,
  nome TEXT NOT NULL,
  tipo TEXT NOT NULL CHECK (tipo IN ('pais', 'regiao', 'estado', 'municipio', 'bairro')),
  territorio_pai_id BIGINT REFERENCES territories(id) ON DELETE SET NULL,
  area_km2 NUMERIC(12, 4)
);

CREATE TABLE IF NOT EXISTS fontes (
  id BIGSERIAL PRIMARY KEY,
  codigo TEXT UNIQUE NOT NULL,
  instituicao TEXT NOT NULL,
  titulo TEXT NOT NULL,
  url TEXT NOT NULL,
  data_acesso DATE NOT NULL,
  escala_padrao TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS indicadores (
  id BIGSERIAL PRIMARY KEY,
  codigo TEXT UNIQUE NOT NULL,
  nome TEXT NOT NULL,
  descricao TEXT NOT NULL,
  unidade TEXT NOT NULL,
  dimensao TEXT NOT NULL,
  classificacao TEXT NOT NULL CHECK (classificacao IN ('observado', 'derivado', 'proxy')),
  escala_geografica TEXT NOT NULL,
  fonte_id BIGINT NOT NULL REFERENCES fontes(id) ON DELETE RESTRICT,
  metodologia TEXT NOT NULL,
  limitacoes TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS observacoes (
  id BIGSERIAL PRIMARY KEY,
  territorio_id BIGINT NOT NULL REFERENCES territories(id) ON DELETE CASCADE,
  indicador_id BIGINT NOT NULL REFERENCES indicadores(id) ON DELETE CASCADE,
  fonte_id BIGINT NOT NULL REFERENCES fontes(id) ON DELETE RESTRICT,
  ano INTEGER NOT NULL,
  valor DOUBLE PRECISION NOT NULL,
  CONSTRAINT uq_observacoes_chave UNIQUE (territorio_id, indicador_id, fonte_id, ano)
);

CREATE TABLE IF NOT EXISTS analyses (
  id BIGSERIAL PRIMARY KEY,
  ordem INTEGER UNIQUE NOT NULL,
  categoria TEXT NOT NULL,
  titulo TEXT NOT NULL,
  pergunta_norteadora TEXT NOT NULL,
  descricao TEXT NOT NULL,
  limitacoes TEXT NOT NULL,
  escala_referencia TEXT NOT NULL,
  data_criacao DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE IF NOT EXISTS epe_bahia_anual (
  ano INTEGER PRIMARY KEY,
  consumo_total_mwh DOUBLE PRECISION NOT NULL,
  consumo_baixa_renda_mwh DOUBLE PRECISION NOT NULL,
  consumo_convencional_mwh DOUBLE PRECISION NOT NULL,
  consumidores_dez_total INTEGER NOT NULL,
  consumidores_dez_baixa_renda INTEGER NOT NULL,
  consumidores_dez_convencional INTEGER NOT NULL,
  pct_baixa_renda_consumidores DOUBLE PRECISION NOT NULL,
  consumo_medio_kwh_mes_total DOUBLE PRECISION NOT NULL,
  consumo_medio_kwh_mes_baixa_renda DOUBLE PRECISION NOT NULL,
  consumo_medio_kwh_mes_convencional DOUBLE PRECISION NOT NULL,
  pct_consumidores_ate_100kwh DOUBLE PRECISION NOT NULL,
  consumo_setor_industrial_mwh DOUBLE PRECISION NOT NULL,
  consumo_setor_comercial_mwh DOUBLE PRECISION NOT NULL,
  consumo_iluminacao_publica_mwh DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS geo_camadas (
  codigo TEXT PRIMARY KEY,
  titulo TEXT NOT NULL,
  escala TEXT NOT NULL,
  geojson JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_territories_tipo ON territories(tipo);
CREATE INDEX IF NOT EXISTS idx_indicadores_dimensao ON indicadores(dimensao);
CREATE INDEX IF NOT EXISTS idx_observacoes_lookup ON observacoes(territorio_id, indicador_id, ano);
CREATE INDEX IF NOT EXISTS idx_observacoes_ano ON observacoes(ano);

-- View consolidada para consultas analiticas e consumo pelo dashboard
CREATE OR REPLACE VIEW vw_observacoes_completas AS
SELECT
  o.id,
  t.codigo_ibge,
  t.nome AS territorio_nome,
  t.tipo AS territorio_tipo,
  i.codigo AS indicador_codigo,
  i.nome AS indicador_nome,
  i.unidade,
  i.dimensao,
  i.classificacao,
  i.escala_geografica,
  i.metodologia,
  i.limitacoes,
  f.codigo AS fonte_codigo,
  f.instituicao AS fonte_instituicao,
  f.titulo AS fonte_titulo,
  f.url AS fonte_url,
  f.data_acesso AS fonte_data_acesso,
  o.ano,
  o.valor
FROM observacoes o
JOIN territories t ON t.id = o.territorio_id
JOIN indicadores i ON i.id = o.indicador_id
JOIN fontes f ON f.id = o.fonte_id;

-- Politicas de seguranca (RLS): leitura publica segura para anon/authenticated; escrita apenas via service_role
ALTER TABLE territories ENABLE ROW LEVEL SECURITY;
ALTER TABLE fontes ENABLE ROW LEVEL SECURITY;
ALTER TABLE indicadores ENABLE ROW LEVEL SECURITY;
ALTER TABLE observacoes ENABLE ROW LEVEL SECURITY;
ALTER TABLE analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE epe_bahia_anual ENABLE ROW LEVEL SECURITY;
ALTER TABLE geo_camadas ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Leitura publica territories" ON territories;
CREATE POLICY "Leitura publica territories" ON territories FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Leitura publica fontes" ON fontes;
CREATE POLICY "Leitura publica fontes" ON fontes FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Leitura publica indicadores" ON indicadores;
CREATE POLICY "Leitura publica indicadores" ON indicadores FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Leitura publica observacoes" ON observacoes;
CREATE POLICY "Leitura publica observacoes" ON observacoes FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Leitura publica analyses" ON analyses;
CREATE POLICY "Leitura publica analyses" ON analyses FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Leitura publica epe_bahia_anual" ON epe_bahia_anual;
CREATE POLICY "Leitura publica epe_bahia_anual" ON epe_bahia_anual FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Leitura publica geo_camadas" ON geo_camadas;
CREATE POLICY "Leitura publica geo_camadas" ON geo_camadas FOR SELECT TO anon, authenticated USING (true);
