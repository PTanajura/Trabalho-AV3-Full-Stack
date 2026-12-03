# Relatório de Qualidade dos Dados (ETL)

Gerado automaticamente em: **2026-12-03** pelo script `etl/transform_data.py`.

## 1. Resumo da Ingestão e Padronização

- **Bairros de Salvador processados (IBGE Censo 2022):** 170 bairros oficiais (`CD_MUN = 2927408`).
- **Polígonos exportados para GeoJSON:** 173 bairros + 172 setores censitários dos bairros-alvo.
- **Séries IPEA (Ipeadata AVS):** 4 séries (`AVS_IVS`, `AVS_IVSIU`, `AVS_IVSCH`, `AVS_IVSRT`) para Bahia, Nordeste e Brasil (2000, 2010–2024).
- **Série EPE (Anuário Estatístico):** 15 anos consolidados para a Bahia (`2011`–`2025`).

---

## 2. Validação dos Territórios-Alvo vs. Salvador (Censo 2022)

| Indicador | Beiru / Tancredo Neves | Pernambués | Salvador (Município) |
| :--- | ---: | ---: | ---: |
| População total (`pop_total`) | 38,329 | 52,564 | 2,417,678 |
| Domicílios ocupados (`domicilios_ocupados`) | 15,458 | 21,568 | 959,423 |
| Densidade demográfica (`hab/km²`) | 23,425.5 | 16,388.4 | 3,486.5 |
| Renda média do responsável (`R$`) | R$ 2,035.87 | R$ 2,316.25 | R$ 3,160.73 |
| Renda mediana do responsável (`R$`) | R$ 1,212.00 | R$ 1,212.00 | R$ 1,230.00 |
| Alfabetização 15+ (`%`) | 95.04% | 96.76% | 96.63% |
| Água rede geral (`%`) | 99.82% | 99.74% | 99.13% |
| Esgoto adequado (`%`) | 98.16% | 98.76% | 94.86% |
| Coleta adequada de lixo (`%`) | 97.33% | 95.44% | 98.05% |
| Via pavimentada (`%`) | 99.34% | 99.56% | 98.17% |
| Iluminação pública (`%`) | 97.62% | 99.41% | 98.52% |
| Entorno sem arborização (`%`) | 75.23% | 65.66% | 65.39% |
| **IEVS Exploratório (0–1)** | **0.6052** | **0.5788** | N/A (índice relativo intrabairro) |

---

## 3. Tratamento de Ausências, Supressões e Inconsistências

1. **Codificação e separadores:** os CSVs do IBGE vieram em `cp1252` com `;` e vírgula decimal; todos foram normalizados para `UTF-8` e ponto flutuante padrão.
2. **Territórios-alvo (`2927408018` e `2927408117`):**
   - Ocorrências ausentes/suprimidas em Beiru / Tancredo Neves: **0**.
   - Ocorrências ausentes/suprimidas em Pernambués: **0**.
   - Todos os 17 indicadores primários do IBGE estão **100% completos** para os dois bairros-alvo e para o município de Salvador.
3. **Demais bairros de Salvador:**
   - Total de campos suprimidos (`X` por sigilo estatístico ou `.` sem ocorrência) encontrados nos 170 bairros: **25**.
   - Bairros com cálculo completo do IEVS Exploratório: **169 de 170**.
   - Bairros excluídos do IEVS por supressão/ausência em ao menos uma dimensão (1): Aeroporto (2927408002).
4. **Cuidados de escala (IPEA e EPE):**
   - Nenhuma série estadual da Bahia (`IPEA_AVS` e `EPE_ANUARIO`) foi duplicada para os códigos de bairro; elas permanecem vinculadas exclusivamente aos territórios `29` (Bahia), `2` (Nordeste) e `0` (Brasil).
   - Na EPE (2025), o total de consumidores residenciais da Bahia em dezembro foi de **6,239,343** UCs, sendo **32.86%** enquadradas em Tarifa Social (Baixa Renda).
