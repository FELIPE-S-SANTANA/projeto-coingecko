# Pipeline de dados de criptomoedas (CoinGecko)

Pipeline de ponta a ponta que coleta cotações da API pública da CoinGecko, armazena em camadas no Databricks e transforma os dados com dbt. Roda de forma agendada no GitHub Actions. 
Projeto de portfólio e aprendizado, usando apenas ferramentas gratuitas.
Projeto utilizando IA apenas como copiloto e auxiliar em algumas tomadas de decisão. Não foi pedido para a que a ia criasse tudo ou parte ou qualquer coisa de forma automatica e autonoma. A maneira de aprendizado foi que Eu deveria solicitar
o que ela deveria fazer parte por parte, função por função, chamada por chamada, a cada passo e eu ia implementando no codigo da maneira que eu achasse que deveria, para aprender e verificar o que estava sendo feito, não que ela criasse todo ou parte do projeto sozinha sem que eu soubesse o que estava sendo feito.


## Arquitetura

```
CoinGecko API
     │  (GitHub Actions, 1x por dia)
     ▼
Ingestão (Python + requests)  ──►  data/bronze/  (JSON cru, staging local)
     │
     ▼
Carga bronze (databricks-sql-connector)
     │
     ▼
Databricks (Delta Lake)
  bronze.coins_markets   →  JSON cru com batch_id e ingested_at
  silver.coins_markets   →  tipado, deduplicado, testado (dbt)
  gold.coins_daily       →  médias, mínimos e máximos diários (dbt)
```

A camada bronze guarda a resposta da API sem alterações. A silver converte o JSON em colunas tipadas. A gold agrega por moeda e por dia.

## Stack

- **Ingestão:** Python e requests
- **Armazenamento e processamento:** Databricks Free Edition, Delta Lake e SQL Warehouse serverless
- **Transformação e testes:** dbt-core e dbt-databricks
- **Orquestração:** GitHub Actions, com execução diária
- **Observabilidade:** logs de execução em JSON Lines, com `status`, `tentativas` e `duracao_s`

## Estrutura

```
ingestion/        cliente da API (retry com backoff) e carga na bronze
dbt/              modelos silver e gold, testes e configuração do dbt
docs/decisoes/    registros de decisões de arquitetura (ADRs)
tests/            testes do retry, sem chamadas reais à API
.github/workflows/ingestao.yml   agendamento diário
```

## Como rodar localmente

1. Crie um arquivo `.env` na raiz com as variáveis: `COINGECKO_API_KEY`, `DATABRICKS_TOKEN`, `DATABRICKS_HOST` e `DATABRICKS_HTTP_PATH`.
2. Instale as dependências: `pip install requests python-dotenv databricks-sql-connector dbt-core dbt-databricks`.
3. Rode a ingestão: `python ingestion/main.py`.
4. Carregue na bronze: `python ingestion/load_bronze.py`.
5. Rode as transformações e testes: `cd dbt && dbt build`.

## Decisões de arquitetura

- [0001: Orquestração com GitHub Actions](docs/decisoes/0001-orquestracao-github-actions.md)
- [0002: Fonte de dados CoinGecko (plano Demo)](docs/decisoes/0002-fonte-coingecko.md)
- [0003: Bronze como JSON cru com envelope de metadados](docs/decisoes/0003-bronze-json-cru.md)
- [0004: Carga idempotente na bronze](docs/decisoes/0004-carga-idempotente-bronze.md)
- [0005: Retry com backoff exponencial](docs/decisoes/0005-retry-backoff.md)

## Limitações conhecidas

- O plano Demo da CoinGecko limita o histórico a 365 dias.
- A Databricks Free Edition tem cota de uso diária e restringe a saída de rede a domínios confiáveis.
- A auditoria ainda existe só como artefato do GitHub Actions, não em tabela no Databricks.

## Próximos passos

- Levar a auditoria para uma tabela no Databricks.
- Adicionar CI com lint e `dbt build` em cada pull request.
- Confirmar o comportamento do retry com um 429 real da API.