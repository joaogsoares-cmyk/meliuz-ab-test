# Instruções para agentes (Claude Code, Cursor, etc.)

Este repositório contém uma solução para analisar testes A/B de cashback do
Méliuz. Ele foi desenhado para ser operado por linguagem natural: a pessoa
te dá um CSV novo e pede pra você analisar.

## Quando a pessoa pedir "analisa esse teste A/B" / "roda esse dataset novo"

1. Confirme o caminho do CSV recebido e valide rapidamente que ele segue o
   schema esperado (colunas: `Data`, `Grupos de usuários`, `Parceiro`,
   `compradores`, `comissão`, `cashback`, `vendas totais`). Se o schema não
   bater, avise a pessoa em vez de tentar adivinhar.
2. Rode:
   ```bash
   cd src
   python3 run_analysis.py --file <caminho_do_csv>
   ```
   Não escreva nenhum código novo pra isso — o script já é genérico e
   funciona para qualquer parceiro/período/número de variantes sem alteração.
3. Leia o relatório gerado em `reports/relatorio_<nome_do_arquivo>.md` e
   devolva para a pessoa:
   - a recomendação (qual variante escalar, e com que confiança)
   - os principais números da tabela resumo
   - qualquer alerta que o script tenha levantado (ex: trade-off entre
     margem e GMV, dados insuficientes, cashback consumindo a comissão)
4. Confirme onde o resultado foi registrado (Google Sheets ou CSV local —
   a mensagem de saída do script já informa isso).

## Se a pessoa pedir para configurar o Google Sheets

Ver `README.md`, seção "Configurando o Google Sheets". Resumidamente: criar
uma service account no Google Cloud, baixar o `credentials.json`, colocar
na raiz do repo (nunca commitar), compartilhar a planilha com o e-mail da
service account, e passar `--sheet-id` (ou exportar `MELIUZ_SHEET_ID`).

## Coisas que este agente NUNCA deve fazer

- Não hardcode nome de parceiro, nomes de grupos, datas ou número de
  variantes em nenhum lugar do código — a solução tem que continuar
  funcionando com qualquer CSV novo no mesmo schema, sem alteração.
- Não decida o vencedor só pela métrica de GMV/vendas — sempre cruzar com
  margem líquida (comissão − cashback), que é o critério de decisão
  principal implementado em `src/ab_test_analyzer.py::_decide`.
- Não escreva credenciais, tokens ou IDs de planilha direto no código —
  sempre via `--sheet-id`/`--credentials` ou variáveis de ambiente.

## Estrutura do código

- `src/ab_test_analyzer.py` — parsing, limpeza, métricas, testes estatísticos
  e lógica de decisão. É a única parte que "entende" o negócio.
- `src/report_generator.py` — monta o relatório em Markdown a partir do
  resultado da análise.
- `src/sheets_writer.py` — registra o resultado no Google Sheets (ou CSV
  como fallback).
- `src/run_analysis.py` — CLI que orquestra os três módulos acima.
