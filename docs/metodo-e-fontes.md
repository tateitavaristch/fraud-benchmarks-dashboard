# Método e fontes

## Fontes

Só páginas públicas oficiais da Sumsub. Nenhum material atrás de formulário
de cadastro foi baixado, e nenhum texto, gráfico ou imagem foi copiado —
apenas fatos e números, com atribuição.

| Relatório | Ano | URL oficial |
|---|---|---|
| Identity Fraud Report 2025–2026 | 2025 | https://sumsub.com/fraud-report-2025/ |
| Identity Fraud Report 2024 | 2024 | https://sumsub.com/fraud-report-2024/ |
| Crypto Industry Report 2025 | 2025 | https://sumsub.com/lp/crypto-report/ |
| State of Identity Verification in the iGaming Industry 2025 | 2025 | https://sumsub.com/igaming-report-2025/ |
| APAC Identity Fraud Report 2024 | 2024 | https://sumsub.com/files/apac_identity_fraud_report_2024.pdf |

## Esquema dos campos

| Campo | Significado |
|---|---|
| `id` | Identificador estável do registro (`bm-001`…) |
| `categoria` | Agrupamento para filtro no dashboard |
| `metrica` | O que o número mede |
| `dimensao_tipo` | Tipo do recorte: global, setor, região, país, tipologia, documento, etapa, verificação, pesquisa |
| `dimensao` | O recorte concreto (ex.: Brasil, dating, deepfake) |
| `ano_referencia` | Ano ao qual o número se refere |
| `periodo` | Período exato como publicado (ex.: Q1/2025, 2023–2024) |
| `valor` | Número como publicado |
| `unidade` | Unidade e denominador (ex.: % das verificações) |
| `relatorio` / `ano_relatorio` | Relatório de origem |
| `fonte_url` | Página oficial onde o número foi conferido |
| `nota_metodo` | Ressalva de leitura: base amostral, autorrelato, comparabilidade |

## Regras de curadoria

1. Só entra número com fonte pública citada; um registro por número.
2. O recorte original é preservado: se a categoria mudou entre relatórios,
   os registros coexistem com nota de cautela, sem fusão forçada.
3. Participação, taxa, crescimento e múltiplo são unidades distintas e nunca
   são somados nem plotados na mesma escala.
4. Pesquisa de opinião entra marcada como autorrelato, separada dos dados de
   verificação.
5. Correção de número exige fonte; o changelog registra a mudança.

## Regeneração

Os registros curados vivem em `tools/build_dataset.py`;
`python3 tools/build_dataset.py` regrava `data/benchmarks.csv`,
`data/benchmarks.json` e `data/benchmarks.js` (cópia para abrir o dashboard
via `file://`). Os testes em `tests/` validam fonte presente em todo registro,
faixas plausíveis, ausência de duplicados e consistência entre os três
arquivos.

## Changelog

- **0.1.0 (19/12/2026)** — primeira versão: 111 registros dos cinco relatórios
  acima, dashboard estático com filtros e tabela com fonte por registro.
