# 0002: Fonte de dados CoinGecko (plano Demo)

- **Status:** aceito
- **Data:** 2026-12-28

## Contexto

O projeto precisa de cotações de criptomoedas com frequência, histórico e dados de mercado, usando apenas ferramentas gratuitas.

## Decisão

Usar a API pública da CoinGecko, no plano Demo, com a chave lida da variável de ambiente `COINGECKO_API_KEY`. Os endpoints em uso são `/coins/markets` (uma chamada por execução, com `per_page=250`) e `/coins/{id}/market_chart`, previsto para as séries históricas.

## Consequências

- O plano Demo tem limite de 10.000 chamadas por mês e 100 por minuto.
- O histórico é limitado a 365 dias: `days=max` é rejeitado e `days=365` funciona. A série histórica se acumula a partir da ingestão diária.
- O endpoint `market_chart` consome uma chamada por moeda, então o número de moedas acompanhadas precisa caber na cota mensal.
- O modo sem chave não é usado no agendamento, porque o limite por IP é muito baixo.