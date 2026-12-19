# fraud-benchmarks-dashboard

Dashboard estático e **dataset aberto** dos benchmarks públicos dos relatórios
da Sumsub sobre fraude de identidade: taxa global por ano, setores, tipologias,
regiões, países, documentos, iGaming, cripto e APAC. São **111 registros** em
CSV e JSON, e **cada número carrega relatório, ano, link da fonte e nota de
método** — para ser citado, conferido e reutilizado sem virar número solto.

> **English summary:** A static dashboard and open dataset of the public
> benchmarks published in Sumsub's fraud reports — global identity-fraud rate
> by year, sectors, typologies, regions and countries. 111 records in CSV/JSON,
> each with report, year, source URL and method note. Facts cited with
> attribution; no report text or graphics copied. Vendor-sample bias and
> comparability limits are declared up front.

## O contexto: o que os relatórios da Sumsub mostram

A Sumsub verifica identidade para outras empresas — banco digital, corretora
de cripto, casa de apostas: foto do documento, selfie, prova de vida. Como faz
milhões de verificações, ela enxerga como os fraudadores atacam e publica
relatórios anuais. A história que eles contam, e que este dashboard organiza:

- **Até 2024, "democratização" da fraude:** a taxa global mais que dobrou,
  de 1,1% (2021) para 2,6% (2024) das verificações, porque atacar ficou barato
  com kits prontos de *fraud-as-a-service*. Documentos forjados eram 50% das
  tentativas e deepfakes cresceram 4x em um ano.
- **Em 2025, a "virada da sofisticação":** a taxa estabilizou em patamar alto
  (2,2%), mas o ataque ficou profissional e combinado — ataques em múltiplas
  etapas de 10% para 28% da fraude, forja documental assistida por IA de 0%
  para 2% dos documentos falsos.
- **76% da fraude acontece depois da abertura da conta**, não no cadastro.
- **O Brasil é ponto quente de deepfake:** taxa 5x a dos EUA e 10x a da
  Alemanha no início de 2025, no contexto da regulamentação das apostas.
- Os setores menos regulados são os mais atacados (mídia online e dating,
  6,3% em 2025; serviços financeiros, 2,7%; cripto, 2,2%).

O projeto irmão, [`fraud-typology-risk-engine`](https://github.com/tateitavaristch/fraud-typology-risk-engine),
transforma a taxonomia desses relatórios em regras de score explicáveis. Este
repositório faz o movimento complementar: transforma os **números** em dado
aberto, versionado e citável.

## O que o dashboard mostra

- **Destaques** com fonte ao lado: taxa global 2025, ataques em múltiplas
  etapas, fraude pós-KYC e deepfake no Brasil.
- **Série histórica** da taxa global (2021–2025).
- **Explorador do dataset** com filtros por categoria e ano e busca por
  dimensão/métrica (ex.: "deepfake", "Brasil", "dating"): gráfico de barras
  quando a unidade é única — para não misturar escalas — e tabela completa com
  valor, período, fonte linkada e nota de método de cada registro.

Sem framework, sem build e sem dependências externas: HTML, CSS e JavaScript
puros lendo `data/benchmarks.json` (com cópia embutida para abrir via arquivo).

## Glossário curto

- **Benchmark** — número de referência publicado; aqui, sempre com fonte e ano.
- **Fraude de primeira parte** — quem se verifica é o próprio fraudador
  (identidade sintética, deepfake, abuso de bônus, mula).
- **Fraude de terceira parte** — atacante externo se passa por pessoa real ou
  invade a conta dela (roubo de identidade, ATO, teste de cartão).
- **Participação** — fatia de um recorte (ex.: 21% da fraude de primeira
  parte). **Não é probabilidade** de um caso específico.
- **Taxa de fraude** — tentativas fraudulentas como % das verificações da
  base da Sumsub naquele recorte. Não é estatística nacional.
- **Pós-KYC** — depois da abertura da conta, durante o uso normal.

## Como rodar

```bash
git clone https://github.com/tateitavaristch/fraud-benchmarks-dashboard
cd fraud-benchmarks-dashboard
python3 -m http.server 8000
# abra http://localhost:8000
```

Ou simplesmente abra o `index.html` no navegador — nesse caso o dashboard usa
a cópia do dataset em `data/benchmarks.js`.

Para usar só os dados: `data/benchmarks.csv` ou `data/benchmarks.json`.
Para regenerar os arquivos a partir dos registros curados:
`python3 tools/build_dataset.py`. Testes: `python3 -m unittest discover -s tests`.

## Como o dataset foi montado

Entrada manual curada, sem scraping: cada número foi transcrito de página
pública oficial da Sumsub — Identity Fraud Report 2025–2026 e 2024, Crypto
Industry Report 2025, iGaming 2025 e APAC 2024 — e registrado com categoria,
métrica, dimensão, ano de referência, período, valor, unidade, relatório, URL
da fonte e nota de método. Nenhum material atrás de cadastro foi baixado;
nenhum texto, gráfico ou imagem dos relatórios foi copiado. O método completo,
o esquema dos campos e o changelog estão em
[docs/metodo-e-fontes.md](docs/metodo-e-fontes.md).

## Limites declarados

- **Viés de amostra de um fornecedor.** Todos os números vêm da base de
  verificações da Sumsub: clientes, setores e países onde ela opera, e as
  tentativas que os sistemas dela detectaram. Não são estatísticas nacionais
  nem do mercado inteiro; taxas por país refletem também onde ela tem volume.
- **Relatório de fornecedor é também material comercial.** As teses
  ("democratização", "sofisticação") são enquadramentos dela; pesquisas de
  opinião são amostras pequenas e autorrelatadas, e estão marcadas como tal
  na nota de método.
- **Nem tudo é comparável entre relatórios.** Categorias de setor mudaram
  (dating e mídia online separados em 2024, combinados em 2025); tipologias de
  2024 são participação geral, as de 2025 são por primeira/terceira parte.
  O dataset preserva o recorte original em vez de forçar uma série única.
- **Participação não é probabilidade.** Dizer que identidade sintética é 21%
  da fraude de primeira parte não diz a chance de um caso específico ser
  sintético, nem autoriza decisão automática sobre pessoas.
- **Transcrição manual pode errar.** Correções são bem-vindas via issue com a
  fonte; os testes garantem formato, fonte presente e consistência entre
  arquivos, não a verdade de cada número — a fonte linkada manda.

## Estrutura

```
index.html            # dashboard (sem build, sem dependências)
assets/               # style.css e app.js puros
data/                 # benchmarks.csv, benchmarks.json, benchmarks.js
tools/build_dataset.py# registros curados -> arquivos de dados
tests/                # validação do dataset
docs/                 # método, fontes e changelog
```

## Licença

MIT para o código e para a organização do dataset. Os fatos e números são dos
relatórios públicos da Sumsub, citados com atribuição e link; ao reutilizar,
cite a fonte original de cada registro, não só este repositório.
