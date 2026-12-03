# Backlog do Projeto — Observatório de Vulnerabilidade Socioenergética

## Equipe
- **Eric Carneiro**
- **Henrique Vieira**
- **João Pedro Simas**
- **Pedro Tanajura**

---

## Épico 1 — Planejamento, Git/GitHub e Estrutura (`feature/setup-repo`)
- [x] Definir escopo, etapas e divisão de responsabilidades da equipe.
- [x] Inicializar repositório Git com `.gitignore`, `README.md` e `docs/BACKLOG.md`.
- [x] Configurar branches `main` e `develop`.
- [x] Conectar repositório remoto no GitHub e configurar proteção/fluxo de Pull Requests.

## Épico 2 — Investigação das Bases e Catálogo de Indicadores (`feature/catalogo-indicadores`)
- **Responsável principal sugerido:** Eric Carneiro (apoio: Pedro Tanajura)
- [x] Verificar equivalência geográfica entre **Beiru** e **Tancredo Neves** nas bases e malhas oficiais do IBGE/Salvador.
- [x] Mapear arquivos do Censo 2022 (agregados por bairro e setores censitários/malhas), IPEA (IVS/UDH) e EPE (Anuário Bahia).
- [x] Documentar catálogo com **ao menos 12 indicadores candidatos** em `docs/CATALOGO_INDICADORES.md` (classificando cada um em *observado*, *derivado* ou *proxy*, com escala, unidade, período, fórmula e limitações).

## Épico 3 — Pipeline ETL e Relatório de Qualidade (`feature/etl-dados`)
- **Responsável principal sugerido:** Eric Carneiro
- [x] Criar scripts reproduzíveis em `etl/` para extrair e filtrar dados de Salvador, Beiru/Tancredo Neves, Pernambués e Bahia.
- [x] Padronizar códigos IBGE, unidades, tipos e tratamento de valores ausentes.
- [x] Gerar dados processados e `docs/RELATORIO_QUALIDADE_DADOS.md`.

## Épico 4 — Modelagem e Carga no Supabase (`feature/supabase-schema`)
- **Responsável principal sugerido:** Pedro Tanajura
- [x] Criar esquema SQL em `supabase/schema.sql` (`territories`, `fontes`, `indicadores`, `observacoes`, `analyses` e geometrias/limites).
- [x] Configurar políticas RLS (leitura pública segura via `anon` key, escrita protegida).
- [x] Gerar `supabase/seed.sql`, `supabase/queries.sql` e script `etl/load_supabase.py` — carga executada e validada no projeto Supabase (`174` territórios, `38` indicadores, `4.415` observações).

## Épico 5 — Frontend React + Vite e Integração Supabase (`feature/frontend-base`)
- **Responsável principal sugerido:** Henrique Vieira
- [x] Inicializar projeto React + Vite em `web/` com cliente Supabase (sem expor chaves privilegiadas).
- [x] Construir layout responsivo, navegação entre as **5 telas obrigatórias** e filtros (bairro, ano, fonte, dimensão).
- [x] Implementar **Tela 1 (Visão geral)** e **Tela 5 (Metodologia e fontes)**.

## Épico 6 — Visualizações Recharts e Mapa Leaflet (`feature/graficos-e-mapa`)
- **Responsável principal sugerido:** João Pedro Simas (apoio: Henrique Vieira)
- [x] Implementar **Tela 2 (Comparativo territorial)** com gráficos de barras, tabelas e diferenças absolutas/percentuais.
- [x] Implementar **Tela 3 (Mapa de vulnerabilidade)** com Leaflet, limites oficiais, camadas temáticas e legendas.
- [x] Implementar **Tela 4 (Análise energética)** destacando a distinção de escala Bahia vs. bairros.
- [x] Garantir **pelo menos 6 visualizações funcionais** (8 visualizações implementadas).

## Épico 7 — Deploy na Vercel e Testes (`feature/deploy-vercel`)
- **Responsável principal sugerido:** João Pedro Simas
- [x] Configurar `web/vercel.json`, `web/.env.example`, build de produção (`tsc -b && vite build`) e teste local do servidor de preview.
- [x] Conectar repositório remoto GitHub à Vercel com variáveis `VITE_SUPABASE_URL` e `VITE_SUPABASE_ANON_KEY` e validar URL pública (`https://trabalho-av-3-full-stack.vercel.app/`).

## Épico 8 — Análise Territorial, IEVS e Relatório Final (`feature/relatorio-analitico`)
- **Responsável principal sugerido:** Toda a equipe
- [x] Responder às **8 questões do desafio analítico obrigatório** com base nos dados reais.
- [x] Avaliar e documentar o **IEVS exploratório** (variáveis, normalização, pesos, sensibilidade e aviso de não ser índice oficial).
- [x] Publicar análises na tabela `analyses` (`supabase/seed.sql`) e finalizar [`docs/RELATORIO_FINAL.md`](docs/RELATORIO_FINAL.md).
