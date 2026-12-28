# 0001: Orquestração com GitHub Actions

- **Status:** aceito
- **Data:** 2026-12-28

## Contexto

O projeto usa a Databricks Free Edition. Segundo a documentação oficial, o acesso de saída para a internet é restrito a uma lista de domínios confiáveis, e os jobs rodam só em serverless, com no máximo 5 tarefas simultâneas. A ingestão precisa chamar a API da CoinGecko (`api.coingecko.com`), e esse domínio não foi confirmado na lista de domínios permitidos.

## Decisão

Orquestrar o pipeline com um workflow agendado no GitHub Actions, uma vez por dia. O mesmo job executa a ingestão na CoinGecko, a carga na bronze do Databricks e o `dbt build`. O Databricks é usado como armazenamento e processamento SQL, via SQL Warehouse.

## Alternativas consideradas

- **Databricks Workflows:** descartado, porque a ingestão depende de acesso à CoinGecko a partir do próprio Databricks, o que não é garantido na Free Edition.
- **Execução manual no PC:** descartada, porque não atende ao agendamento diário.

## Consequências

- O pipeline depende do GitHub Actions e dos secrets cadastrados no repositório.
- O agendamento pode atrasar alguns minutos, porque o GitHub não garante o horário exato.
- Em repositórios públicos, o GitHub desativa workflows agendados após 60 dias sem atividade.
- A auditoria fica como artefato da execução, e não em uma tabela no Databricks. Isso é pendência da observabilidade.Que será tratado futuramente.