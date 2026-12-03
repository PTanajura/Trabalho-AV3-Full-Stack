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
- [ ] Conectar repositório remoto no GitHub e configurar proteção/fluxo de Pull Requests.

## Épico 2 — Investigação das Bases e Catálogo de Indicadores (`feature/catalogo-indicadores`)
- **Responsável principal sugerido:** Eric Carneiro (apoio: Pedro Tanajura)
- [ ] Verificar equivalência geográfica entre **Beiru** e **Tancredo Neves** nas bases e malhas oficiais do IBGE/Salvador.
- [ ] Mapear arquivos do Censo 2022 (agregados por bairro e setores censitários/malhas), IPEA (IVS/UDH) e EPE (Anuário Bahia).
- [ ] Documentar catálogo com **ao menos 12 indicadores candidatos** em `docs/CATALOGO_INDICADORES.md` (classificando cada um em *observado*, *derivado* ou *proxy*, com escala, unidade, período, fórmula e limitações).

## Épico 3 — Pipeline ETL e Relatório de Qualidade (`feature/etl-dados`)
- **Responsável principal sugerido:** Eric Carneiro
- [ ] Criar scripts reproduzíveis em `etl/` para extrair e filtrar dados de Salvador, Beiru/Tancredo Neves, Pernambués e Bahia.
- [ ] Padronizar códigos IBGE, unidades, tipos e tratamento de valores ausentes.
- [ ] Gerar dados processados e `docs/RELATORIO_QUALIDADE_DADOS.md`.

## Épico 4 — Modelagem e Carga no Supabase (`feature/supabase-schema`)
- **Responsável principal sugerido:** Pedro Tanajura
- [ ] Criar esquema SQL em `supabase/schema.sql` (`territories`, `fontes`, `indicadores`, `observacoes`, `analyses` e geometrias/limites).
- [ ] Configurar políticas RLS (leitura pública segura via `anon` key, escrita protegida).
- [ ] Importar os dados reais tratados pelo ETL e validar consultas SQL por bairro, ano, fonte e dimensão.

## Épico 5 — Frontend React + Vite e Integração Supabase (`feature/frontend-base`)
- **Responsável principal sugerido:** Henrique Vieira
- [ ] Inicializar projeto React + Vite em `web/` com cliente Supabase (sem expor chaves privilegiadas).
- [ ] Construir layout responsivo, navegação entre as **5 telas obrigatórias** e filtros (bairro, ano, fonte, dimensão).
- [ ] Implementar **Tela 1 (Visão geral)** e **Tela 5 (Metodologia e fontes)**.

## Épico 6 — Visualizações Recharts e Mapa Leaflet (`feature/graficos-e-mapa`)
- **Responsável principal sugerido:** João Pedro Simas (apoio: Henrique Vieira)
- [ ] Implementar **Tela 2 (Comparativo territorial)** com gráficos de barras, tabelas e diferenças absolutas/percentuais.
- [ ] Implementar **Tela 3 (Mapa de vulnerabilidade)** com Leaflet, limites oficiais, camadas temáticas e legendas.
- [ ] Implementar **Tela 4 (Análise energética)** destacando a distinção de escala Bahia vs. bairros.
- [ ] Garantir **pelo menos 6 visualizações funcionais**.

## Épico 7 — Deploy na Vercel e Testes (`feature/deploy-vercel`)
- **Responsável principal sugerido:** João Pedro Simas
- [ ] Conectar repositório GitHub à Vercel e configurar variáveis de ambiente (`VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`).
- [ ] Testar build de produção, responsividade, filtros e consultas reais ao Supabase.

## Épico 8 — Análise Territorial, IEVS e Relatório Final (`feature/relatorio-analitico`)
- **Responsável principal sugerido:** Toda a equipe
- [ ] Responder às **8 questões do desafio analítico obrigatório** com base nos dados reais.
- [ ] Avaliar e documentar o **IEVS exploratório** (variáveis, normalização, pesos, sensibilidade e aviso de não ser índice oficial).
- [ ] Publicar análises na tabela `analyses` e finalizar relatório comparativo + roteiro de apresentação.
