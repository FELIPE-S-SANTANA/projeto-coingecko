# 0004: Carga idempotente na bronze

- **Status:** aceito
- **Data:** 2026-12-28

## Contexto

O script de carga pode ser executado mais de uma vez, seja manualmente ou pelo agendamento, e os mesmos arquivos continuam na pasta local.

## Decisão

Antes de inserir, o `load_bronze.py` verifica se o `batch_id` já existe na tabela. Se existir, o arquivo é pulado. Cada execução processa todos os arquivos da pasta local, em ordem.

## Consequências

- Rodar o script de novo não duplica dados.
- A verificação depende do `batch_id`, então ele precisa ser único por execução. Hoje ele é um UUID gerado a cada chamada.
- Se a tabela for apagada, a próxima carga reinsere tudo o que estiver na pasta local. Por isso a pasta não deve ser apagada antes da carga.