# 0003: Bronze como JSON cru com envelope de metadados

- **Status:** aceito
- **Data:** 2026-12-28

## Contexto

A camada bronze precisa preservar a resposta da API para permitir reprocessamento sem nova chamada à fonte.

## Decisão

Cada execução grava um arquivo JSON com um envelope: `batch_id`, `ingested_at`, `endpoint`, `registros` e `payload`. O `payload` é a resposta da API, sem alterações. Localmente, os arquivos ficam em `data/bronze/`. No Databricks, a tabela `workspace.bronze.coins_markets` guarda uma linha por batch, com o `payload` como texto JSON.

## Consequências

- A silver precisa converter o `payload` em colunas, com `from_json`.
- Os arquivos locais são de staging e não entram no Git (`data/` está no `.gitignore`).
- Um reprocessamento não precisa chamar a API de novo, desde que o batch esteja na tabela.