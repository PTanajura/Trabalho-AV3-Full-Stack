# Relatório Comparativo Territorial — Observatório de Vulnerabilidade Socioenergética de Salvador

**Territórios analisados:** Beiru / Tancredo Neves (`2927408018`) e Pernambués (`2927408117`), Salvador/BA  
**Referências complementares:** Município de Salvador (`2927408`), Estado da Bahia (`29`), Nordeste (`2`) e Brasil (`0`)  
**Fontes oficiais:** IBGE (Censo Demográfico 2022), IPEA (Atlas da Vulnerabilidade Social / Ipeadata) e EPE (Anuário Estatístico de Energia Elétrica)

---

## 1. Equivalência Geográfica e Escopo Metodológico

Nos arquivos oficiais do **Censo Demográfico 2022 do IBGE** (`Agregados_por_bairros_*` e malha `BA_bairros_CD2022.gpkg`), **Beiru e Tancredo Neves formam um único bairro oficial unificado** denominado `Beiru / Tancredo Neves` (`CD_BAIRRO = 2927408018`, pertencente ao subdistrito de São Caetano). Essa unificação garante comparabilidade direta com **Pernambués** (`CD_BAIRRO = 2927408117`, também no subdistrito de São Caetano).

Seguindo rigorosamente a separação de escalas:
- **Bairros (Censo 2022):** eixo principal da comparação local.
- **Município de Salvador (Censo 2022):** referência intraurbana.
- **Estado da Bahia (IPEA e EPE):** contextualização macroeconômica, social e do mercado residencial de energia elétrica, **sem** atribuição direta dos números estaduais aos bairros.

---

## 2. Quadro Comparativo Geral (Censo Demográfico 2022 — IBGE)

| Dimensão | Indicador (Classificação) | Beiru / Tancredo Neves | Pernambués | Diferença (Beiru − Pern.) | Salvador (Município) |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Demográfica | População total (`observado`) | 38.329 | 52.564 | −14.235 (−27,1%) | 2.417.678 |
| Demográfica | Domicílios ocupados (`observado`) | 15.458 | 21.568 | −6.110 (−28,3%) | 959.423 |
| Demográfica | Densidade demográfica (`derivado`) | 23.425,5 hab/km² | 16.388,4 hab/km² | +7.037,1 (+42,9%) | 3.486,5 hab/km² |
| Demográfica | Média de moradores/domicílio (`observado`) | 2,5 hab/dom | 2,4 hab/dom | +0,1 (+4,2%) | 2,5 hab/dom |
| Demográfica | População de 0 a 14 anos (`derivado`) | 18,01% | 15,81% | +2,20 p.p. | 16,79% |
| Demográfica | População de 60 anos ou mais (`derivado`) | 14,99% | 15,04% | −0,05 p.p. | 16,53% |
| Econômica | Rendimento médio do responsável (`observado`) | R$ 2.035,87 | R$ 2.316,25 | −R$ 280,38 (−12,1%) | R$ 3.160,73 |
| Econômica | Rendimento mediano do responsável (`observado`) | R$ 1.212,00 | R$ 1.212,00 | R$ 0,00 (0,0%) | R$ 1.230,00 |
| Econômica | Razão média / mediana (`proxy`) | 1,680 | 1,911 | −0,231 (−12,1%) | 2,570 |
| Social | Taxa de alfabetização 15+ (`derivado`) | 95,04% | 96,76% | −1,72 p.p. | 96,63% |
| Habitacional | Água por rede geral (`derivado`) | 99,82% | 99,74% | +0,08 p.p. | 99,13% |
| Habitacional | Esgotamento adequado (`derivado`) | 98,16% | 98,76% | −0,60 p.p. | 94,86% |
| Habitacional | Coleta adequada de lixo (`derivado`) | 97,33% | 95,44% | +1,89 p.p. | 98,05% |
| Urbana | Entorno com via pavimentada (`derivado`) | 99,34% | 99,56% | −0,22 p.p. | 98,17% |
| Urbana | Entorno com iluminação pública (`derivado`) | 97,62% | 99,41% | −1,79 p.p. | 98,52% |
| Socioenergética | Entorno sem arborização (`proxy`) | **75,23%** | **65,66%** | **+9,57 p.p.** | 65,39% |
| Socioenergética | **IEVS Exploratório 40/30/30** (`proxy`) | **0,6052 (#82)** | **0,5788 (#106)** | **+0,0264** | N/A |

---

## 3. Respostas às 8 Questões do Desafio Analítico Obrigatório

### 1. Qual é o perfil demográfico de Beiru/Tancredo Neves e Pernambués?
Pernambués possui maior contingente populacional absoluto (**52.564** habitantes e **21.568** domicílios ocupados contra **38.329** habitantes e **15.458** domicílios ocupados em Beiru/Tancredo Neves). Entretanto, como Beiru/Tancredo Neves ocupa quase metade da área (`1,64 km²` vs. `3,21 km²`), sua **densidade demográfica atinge 23.425,5 hab/km²** — **42,9% maior** que a de Pernambués (`16.388,4 hab/km²`) e **6,7 vezes** a média de Salvador (`3.486,5 hab/km²`). Beiru/Tancredo Neves também exibe proporção maior de crianças e adolescentes de 0 a 14 anos (`18,01%` vs. `15,81%`), enquanto a parcela de idosos (60+) é semelhante (~`15%`).

### 2. Como se distribuem os indicadores de rendimento?
Ambos os bairros registram exatamente a mesma mediana de rendimento nominal do responsável: **R$ 1.212,00** (o salário mínimo de 2022), abaixo da mediana de Salvador (`R$ 1.230,00`). A diferença surge na média: **R$ 2.035,87** em Beiru/Tancredo Neves contra **R$ 2.316,25** em Pernambués (`-12,1%`) e **R$ 3.160,73** em Salvador. A razão média/mediana de `1,680` em Beiru (ante `1,911` em Pernambués e `2,570` em Salvador) revela menor presença de estratos de maior renda em Beiru/Tancredo Neves, com renda mais comprimida junto ao piso salarial.

### 3. Quais condições habitacionais podem representar vulnerabilidade?
Na cobertura formal básica, ambos superam a média municipal em água por rede geral (`99,82%` e `99,74%` vs. `99,13%`) e esgotamento adequado (`98,16%` e `98,76%` vs. `94,86%`). O principal ponto de vulnerabilidade habitacional observado está na **coleta adequada de lixo em Pernambués (`95,44%`)**, inferior à de Beiru/Tancredo Neves (`97,33%`) e à média de Salvador (`98,05%`), indicando bolsões de menor acessibilidade logística em áreas de ocupação densa ou encostas.

### 4. Quais diferenças existem na infraestrutura urbana?
Embora a pavimentação viária seja próxima (`99,34%` vs. `99,56%`), há duas assimetrias relevantes:
1. **Iluminação pública no entorno:** Beiru/Tancredo Neves registra `97,62%` (déficit de `2,38%`), contra `99,41%` em Pernambués (`-1,79 p.p.`).
2. **Arborização no entorno:** `75,23%` dos domicílios avaliados em Beiru/Tancredo Neves estão em faces de quadra sem árvores, quase **10 pontos percentuais acima** de Pernambués (`65,66%`) e da média municipal (`65,39%`).

### 5. Quais indicadores permitem discutir riscos de vulnerabilidade energética?
Sem microdados domiciliares de faturamento elétrico, os dados censitários permitem discutir **riscos potenciais** via proxies combinados:
- **Pressão orçamentária potencial:** mediana de `R$ 1.212,00` e menor rendimento médio em Beiru/Tancredo Neves reduzem a folga financeira para despesas com eletricidade e gás de cozinha.
- **Carga térmica e necessidade de resfriamento:** em Salvador (clima tropical quente e úmido), a combinação de **altíssima densidade urbana (23.425,5 hab/km²)** com **75,23% de entorno sem arborização** em Beiru/Tancredo Neves tende a intensificar ilhas de calor e desconforto térmico, aumentando a dependência de ventilação mecânica ou refrigeração.
- *Limitação fundamental:* baixa renda não comprova pobreza energética domiciliar, e iluminação pública na via não mede estabilidade nem qualidade da rede elétrica interna das residências.

### 6. Como os dados energéticos da Bahia contextualizam os territórios?
Na **EPE** (escala estadual da Bahia, 2011–2025), observa-se forte expansão da **Tarifa Social de Energia Elétrica (Baixa Renda)**: a participação passou de `23,09%` dos consumidores residenciais em 2015 (`1,17 milhão` de UCs) para `28,22%` em 2022 (`1,63 milhão`) e **`32,86%` em dezembro de 2025 (`2,05 milhões` de UCs)** — quase 1 em cada 3 domicílios ligados na Bahia. Ademais, `56,63%` dos consumidores residenciais baianos em 2025 (`59,94%` em 2022) consomem **até 100 kWh/mês**, e o consumo médio mensal na faixa Baixa Renda é de `100,1 kWh/mês` (vs. `113,1 kWh/mês` no convencional). No **IPEA**, embora o IVS da Bahia tenha caído de `0,552` (2000) para `0,215` (2024), o subíndice **Renda e Trabalho (`0,276` em 2024; `0,362` em 2022)** permanece bem acima do Brasil (`0,178` em 2024), confirmando a persistência da vulnerabilidade econômica no estado.

### 7. Que informações adicionais seriam necessárias para medir vulnerabilidade energética familiar diretamente?
Seriam necessários dados diretos em escala domiciliar ou de setor/alimentador:
1. Despesa mensal efetiva com eletricidade e GLP comparada à renda domiciliar disponível (métricas de comprometimento >10% da renda ou *Low Income High Costs*).
2. Microdados da concessionária (Neoenergia Coelba) anonimizados por setor censitário: cortes por inadimplência, regularidade/interrupções (**DEC/FEC**), perdas não técnicas e adesão efetiva à Tarifa Social frente ao CadÚnico.
3. Inventário habitacional sobre eficiência dos eletrodomésticos (geladeiras antigas, ar-condicionado), tipo de cocção (GLP vs. lenha/elétrico) e conforto térmico construtivo das moradias.

### 8. Que intervenções poderiam ser priorizadas, considerando evidências e limitações?
1. **Mitigação de ilhas de calor em Beiru/Tancredo Neves:** programas de arborização urbana viária e sombreamento verde comunitário nos trechos com maior adensamento demográfico (`75,23%` sem árvores e `23,4 mil hab/km²`).
2. **Eficiência energética e busca ativa para Tarifa Social:** mutirões de atualização do CadÚnico e programas de substituição de geladeiras e iluminação residencial (PBE/Procel) alinhados ao crescimento de usuários Baixa Renda na Bahia.
3. **Saneamento e iluminação pontuais:** reforço da coleta de resíduos em trechos críticos de Pernambués (`4,56%` de déficit) e cobertura de iluminação pública nos `2,38%` descobertos em Beiru/Tancredo Neves.
4. **Governança de dados:** cooperação entre prefeitura e distribuidora para monitorar interrupções e cobertura de Tarifa Social por bairro, respeitando a LGPD.

---

## 4. Desafio Adicional — IEVS Exploratório e Análise de Sensibilidade

Foi construído um **Índice Exploratório de Vulnerabilidade Socioenergética (IEVS)** exclusivamente para comparação relativa entre **169 bairros válidos de Salvador** (excluído `Aeroporto` por sigilo estatístico em variáveis do Censo 2022):

- **Dimensão Renda ($R_i$):** inverso do rendimento nominal mediano do responsável (`-V06006`), normalizado via Min-Max entre $[0, 1]$.
- **Dimensão Habitação ($H_i$):** média dos déficits de água por rede geral, esgoto adequado e coleta de lixo, normalizada via Min-Max entre $[0, 1]$.
- **Dimensão Urbana / Térmica ($U_i$):** média do déficit de pavimentação, déficit de iluminação pública e percentual de entorno sem arborização, normalizada via Min-Max entre $[0, 1]$.

$$\text{IEVS}_{\text{base}} = 0{,}40 \cdot R_i + 0{,}30 \cdot H_i + 0{,}30 \cdot U_i$$

| Cenário de Ponderação (Renda / Habitação / Urbana) | Beiru / Tancredo Neves (Score / Posição) | Pernambués (Score / Posição) | Extremo Máx. (Ilha de Maré) | Extremo Mín. (Horto Florestal) |
| :--- | :---: | :---: | :---: | :---: |
| **Base (40% / 30% / 30%)** | **0,6052 (#82)** | **0,5788 (#106)** | 1,0000 (#1) | 0,0428 (#169) |
| Pesos Iguais (33,3% / 33,3% / 33,3%) | 0,5631 (#84) | 0,5338 (#107) | 1,0000 (#1) | 0,0476 (#169) |
| Ênfase Renda (60% / 20% / 20%) | 0,7313 (#77) | 0,7137 (#104) | 1,0000 (#1) | 0,0285 (#169) |
| Ênfase Urbana (20% / 30% / 50%) | 0,5404 (#79) | 0,4937 (#110) | 1,0000 (#1) | 0,0692 (#169) |

**Conclusão de sensibilidade:** a ordenação relativa é estável — em todos os 4 cenários, **Beiru / Tancredo Neves** posiciona-se entre os 25 a 31 bairros mais vulneráveis que **Pernambués** na escala municipal.

> **Aviso metodológico obrigatório:** O IEVS Exploratório é um exercício analítico relativo aos bairros de Salvador e **não** deve ser interpretado como índice oficial ou medida validada de pobreza energética.
