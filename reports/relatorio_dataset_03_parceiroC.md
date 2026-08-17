# Relatório de Teste A/B — Cashback Parceiro C

**Período analisado:** 2011-07-01 a 2011-08-14  
**Variantes testadas:** Grupo 1, Grupo 2  
**Baseline (controle):** Grupo 1  
**Gerado em:** 17/08/2026 18:38

## 🎯 Recomendação

> **Escalar `Grupo 1` para 100% do tráfego.** (confiança: **alta**)

- 'Grupo 1' tem a maior margem líquida total (R$ 34.769,00) e a diferença é estatisticamente significativa (p < 0.05, ajustado por Bonferroni) contra todas as outras variantes.

### ⚠️ Pontos de atenção

- 'Grupo 2' tem cashback (R$ 117.967,00) igual ou maior que a comissão (R$ 117.967,00) — margem líquida nula ou negativa nesse grupo, mesmo com vendas positivas.

## Resumo por variante

| Grupo | Dias | Compradores | Vendas (GMV) | Comissão | Cashback | Margem líquida | Ticket médio | Take rate | Cashback rate | Eficiência cashback |
|---|---|---|---|---|---|---|---|---|---|---|
| Grupo 1 🏆 | 45 | 4,549 | R$ 1.738.460,00 | R$ 121.693,00 | R$ 86.924,00 | R$ 34.769,00 | R$ 382,16 | 7.0% | 5.0% | 20.00x |
| Grupo 2 | 45 | 4,522 | R$ 1.685.235,00 | R$ 117.967,00 | R$ 117.967,00 | R$ 0,00 | R$ 372,67 | 7.0% | 7.0% | 14.29x |

*Margem líquida = comissão recebida do parceiro − cashback pago ao usuário. Eficiência do cashback = quantos reais de venda cada real de cashback gerou.*

## Testes de significância estatística

Comparações pareadas por data (mesmo dia, grupos diferentes), usando teste de Wilcoxon (ou Mann-Whitney quando não há pareamento completo), com correção de Bonferroni para múltiplas comparações. α = 0.05.

| Métrica | Comparação | Média A | Média B | Δ% | p-valor (ajustado) | Significativo? |
|---|---|---|---|---|---|---|
| Margem líquida diária (comissão - cashback) | Grupo 1 vs Grupo 2 | 772.6 | 0.0 | N/A (base zero) | 0.0000 | ✅ Sim |
| Vendas totais (GMV) diárias | Grupo 1 vs Grupo 2 | 38,632.4 | 37,449.7 | +3.2% | 1.0000 | ❌ Não |
| Compradores diários | Grupo 1 vs Grupo 2 | 101.1 | 100.5 | +0.6% | 1.0000 | ❌ Não |

---
*Relatório gerado automaticamente pela solução de análise de testes A/B de Operações Integradas.*