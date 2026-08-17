# Relatório de Teste A/B — Cashback Parceiro A

**Período analisado:** 2011-01-01 a 2011-04-02  
**Variantes testadas:** Grupo 1, Grupo 2, Grupo 3  
**Baseline (controle):** Grupo 1  
**Gerado em:** 17/08/2026 18:38

## 🎯 Recomendação

> **Escalar `Grupo 1` para 100% do tráfego.** (confiança: **alta**)

- 'Grupo 1' tem a maior margem líquida total (R$ 404.711,00) e a diferença é estatisticamente significativa (p < 0.05, ajustado por Bonferroni) contra todas as outras variantes.

### ⚠️ Pontos de atenção

- 'Grupo 3' gera 21.1% mais GMV que 'Grupo 1', mas 'Grupo 1' entrega 53.1% mais margem líquida — o cashback extra de 'Grupo 3' está consumindo a comissão adicional.

## Resumo por variante

| Grupo | Dias | Compradores | Vendas (GMV) | Comissão | Cashback | Margem líquida | Ticket médio | Take rate | Cashback rate | Eficiência cashback |
|---|---|---|---|---|---|---|---|---|---|---|
| Grupo 1 🏆 | 92 | 9,633 | R$ 5.605.173,00 | R$ 638.135,00 | R$ 233.424,00 | R$ 404.711,00 | R$ 581,87 | 11.4% | 4.2% | 24.01x |
| Grupo 2 | 92 | 10,814 | R$ 6.423.096,00 | R$ 728.178,00 | R$ 370.659,00 | R$ 357.519,00 | R$ 593,96 | 11.3% | 5.8% | 17.33x |
| Grupo 3 | 92 | 11,410 | R$ 6.785.856,00 | R$ 767.887,00 | R$ 503.600,00 | R$ 264.287,00 | R$ 594,73 | 11.3% | 7.4% | 13.47x |

*Margem líquida = comissão recebida do parceiro − cashback pago ao usuário. Eficiência do cashback = quantos reais de venda cada real de cashback gerou.*

## Testes de significância estatística

Comparações pareadas por data (mesmo dia, grupos diferentes), usando teste de Wilcoxon (ou Mann-Whitney quando não há pareamento completo), com correção de Bonferroni para múltiplas comparações. α = 0.05.

| Métrica | Comparação | Média A | Média B | Δ% | p-valor (ajustado) | Significativo? |
|---|---|---|---|---|---|---|
| Margem líquida diária (comissão - cashback) | Grupo 1 vs Grupo 2 | 4,399.0 | 3,886.1 | +13.2% | 0.0004 | ✅ Sim |
| Margem líquida diária (comissão - cashback) | Grupo 1 vs Grupo 3 | 4,399.0 | 2,872.7 | +53.1% | 0.0000 | ✅ Sim |
| Margem líquida diária (comissão - cashback) | Grupo 2 vs Grupo 3 | 3,886.1 | 2,872.7 | +35.3% | 0.0000 | ✅ Sim |
| Vendas totais (GMV) diárias | Grupo 1 vs Grupo 2 | 60,925.8 | 69,816.3 | -12.7% | 0.0001 | ✅ Sim |
| Vendas totais (GMV) diárias | Grupo 1 vs Grupo 3 | 60,925.8 | 73,759.3 | -17.4% | 0.0000 | ✅ Sim |
| Vendas totais (GMV) diárias | Grupo 2 vs Grupo 3 | 69,816.3 | 73,759.3 | -5.3% | 0.6938 | ❌ Não |
| Compradores diários | Grupo 1 vs Grupo 2 | 104.7 | 117.5 | -10.9% | 0.0000 | ✅ Sim |
| Compradores diários | Grupo 1 vs Grupo 3 | 104.7 | 124.0 | -15.6% | 0.0000 | ✅ Sim |
| Compradores diários | Grupo 2 vs Grupo 3 | 117.5 | 124.0 | -5.2% | 0.0256 | ✅ Sim |

---
*Relatório gerado automaticamente pela solução de análise de testes A/B de Operações Integradas.*