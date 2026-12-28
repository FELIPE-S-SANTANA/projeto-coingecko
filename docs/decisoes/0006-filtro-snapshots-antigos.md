# 0006: Filtro de snapshots antigos na silver

- **Status:** aceito
- **Data:** 2026-12-28

## Contexto

A carga da CoinGecko traz, junto com as moedas ativas, alguns registros com `last_updated` de meses atrás e `current_price` igual a 1. Na consulta de conferência, apareceram dois casos: `tradable-na-rent-financing-platform-sstn` (última atualização em 2026-10-20) e `tradable-singapore-fintech-ssl-2` (última atualização em 2026-07-10). Os dois têm preço fixo em 1 e não são negociados de verdade.

Esses registros entravam na gold como dias próprios, com preço médio igual a 1. No gráfico, isso aparece como um ponto falso.

## Decisão

Filtrar na silver os snapshots cujo `last_updated` esteja mais de 7 dias antes do `ingested_at` da carga. A silver é a camada de limpeza do projeto, então o tratamento fica lá, e não no dashboard.

## Alternativas consideradas

- **Manter tudo:** a gold refletiria exatamente a resposta da API, mas os pontos falsos continuariam no histórico e nas médias.
- **Filtrar só no dashboard:** resolveria o gráfico, mas a gold continuaria com dados ruins, e qualquer outra consulta cairia no mesmo problema.

## Consequências

- A regra de 7 dias é um parâmetro escolhido por mim. Ela pode ser ajustada se surgir um caso legítimo de moeda com atualização rara.
- Os registros descartados não são apagados da bronze. Continuam lá, com o JSON cru, e podem ser reprocessados se a regra mudar.
- A gold e o dashboard passam a mostrar só dados recentes.