# 0005: Retry com backoff exponencial

- **Status:** aceito
- **Data:** 2026-12-28

## Contexto

A API pode devolver erro 429 (limite de requisições) ou 5xx (instabilidade temporária). Erros 4xx que não são 429, como chave inválida, não se resolvem repetindo a chamada.

## Decisão

Repetir a chamada para 429 e 5xx, com até 5 tentativas no total. A espera é de 2, 4, 8 e 16 segundos, ou o valor do cabeçalho `Retry-After`, quando ele existir. A última tentativa não espera antes de desistir. Erros 4xx que não são 429 falham na hora.

## Consequências

- Uma execução com instabilidade pode levar até cerca de 30 segundos a mais.
- A quantidade de tentativas usadas fica registrada na auditoria, no campo `tentativas`.
- O comportamento foi testado com mocks em `tests/test_retry.py`. A confirmação com um 429 real da API ainda está pendente de acontecer em abiente de produção para efetivar a validação.
