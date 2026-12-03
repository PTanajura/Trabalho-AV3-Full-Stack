# Catálogo de Indicadores e Fontes Oficiais

Projeto: **Observatório de Vulnerabilidade Socioenergética de Salvador**  
Territórios principais: **Beiru / Tancredo Neves** (`CD_BAIRRO = 2927408018`) e **Pernambués** (`CD_BAIRRO = 2927408117`), Salvador/BA.  
Referência municipal/estadual: **Salvador** (`CD_MUN = 2927408`), **Bahia** (`CD_UF = 29`), **Nordeste** (`2`) e **Brasil** (`0`).

---

## 1. Verificação de Equivalência Geográfica (Beiru / Tancredo Neves)

Na base oficial do **IBGE — Censo Demográfico 2022** (tanto nos arquivos CSV `Agregados_por_bairros_*_BR.csv` quanto na malha oficial `BA_bairros_CD2022.gpkg`), **Beiru e Tancredo Neves constituem um único bairro oficial unificado**:
- `CD_BAIRRO`: `2927408018`
- `NM_BAIRRO`: `Beiru / Tancredo Neves`
- `NM_SUBDIST`: `São Caetano` (`CD_SUBDIST = 29274080522`)
- `AREA_KM2`: `1,6362079 km²`

**Pernambués** possui os seguintes identificadores oficiais:
- `CD_BAIRRO`: `2927408117`
- `NM_BAIRRO`: `Pernambués`
- `NM_SUBDIST`: `São Caetano` (`CD_SUBDIST = 29274080522`)
- `AREA_KM2`: `3,2073876 km²`

> Observação técnica de codificação: os arquivos CSV do Censo 2022 por bairro utilizam delimitador `;`, separador decimal `,` e codificação `cp1252` (`latin-1`), enquanto o GeoPackage oficial `BA_bairros_CD2022.gpkg` utiliza `UTF-8` e sistema de referência `SIRGAS 2000 (EPSG:4674)`.

---

## 2. Fontes Oficiais Verificadas

| ID | Instituição | Base / Conjunto | Escalas Disponíveis | Período | Acesso / Arquivo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `IBGE_CENSO_2022` | IBGE | Censo Demográfico 2022 — Agregados por Bairros, Municípios e Setores + Entorno + Renda do Responsável | Bairro, Setor Censitário e Município | 2022 | `ftp.ibge.gov.br/Censos/Censo_Demografico_2022/` |
| `IPEA_AVS` | IPEA | Atlas da Vulnerabilidade Social (séries `AVS_IVS`, `AVS_IVSIU`, `AVS_IVSCH`, `AVS_IVSRT` via Ipeadata OData v4) | Brasil, Regiões e Estados (Bahia) | 2000, 2010–2024 | `https://www.ipeadata.gov.br/api/odata4/` |
| `EPE_ANUARIO` | EPE | Anuário Estatístico de Energia Elétrica — Dados Brutos (`Dados brutos.xlsx`) | Unidade da Federação (Bahia) | 2011–2025 | `https://www.epe.gov.br/sites-pt/publicacoes-dados-abertos/dados-abertos/Documents/Dados%20brutos.xlsx` |

---

## 3. Catálogo de Indicadores (22 indicadores verificados)

### Classificação obrigatória
- **Dado observado:** valor publicado diretamente pela fonte oficial para o território e período.
- **Indicador derivado:** cálculo determinístico sobre variáveis oficiais com fórmula documentada.
- **Proxy/estimativa:** aproximação de fenômeno não medido diretamente; exige justificativa e limitações explícitas.

| # | Código | Nome do Indicador | Dimensão | Fonte | Escala | Ano(s) | Unidade | Classificação | Fórmula / Variáveis Oficiais | Limitações |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `pop_total` | População residente total | Demográfica | IBGE Censo 2022 | Bairro, Setor, Município | 2022 | pessoas | Dado observado | `basico.v0001` | Reflete o recorte censitário de 2022; não capta população flutuante. |
| 2 | `domicilios_total` | Total de domicílios | Demográfica | IBGE Censo 2022 | Bairro, Setor, Município | 2022 | domicílios | Dado observado | `basico.v0002` | Inclui domicílios ocupados, vagos e de uso ocasional. |
| 3 | `domicilios_ocupados` | Domicílios particulares ocupados (DPPO + DPIO) | Demográfica | IBGE Censo 2022 | Bairro, Setor, Município | 2022 | domicílios | Dado observado | `basico.v0007` | Agregação de particulares permanentes e improvisados ocupados. |
| 4 | `densidade_demografica` | Densidade demográfica | Demográfica | IBGE Censo 2022 | Bairro, Município | 2022 | hab/km² | Indicador derivado | `v0001 / AREA_KM2` | Calculado sobre a área total do polígono do bairro (inclui áreas não residenciais/verdes). |
| 5 | `media_moradores_domicilio` | Média de moradores por domicílio ocupado | Demográfica | IBGE Censo 2022 | Bairro, Setor, Município | 2022 | hab/dom | Dado observado | `basico.v0005` | Média aritmética oculta sobrelotação pontual em domicílios específicos. |
| 6 | `pct_jovens_0_14` | Proporção de população de 0 a 14 anos | Demográfica | IBGE Censo 2022 | Bairro, Município | 2022 | % | Indicador derivado | `(V01031 + V01032 + V01033) / V01006 * 100` | Depende da cobertura da variável de moradores em domicílios (`V01006`). |
| 7 | `pct_idosos_60_mais` | Proporção de população com 60 anos ou mais | Demográfica | IBGE Censo 2022 | Bairro, Município | 2022 | % | Indicador derivado | `(V01040 + V01041) / V01006 * 100` | População idosa é mais sensível a extremos térmicos e interrupções de energia/água. |
| 8 | `renda_media_responsavel` | Rendimento nominal médio mensal do responsável | Econômica | IBGE Censo 2022 | Bairro, Município | 2022 | R$ | Dado observado | `renda.V06004` | Refere-se apenas a responsáveis com rendimento; média é sensível a valores extremos. |
| 9 | `renda_mediana_responsavel` | Rendimento nominal mediano mensal do responsável | Econômica | IBGE Censo 2022 | Bairro, Município | 2022 | R$ | Dado observado | `renda.V06006` | Não capta renda não monetária nem renda total per capita de todos os moradores. |
| 10 | `razao_media_mediana_renda` | Razão rendimento médio / mediano | Econômica | IBGE Censo 2022 | Bairro, Município | 2022 | razão | Proxy/estimativa | `V06004 / V06006` | Proxy de concentração/assimetria de renda intrabairro; não substitui índice de Gini domiciliar. |
| 11 | `taxa_alfabetizacao_15_mais` | Taxa de alfabetização (15 anos ou mais) | Social | IBGE Censo 2022 | Bairro, Município | 2022 | % | Indicador derivado | `V00900 / (V00900 + V00901) * 100` | Mede autodeclaração de saber ler e escrever; não avalia escolaridade formal completa. |
| 12 | `ivs_global` | Índice de Vulnerabilidade Social (IVS) | Social | IPEA (Ipeadata) | Estado (BA), Região (NE), Brasil | 2000, 2010–2024 | índice (0–1) | Dado observado | Série `AVS_IVS` | Escala estadual/nacional no Ipeadata; não pode ser atribuído diretamente aos bairros. |
| 13 | `ivs_infraestrutura_urbana` | IVS — Subíndice Infraestrutura Urbana | Social / Urbana | IPEA (Ipeadata) | Estado (BA), Região (NE), Brasil | 2000, 2010–2024 | índice (0–1) | Dado observado | Série `AVS_IVSIU` | Contextualiza tendência estadual de saneamento/mobilidade; não substitui dados locais. |
| 14 | `ivs_capital_humano` | IVS — Subíndice Capital Humano | Social | IPEA (Ipeadata) | Estado (BA), Região (NE), Brasil | 2000, 2010–2024 | índice (0–1) | Dado observado | Série `AVS_IVSCH` | Reflete saúde e educação em escala agregada da Bahia. |
| 15 | `ivs_renda_trabalho` | IVS — Subíndice Renda e Trabalho | Econômica / Social | IPEA (Ipeadata) | Estado (BA), Região (NE), Brasil | 2000, 2010–2024 | índice (0–1) | Dado observado | Série `AVS_IVSRT` | Medido em escala estadual; serve como linha de base macroeconômica da Bahia. |
| 16 | `pct_agua_rede_geral` | Domicílios com rede geral de água | Habitacional | IBGE Censo 2022 | Bairro, Setor, Município | 2022 | % | Indicador derivado | `V00111 / V00001 * 100` | Ter ligação à rede não garante regularidade/pressão contínua no abastecimento. |
| 17 | `pct_esgoto_adequado` | Domicílios com esgotamento sanitário adequado | Habitacional | IBGE Censo 2022 | Bairro, Setor, Município | 2022 | % | Indicador derivado | `(V00309 + V00310) / V00001 * 100` | Considera rede geral/pluvial e fossa séptica ligada à rede; não mede tratamento final. |
| 18 | `pct_lixo_adequado` | Domicílios com coleta adequada de lixo | Habitacional | IBGE Censo 2022 | Bairro, Setor, Município | 2022 | % | Indicador derivado | `(V00397 + V00398) / V00001 * 100` | Soma coleta domiciliar direta e caçamba; não mede frequência semanal da coleta. |
| 19 | `pct_iluminacao_publica` | Domicílios em face com iluminação pública | Urbana | IBGE Censo 2022 (Entorno) | Bairro, Município | 2022 | % | Indicador derivado | `V05012 / (V05012 + V05013) * 100` | Mede presença de ponto de luz na face de quadra; **não** mede qualidade/continuidade da rede residencial. |
| 20 | `pct_via_pavimentada` | Domicílios em face com via pavimentada | Urbana | IBGE Censo 2022 (Entorno) | Bairro, Município | 2022 | % | Indicador derivado | `V05006 / (V05006 + V05007) * 100` | Baseado nos domicílios em setores escolhidos para aplicação do entorno (`V05000`). |
| 21 | `pct_sem_arborizacao` | Domicílios em face sem arborização | Urbana / Socioenergética | IBGE Censo 2022 (Entorno) | Bairro, Município | 2022 | % | Proxy/estimativa | `V05030 / (V05030 + V05031 + V05032 + V05033) * 100` | **Proxy de exposição ao desconforto térmico urbano** (menor sombreamento tende a elevar carga térmica e necessidade de climatização); não mede temperatura interna nem posse de ventilador/ar-condicionado. |
| 22 | `epe_consumo_residencial_mwh` | Consumo residencial de energia elétrica (Convencional vs. Baixa Renda) | Energética | EPE (Anuário) | Estado (Bahia) | 2011–2025 | MWh | Dado observado | Soma anual de `Consumo` onde `UF='BA'` e `Setor N1='Residencial'`, segmentado por `Setor N2` (`Baixa Renda` vs. `Convencional`) | Escala **estadual (Bahia)** — proibido inferir consumo de Beiru/Tancredo Neves ou Pernambués a partir do total baiano. |

### Indicadores energéticos estaduais adicionais da EPE (Bahia, 2011–2025)
- `epe_consumidores_baixa_renda_pct`: participação percentual das unidades consumidoras residenciais enquadradas na Tarifa Social (`Baixa Renda`) sobre o total residencial na Bahia (referência dezembro de cada ano).
- `epe_consumo_medio_mensal_kwh`: consumo médio mensal por unidade consumidora (`(Consumo_anual_MWh * 1000) / soma_consumidores_12m`) separando `Baixa Renda` e `Convencional` (indicador derivado).
- `epe_pct_faixa_ate_100kwh`: percentual de consumidores residenciais na faixa de até 100 kWh/mês (`0-30 kWh` + `31-100 kWh`), útil como contexto estadual de restrição de consumo/baixo porte (proxy estadual).

### Desafio Adicional — IEVS Exploratório (Bairros de Salvador)
- `ievs_exploratorio`: **Índice Exploratório de Vulnerabilidade Socioenergética**, construído por normalização Min-Max entre os bairros oficiais de Salvador (169 bairros com cobertura completa; 1 bairro suprimido por sigilo estatístico) nas dimensões:
  1. **Econômica (peso 40%):** inverso do rendimento mediano do responsável (`V06006`);
  2. **Habitacional (peso 30%):** déficit composto de água, esgoto e lixo (`100 - média(água, esgoto, lixo)`);
  3. **Condições Urbanas / Térmicas (peso 30%):** déficit de pavimentação, iluminação pública e arborização no entorno.
- **Limitação explícita:** trata-se de índice exploratório comparativo relativo aos bairros de Salvador, **não** configurando índice oficial nem medição direta de pobreza energética domiciliar (que exigiria dados de tarifa paga, renda total domiciliar, interrupções DEC/FEC por alimentador e eficiência dos eletrodomésticos).
