# Observatório de Vulnerabilidade Socioenergética de Salvador

Projeto Integrador da unidade curricular **Desenvolvimento Fullstack** (SENAI CIMATEC — Prof. Celso Barreto, AV3 Parcial).

O observatório coleta, integra, armazena, analisa e visualiza dados públicos oficiais sobre vulnerabilidade social e possíveis condições de vulnerabilidade energética nos territórios de **Beiru/Tancredo Neves** e **Pernambués** (Salvador/BA).

---

## Equipe e Divisão de Trabalho

| Integrante | Foco principal / Branch sugerida |
| :--- | :--- |
| **Pedro Tanajura** | Planejamento, repositório, modelagem Supabase/SQL (`feature/setup-supabase`) |
| **Eric Carneiro** | Investigação de bases e pipeline ETL IBGE/IPEA/EPE (`feature/etl-dados`) |
| **Henrique Vieira** | Frontend React + Vite, filtros e telas analíticas (`feature/frontend-dashboard`) |
| **João Pedro Simas** | Visualizações Recharts, mapa Leaflet, deploy Vercel e revisão analítica (`feature/mapas-e-deploy`) |

> Todos os integrantes participam da revisão via Pull Requests e da consolidação do relatório comparativo final.

---

## Fontes Oficiais e Cuidados Metodológicos

1. **IBGE — Censo Demográfico 2022:** eixo principal de comparação intraurbana entre os bairros (população, domicílios, rendimento, saneamento e entorno).
2. **IPEA — Atlas da Vulnerabilidade Social (IVS):** contextualização social na escala efetivamente publicada (município / UDHs quando disponíveis).
3. **EPE — Anuário Estatístico de Energia Elétrica:** contextualização do consumo residencial e mercado de energia elétrica na **Bahia** (sem atribuir valores estaduais diretamente aos bairros).

Cada indicador armazenado e exibido no sistema explicita: **origem, escala geográfica, ano de referência, classificação (`observado`, `derivado` ou `proxy/estimativa`), metodologia/fórmula e limitações**.

---

## Arquitetura Tecnológica

```text
IBGE / IPEA / EPE  ──▶  ETL (Python)  ──▶  Supabase (PostgreSQL + API)  ──▶  React + Vite (Recharts & Leaflet)  ──▶  Vercel
```

- **Versionamento:** Git + GitHub (`main`, `develop`, `feature/*`, Pull Requests).
- **ETL:** Scripts reproduzíveis em `etl/` com validação e relatório de qualidade.
- **Banco de dados:** PostgreSQL no Supabase (`supabase/schema.sql`), com políticas RLS e sem exposição de chaves privilegiadas no frontend.
- **Frontend:** Aplicação React + Vite em `web/` com as 5 telas obrigatórias e mínimo de 6 visualizações funcionais.
- **Hospedagem:** Deploy contínuo na Vercel integrado ao GitHub.

---

## Estrutura do Repositório

```text
├── docs/          # Backlog, catálogo de indicadores, qualidade de dados e relatório analítico
├── etl/           # Scripts de coleta, padronização, validação e carga
├── supabase/      # Esquema SQL, políticas RLS e consultas de apoio
├── web/           # Aplicação React + Vite (dashboard, gráficos e mapa)
└── README.md
```

---

## Fluxo de Branches (Gitflow simplificado)

- `main`: versão estável de produção (conectada à Vercel).
- `develop`: integração contínua das entregas da equipe via Pull Requests.
- `feature/<nome-da-tarefa>`: desenvolvimento isolado de cada tarefa/integrante.
