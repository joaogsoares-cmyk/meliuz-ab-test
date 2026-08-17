# Relatório de Teste A/B — Cashback Parceiro B

**Período analisado:** 2011-05-01 a 2011-06-30  
**Variantes testadas:** Grupo 1, Grupo 2, Grupo 3  
**Baseline (controle):** Grupo 1  
**Gerado em:** 17/08/2026 18:38

## 🎯 Recomendação

> **Escalar `Grupo 1` para 100% do tráfego.** (confiança: **alta**)

- 'Grupo 1' tem a maior margem líquida total (R$ 286.570,00) e a diferença é estatisticamente significativa (p < 0.05, ajustado por Bonferroni) contra todas as outras variantes.

## Resumo por variante

| Grupo | Dias | Compradores | Vendas (GMV) | Comissão | Cashback | Margem líquida | Ticket médio | Take rate | Cashback rate | Eficiência cashback |
|---|---|---|---|---|---|---|---|---|---|---|
| Grupo 1 🏆 | 61 | 7,990 | R$ 4.093.818,00 | R$ 450.321,00 | R$ 163.751,00 | R$ 286.570,00 | R$ 512,37 | 11.0% | 4.0% | 25.00x |
| Grupo 2 | 61 | 5,452 | R$ 2.863.019,00 | R$ 314.935,00 | R$ 171.778,00 | R$ 143.157,00 | R$ 525,13 | 11.0% | 6.0% | 16.67x |
| Grupo 3 | 61 | 5,029 | R$ 2.629.963,00 | R$ 289.290,00 | R$ 236.697,00 | R$ 52.593,00 | R$ 522,96 | 11.0% | 9.0% | 11.11x |

*Margem líquida = comissão recebida do parceiro − cashback pago ao usuário. Eficiência do cashback = quantos reais de venda cada real de cashback gerou.*

## Testes de significância estatística

Comparações pareadas por data (mesmo dia, grupos diferentes), usando teste de Wilcoxon (ou Mann-Whitney quando não há pareamento completo), com correção de Bonferroni para múltiplas comparações. α = 0.05.

| Métrica | Comparação | Média A | Média B | Δ% | p-valor (ajustado) | Significativo? |
|---|---|---|---|---|---|---|
| Margem líquida diária (comissão - cashback) | Grupo 1 vs Grupo 2 | 4,697.9 | 2,346.8 | +100.2% | 0.0000 | ✅ Sim |
| Margem líquida diária (comissão - cashback) | Grupo 1 vs Grupo 3 | 4,697.9 | 862.2 | +444.9% | 0.0000 | ✅ Sim |
| Margem líquida diária (comissão - cashback) | Grupo 2 vs Grupo 3 | 2,346.8 | 862.2 | +172.2% | 0.0000 | ✅ Sim |
| Vendas totais (GMV) diárias | Grupo 1 vs Grupo 2 | 67,111.8 | 46,934.7 | +43.0% | 0.0000 | ✅ Sim |
| Vendas totais (GMV) diárias | Grupo 1 vs Grupo 3 | 67,111.8 | 43,114.1 | +55.7% | 0.0000 | ✅ Sim |
| Vendas totais (GMV) diárias | Grupo 2 vs Grupo 3 | 46,934.7 | 43,114.1 | +8.9% | 0.0980 | ❌ Não |
| Compradores diários | Grupo 1 vs Grupo 2 | 131.0 | 89.4 | +46.6% | 0.0000 | ✅ Sim |
| Compradores diários | Grupo 1 vs Grupo 3 | 131.0 | 82.4 | +58.9% | 0.0000 | ✅ Sim |
| Compradores diários | Grupo 2 vs Grupo 3 | 89.4 | 82.4 | +8.4% | 0.1341 | ❌ Não |

---
*Relatório gerado automaticamente pela solução de análise de testes A/B de Operações Integradas.*