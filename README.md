# Pipeline de dados de criptomoedas (CoinGecko)

Pipeline de dados de ponta a ponta que coleta cotações da API pública da CoinGecko, armazena em camadas no Databricks com arquitetura medalhão e transforma os dados com dbt. Roda de forma agendada no GitHub Actions, com testes de qualidade e CI em cada pull request.

Projeto de portfólio, construído com ferramentas gratuitas.

## Sobre o desenvolvimento

Projeto utilizando IA apenas como copiloto e auxiliar em algumas tomadas de decisão. Não foi pedido para a que a ia criasse tudo ou parte ou qualquer coisa de forma automatica e autonoma. A maneira de aprendizado foi que Eu deveria solicitar o que ela deveria fazer parte por parte, função por função, chamada por chamada, a cada passo e eu ia implementando no codigo da maneira que eu achasse que deveria, para aprender e verificar o que estava sendo feito, não que ela criasse todo ou parte do projeto sozinha sem que eu soubesse o que estava sendo feito.

## Destaques técnicos

- **Arquitetura medalhão** em três camadas (bronze, silver e gold), com Delta Lake no Databricks.
- **Ingestão resiliente:** cliente HTTP com retry e backoff exponencial para erros 429 e 5xx, respeitando o cabeçalho `Retry-After`.
- **Carga idempotente:** reexecutar a carga não duplica dados, porque cada batch é identificado por um `batch_id` único.
- **Transformações com dbt:** modelos versionados, referências entre camadas (`ref` e `source`) e testes de qualidade (não nulos e ausência de duplicidade por snapshot).
- **Observabilidade:** toda execução gera um registro em JSON Lines com status, número de registros, tentativas, duração e erro, quando houver.
- **Automação:** execução diária no GitHub Actions, com segredos gerenciados pelo próprio GitHub.
- **CI em pull requests:** lint com ruff, testes automatizados do retry e validação do projeto dbt com `dbt parse`, sem tocar no warehouse.
- **Decisões documentadas:** registros curtos de decisões de arquitetura (ADRs), com contexto, alternativas e consequências.

## Arquitetura

```
CoinGecko API
     │  GitHub Actions (execução diária)
     ▼
Ingestão (Python, requests)  ──►  data/bronze/  (JSON cru, staging local)
     │
     ▼
Carga bronze (databricks-sql-connector)
     │
     ▼
Databricks (Delta Lake)
  bronze.coins_markets   →  resposta crua da API, com batch_id e ingested_at
  silver.coins_markets   →  colunas tipadas, deduplicadas e testadas (dbt)
  gold.coins_daily       →  preço médio, mínimo e máximo por moeda e dia (dbt)
```

### Camadas do medalhão

- **Bronze:** guarda a resposta da API sem nenhuma alteração, com metadados de ingestão. Serve como fonte da verdade e permite reprocessar as camadas seguintes sem chamar a API de novo.
- **Silver:** converte o JSON em colunas tipadas, padroniza tipos de data e remove duplicatas do mesmo snapshot. É onde a qualidade é validada com testes do dbt.
- **Gold:** agregações prontas para análise, como preço médio, mínimo e máximo diários por moeda.

## Stack

- **Ingestão:** Python e requests
- **Armazenamento e processamento:** Databricks Free Edition, Delta Lake e SQL Warehouse serverless
- **Transformação e testes:** dbt-core e dbt-databricks
- **Orquestração:** GitHub Actions
- **CI:** GitHub Actions, com ruff, testes em Python e dbt parse

## Estrutura do repositório

```
ingestion/          cliente da API (retry com backoff), carga na bronze e auditoria
dbt/                modelos silver e gold, testes e configuração do dbt
docs/decisoes/      registros de decisões de arquitetura (ADRs)
tests/              testes do retry, sem chamadas reais à API
.github/workflows/  ingestao.yml (execução diária) e ci.yml (validação em PRs)
```

## Como rodar localmente

1. Crie um arquivo `.env` na raiz com `COINGECKO_API_KEY`, `DATABRICKS_TOKEN`, `DATABRICKS_HOST` e `DATABRICKS_HTTP_PATH`.
2. Instale as dependências: `pip install requests python-dotenv databricks-sql-connector dbt-core dbt-databricks`.
3. Rode a ingestão: `python ingestion/main.py`.
4. Carregue na bronze: `python ingestion/load_bronze.py`.
5. Rode as transformações e os testes: `cd dbt && dbt build`.

## Decisões de arquitetura

- [0001: Orquestração com GitHub Actions](docs/decisoes/0001-orquestracao-github-actions.md)
- [0002: Fonte de dados CoinGecko (plano Demo)](docs/decisoes/0002-fonte-coingecko.md)
- [0003: Bronze como JSON cru com envelope de metadados](docs/decisoes/0003-bronze-json-cru.md)
- [0004: Carga idempotente na bronze](docs/decisoes/0004-carga-idempotente-bronze.md)
- [0005: Retry com backoff exponencial](docs/decisoes/0005-retry-backoff.md)

## Limitações conhecidas

- O plano Demo da CoinGecko limita o histórico a 365 dias, e a carga histórica só se acumula a partir da ingestão diária.
- A Databricks Free Edition tem cota de uso diária e restringe a saída de rede a domínios confiáveis. Por isso, a ingestão roda no GitHub Actions, e não no Databricks.
- A auditoria existe hoje como artefato do GitHub Actions, e ainda não foi levada para uma tabela no Databricks.
- O comportamento do retry foi testado com simulações. A confirmação com um erro 429 real da API está pendente.

## Próximos passos

- Levar a auditoria para uma tabela no Databricks, para consulta junto com as demais camadas.
- Confirmar o retry com um erro 429 real da API.
- Avaliar a camada gold com mais métricas, como variação diária e ranking.

