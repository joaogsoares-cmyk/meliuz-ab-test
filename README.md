# Análise de Testes A/B de Cashback — Méliuz

Solução reutilizável para responder, a partir de qualquer dataset de teste
A/B de cashback no schema do Méliuz: **qual variante devemos escalar para
100% do tráfego?**

Testada nos 3 datasets fornecidos (Parceiro A, B e C) sem nenhuma alteração
de código entre eles — só troca o `--file`.

## Como rodar

```bash
python3 -m venv .venv && source .venv/bin/activate   # opcional, mas recomendado
pip install -r requirements.txt

cd src
python3 run_analysis.py --file ../data/dataset_01_parceiroA.csv
python3 run_analysis.py --file ../data/dataset_02_parceiroB.csv
python3 run_analysis.py --file ../data/dataset_03_parceiroC.csv
```

Cada execução gera:
- `reports/relatorio_<nome_do_dataset>.md` — o relatório completo, pronto
  para um gestor ler.
- Uma linha nova na planilha de acompanhamento (Google Sheets, se
  configurado — ver abaixo — ou `reports/planilha_acompanhamento.csv` como
  fallback automático).

### Via linguagem natural (Claude Code, Cursor, etc.)

O repositório inclui um `CLAUDE.md` com instruções para que qualquer pessoa
do time abra uma ferramenta de IA, aponte pro CSV novo, e peça "analisa
esse teste A/B" — o agente roda o `run_analysis.py` e devolve o resumo.
Nenhum script novo precisa ser escrito para um teste novo.

## Configurando o Google Sheets (diferencial)

1. No [Google Cloud Console](https://console.cloud.google.com/), crie um
   projeto (ou use um existente), ative as APIs **Google Sheets** e
   **Google Drive**, e crie uma **Service Account**.
2. Gere uma chave JSON para a service account e salve como
   `credentials.json` na raiz do repo (o `.gitignore` já garante que ela
   nunca é commitada).
3. Crie uma planilha no Google Sheets e compartilhe com o e-mail da service
   account (algo como `nome@projeto.iam.gserviceaccount.com`), com
   permissão de **Editor**.
4. Copie o ID da planilha (a parte da URL entre `/d/` e `/edit`) e rode:

   ```bash
   python3 run_analysis.py --file ../data/dataset_01_parceiroA.csv \
     --sheet-id SEU_SHEET_ID_AQUI \
     --credentials ../credentials.json
   ```

   Ou exporte como variáveis de ambiente (`MELIUZ_SHEET_ID`,
   `MELIUZ_GOOGLE_CREDENTIALS`) para não precisar passar em toda chamada.

Sem essa configuração, a solução **não quebra**: ela detecta a ausência de
credenciais/sheet-id e registra automaticamente em
`reports/planilha_acompanhamento.csv`, no mesmo formato de colunas.

> **Planilha de acompanhamento preenchida:** [cole aqui o link da sua planilha
> pública, ou aponte para `reports/planilha_acompanhamento.csv` se for
> entregar o modo CSV] — *(link a ser preenchido antes do envio)*

## Metodologia

### Métricas calculadas por variante
Vendas totais (GMV), comissão, cashback, **margem líquida** (comissão −
cashback), ticket médio, take rate, cashback rate e eficiência do cashback
(quantos reais de venda cada real de cashback gerou).

### Critério de decisão
O negócio do Méliuz ganha dinheiro pela comissão que os parceiros pagam, e
gasta em cashback repassado ao usuário. Por isso a variante recomendada
para escalar é a que maximiza a **margem líquida diária (comissão −
cashback)** — não a que tem mais vendas ou mais compradores. Isso importa
porque, nos 3 datasets, o grupo com mais cashback quase sempre gera mais
GMV e mais compradores, mas entrega **menos** margem líquida — o cashback
extra come a comissão adicional que ele gera. O relatório sempre expõe esse
trade-off explicitamente quando ele existe (seção "Pontos de atenção").

### Significância estatística
Como os grupos rodam no mesmo dia (mesma data aparece nos três grupos), o
teste é **pareado por data** — isso remove a variância comum entre grupos
causada por sazonalidade (dia de semana, feriado, etc.) e aumenta o poder
estatístico da comparação. Usamos o teste de **Wilcoxon pareado**
(não-paramétrico, mais robusto a outliers e distribuições não-normais que
um t-test) e caímos para **Mann-Whitney U** nos casos raros em que o
pareamento por data não é completo. Com mais de 2 variantes, aplicamos
**correção de Bonferroni** para múltiplas comparações, evitando falsos
positivos.

A variante só é recomendada com confiança **alta** quando lidera em margem
líquida **e** essa liderança é estatisticamente significativa (p < 0,05
ajustado) contra **todas** as outras variantes. Se for significativa contra
só algumas, a confiança cai para **moderada**. Se nenhuma diferença for
significativa, a recomendação é **não escalar ainda** — estender o teste —
em vez de forçar uma decisão sem evidência suficiente.

### Robustez a dados ruins
`src/ab_test_analyzer.py::load_and_clean` lida com: valores de moeda em
formato BR (`R$ 10.273`) ou já numéricos, linhas com datas ou números
inválidos/ausentes (removidas, com contagem reportada), duplicatas
(mesma data + grupo, removidas), datasets com número diferente de
variantes, e nomes de grupo/parceiro que não seguem o padrão "Grupo N".
Nada no schema (nomes de parceiro, grupos, datas) está hardcoded em
nenhum lugar do código.

## Estrutura do repositório

```
├── CLAUDE.md                  # instruções para agentes de IA operarem a solução
├── README.md
├── requirements.txt
├── data/                      # os 3 CSVs fornecidos
├── reports/                   # relatórios .md gerados + CSV da planilha (fallback)
└── src/
    ├── ab_test_analyzer.py    # parsing, métricas, testes estatísticos, decisão
    ├── report_generator.py    # gera o relatório em Markdown
    ├── sheets_writer.py       # integração com Google Sheets (+ fallback CSV)
    ├── formatting.py          # helpers de formatação BR (R$, %)
    └── run_analysis.py        # CLI que orquestra tudo
```

## Resultado dos 3 testes fornecidos

| Dataset | Parceiro | Vencedor recomendado | Confiança |
|---|---|---|---|
| dataset_01_parceiroA.csv | A | Grupo 1 | Alta |
| dataset_02_parceiroB.csv | B | Grupo 1 | Alta |
| dataset_03_parceiroC.csv | C | Grupo 1 | Alta |

Detalhes completos em `reports/relatorio_*.md`.
