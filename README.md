# Observatório de Vulnerabilidade Socioenergética de Salvador

Projeto Integrador da unidade curricular **Desenvolvimento Fullstack** (SENAI CIMATEC — Prof. Celso Barreto, AV3 Parcial).

O observatório coleta, integra, armazena, analisa e visualiza dados públicos oficiais sobre vulnerabilidade social e possíveis condições de vulnerabilidade energética nos territórios de **Beiru/Tancredo Neves** e **Pernambués** (Salvador/BA).

---

## Equipe e Divisão de Trabalho

| Integrante | Foco principal / Branches |
| :--- | :--- |
| **Pedro Tanajura** | Planejamento, repositório, modelagem PostgreSQL/Supabase e relatório (`main`, `feature/supabase-schema`, `feature/relatorio-analitico`) |
| **Eric Carneiro** | Investigação das bases oficiais e pipeline ETL IBGE/IPEA/EPE (`feature/catalogo-indicadores`, `feature/etl-dados`) |
| **Henrique Vieira** | Frontend React + Vite, cliente Supabase, filtros e telas Visão Geral e Metodologia (`feature/frontend-base`) |
| **João Pedro Simas** | Gráficos Recharts, mapa Leaflet com setores censitários, análise energética e deploy Vercel (`feature/graficos-e-mapa`) |

---

## Documentação e Artefatos do Projeto

- [Backlog do Projeto](docs/BACKLOG.md)
- [Catálogo de Indicadores (22+ verificados)](docs/CATALOGO_INDICADORES.md)
- [Relatório de Qualidade dos Dados (ETL)](docs/RELATORIO_QUALIDADE_DADOS.md)
- [Relatório Comparativo Final (8 Questões + IEVS)](docs/RELATORIO_FINAL.md)
- [Esquema SQL + RLS](supabase/schema.sql) | [Seed SQL](supabase/seed.sql) | [Consultas SQL](supabase/queries.sql)

---

## Como Executar o Projeto Completo

### 1. Reproduzir o Pipeline ETL (Python)

```bash
python -m venv etl/.venv
# Windows PowerShell:
etl/.venv/Scripts/pip install -r etl/requirements.txt
etl/.venv/Scripts/python etl/fetch_data.py
etl/.venv/Scripts/python etl/transform_data.py
etl/.venv/Scripts/python etl/generate_seed_sql.py
```

Os dados processados ficam em `etl/data/processed/` (`dataset_consolidado.json`, `salvador_bairros.geojson`, `target_setores.geojson`).

### 2. Configurar o Banco PostgreSQL no Supabase

1. Crie um projeto no [Supabase](https://supabase.com/).
2. No **SQL Editor**, execute primeiro [`supabase/schema.sql`](supabase/schema.sql) para criar as 7 tabelas, a view `vw_observacoes_completas` e as políticas RLS (leitura pública segura apenas para `SELECT`).
3. Em seguida, popule os dados de duas formas possíveis:
   - **Opção A (SQL Editor):** execute [`supabase/seed.sql`](supabase/seed.sql); ou
   - **Opção B (Python via API REST):** configure `etl/.env` a partir de `etl/.env.example` (com `SUPABASE_URL` e `SUPABASE_SERVICE_ROLE_KEY`) e execute `etl/.venv/Scripts/python etl/load_supabase.py`.
4. Opcionalmente, teste as consultas analíticas de [`supabase/queries.sql`](supabase/queries.sql) no SQL Editor.

### 3. Executar o Dashboard Localmente (React + Vite)

```bash
cd web
cp .env.example .env
# Preencha VITE_SUPABASE_URL e VITE_SUPABASE_ANON_KEY no arquivo web/.env
npm install
npm run dev
```

> **Segurança:** nunca utilize `SUPABASE_SERVICE_ROLE_KEY` no frontend (`web/`). Apenas `VITE_SUPABASE_URL` e `VITE_SUPABASE_ANON_KEY` devem ser configuradas no cliente.

### 4. Deploy na Vercel

**Aplicação publicada em produção:** https://trabalho-av-3-full-stack.vercel.app/

1. Conecte o repositório GitHub na **Vercel**.
2. Defina **Root Directory** como `web` (Framework Preset: `Vite`, Build Command: `npm run build`, Output Directory: `dist`).
3. Adicione as variáveis de ambiente `VITE_SUPABASE_URL` e `VITE_SUPABASE_ANON_KEY` na Vercel e faça o deploy.
