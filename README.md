# Growth A/B Analyzer

Ferramenta de análise automatizada de testes A/B para programas de cashback. Processa datasets de variantes de teste, calcula métricas de negócio, decide qual grupo escalar para 100% do tráfego e registra os resultados no Google Sheets — tudo com um único comando.

---

## Sumário

- [Visão geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Pré-requisitos](#pré-requisitos)
- [Instalação](#instalação)
- [Configuração do Google Sheets](#configuração-do-google-sheets)
- [Como usar](#como-usar)
- [Schema dos datasets](#schema-dos-datasets)
- [Critérios de decisão](#critérios-de-decisão)
- [Sistema de alertas](#sistema-de-alertas)
- [Saídas geradas](#saídas-geradas)
- [Planilha de acompanhamento](#planilha-de-acompanhamento)
- [Arquitetura](#arquitetura)

---

## Visão geral

O objetivo é eliminar o trabalho manual de análise de testes A/B de cashback. A ferramenta recebe qualquer dataset no formato esperado, aplica uma lógica de decisão baseada em regras de negócio e entrega duas saídas: um relatório HTML visual (pronto para apresentar) e uma linha registrada automaticamente em uma planilha compartilhada do Google Sheets.

A mesma solução processa múltiplos datasets sem nenhuma alteração de código — basta indicar o arquivo.

---

## Funcionalidades

- **Limpeza automática de dados** — converte valores monetários no formato `R$ 10.273` para float, trata campos nulos e vazios
- **Cálculo de métricas** — lucro líquido, ROI de cashback e margem sobre comissão por grupo
- **Decisão acionável** — seleciona o vencedor com base em critérios priorizados de negócio
- **Sistema de alertas** — detecta e sinaliza grupos com prejuízo, lucro zero ou cenários críticos
- **Relatório HTML** — página visual autocontida, sem dependências externas, pronta para abrir no navegador
- **Log no Google Sheets** — grava uma linha por teste com formatação rica (cores, bordas, fonte monoespaçada nas métricas, fundo condicional na decisão e alertas)
- **Cabeçalho idempotente** — o cabeçalho do Sheets é criado na primeira execução e atualizado se estiver desatualizado, sem duplicar linhas

---

## Estrutura do projeto

```
growth_case/
├── main.py                  # Ponto de entrada — orquestra o pipeline
├── requirements.txt
├── credentials.json         # Service account Google (não versionar)
│
├── src/
│   ├── processor.py         # Leitura, limpeza e agregação do CSV
│   ├── analyzer.py          # Lógica de decisão e geração de alertas
│   ├── report_generator.py  # Geração do relatório HTML
│   └── sheet_logger.py      # Escrita e formatação no Google Sheets
│
├── data/
│   ├── dataset_01_parceiroA.csv
│   ├── dataset_02_parceiroB.csv
│   └── dataset_03_parceiroC.csv
│
└── outputs/                 # Relatórios HTML gerados (criado automaticamente)
    ├── relatorio_dataset_01_parceiroA.html
    ├── relatorio_dataset_02_parceiroB.html
    └── relatorio_dataset_03_parceiroC.html
```

---

## Pré-requisitos

- Python 3.8 ou superior
- Conta Google com acesso ao Google Sheets e Google Drive APIs
- Uma Service Account com o arquivo `credentials.json`

---

## Instalação

**1. Clone o repositório**

```bash
git clone https://github.com/seu-usuario/growth-ab-analyzer.git
cd growth-ab-analyzer
```

**2. Crie e ative um ambiente virtual (recomendado)**

```bash
python3 -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

**3. Instale as dependências**

```bash
pip install -r requirements.txt
```

---

## Configuração do Google Sheets

### 1. Criar uma Service Account

1. Acesse o [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um projeto (ou use um existente)
3. Vá em **APIs e Serviços → Biblioteca** e ative:
   - Google Sheets API
   - Google Drive API
4. Vá em **APIs e Serviços → Credenciais → Criar credenciais → Conta de serviço**
5. Após criar, entre na conta de serviço, vá em **Chaves → Adicionar chave → JSON**
6. Salve o arquivo baixado como `credentials.json` na raiz do projeto

### 2. Compartilhar a planilha com a Service Account

1. Abra (ou crie) a planilha do Google Sheets que vai receber os logs
2. Clique em **Compartilhar**
3. Adicione o e-mail da service account (campo `client_email` dentro do `credentials.json`) com permissão de **Editor**

### 3. Configurar as variáveis de ambiente (opcional)

Por padrão, o código já aponta para a planilha pública de acompanhamento — nenhuma configuração é necessária para rodar.

Se quiser usar sua própria planilha, crie um `.env` na raiz:

```env
SPREADSHEET_URL=https://docs.google.com/spreadsheets/d/SEU_ID_AQUI/edit
CREDENTIALS_JSON=credentials.json
```

Sem `.env`, a `SPREADSHEET_URL` padrão é usada automaticamente.

---

## Como usar

Execute `main.py` passando o caminho do dataset como argumento:

```bash
python3 main.py data/dataset_01_parceiroA.csv
python3 main.py data/dataset_02_parceiroB.csv
python3 main.py data/dataset_03_parceiroC.csv
```

**Saída esperada no terminal:**

```
✓ dataset_01_parceiroA.csv processado.
  Relatório : outputs/relatorio_dataset_01_parceiroA.html
  Decisão   : Escalar Grupo 1. Maior lucro líquido (R$ 404,711), ROI cashback 24.0x e margem 63.4%.
```

Para ver o relatório HTML, abra o arquivo gerado em `outputs/` diretamente no navegador (duplo clique ou arraste para a janela do browser).

---

## Schema dos datasets

Todos os datasets devem seguir o mesmo schema:

| Coluna | Tipo | Exemplo | Descrição |
|---|---|---|---|
| `Data` | `YYYY-MM-DD` | `2011-01-01` | Data da observação |
| `Grupos de usuários` | string | `Grupo 1` | Variante do teste A/B |
| `Parceiro` | string | `Parceiro A` | Parceiro do teste |
| `compradores` | int | `196` | Usuários únicos que compraram no dia |
| `comissão` | string (R$) | `R$ 10.273` | Comissão paga pelo parceiro no dia |
| `cashback` | string (R$) | `R$ 3.267` | Cashback distribuído aos usuários no dia |
| `vendas totais` | string (R$) | `R$ 93.390` | GMV — valor total das vendas no dia |

Os valores monetários são automaticamente convertidos de `R$ 10.273` para `10273.0` antes do processamento.

---

## Critérios de decisão

A decisão de qual variante escalar segue uma hierarquia fixa de critérios de negócio:

| Prioridade | Métrica | Fórmula | Justificativa |
|---|---|---|---|
| 1 | **Lucro líquido** | `comissão − cashback` | Retorno real ao negócio após o custo do cashback |
| 2 | **ROI de cashback** | `vendas totais / cashback` | Eficiência de cada real investido em cashback |
| 3 | **Margem sobre comissão** | `lucro líquido / comissão × 100` | Percentual de retenção da receita bruta |

Somente grupos com **lucro líquido positivo** são elegíveis para escalar. Se nenhum grupo for lucrativo, o sistema seleciona o de menor prejuízo e emite alerta crítico.

---

## Sistema de alertas

A ferramenta detecta automaticamente três situações de risco e as sinaliza no relatório HTML, no terminal e na coluna "Alertas" do Sheets:

| Situação | Condição | Nível |
|---|---|---|
| `[SEM RETORNO]` | `lucro_liquido == 0` (cashback = comissão) | ⚠ Atenção |
| `[PREJUIZO]` | `lucro_liquido < 0` (cashback > comissão) | ⚠ Prejuízo |
| `CRITICO` | Nenhum grupo tem lucro positivo | 🔴 Crítico |

No Sheets, a célula de **Decisão** fica com fundo **vermelho** e a célula de **Alertas** fica com fundo **amarelo** (aviso) ou **vermelho** (crítico) quando há algo a reportar.

---

## Saídas geradas

### Relatório HTML (`outputs/`)

Um arquivo `.html` autocontido por dataset, com:

- **Caixa de decisão** no topo — verde em cenário saudável, vermelha em cenário crítico
- **Bloco de alertas** — aparece apenas quando há algo a reportar
- **Cards por grupo** — com borda colorida (verde = vencedor, vermelho = prejuízo, amarelo = sem retorno, cinza = demais) e todas as métricas calculadas

### Google Sheets

Uma linha por execução com cinco colunas:

| Coluna | Conteúdo |
|---|---|
| Nome do Teste | Nome do arquivo CSV processado |
| Descrição | Descrição da análise |
| Métricas por Grupo | Lucro líquido, ROI, margem, compradores e GMV de cada grupo (Courier New) |
| Decisão | Grupo vencedor e justificativa (fundo verde ou vermelho) |
| Alertas | Avisos de prejuízo, lucro zero ou situação crítica (fundo amarelo ou vermelho) |

---

## Planilha de acompanhamento

Os resultados dos 3 testes analisados estão registrados na planilha abaixo, com acesso público de leitura:

🔗 [Abrir planilha no Google Sheets](https://docs.google.com/spreadsheets/d/1izgAARm5lHWffa91tlJccQGWy872_a05CUpmtAlMz-w/edit?usp=sharing)

Cada linha corresponde a um teste, contendo: nome do arquivo, descrição, métricas por grupo, decisão e alertas.

---

## Arquitetura

O pipeline segue um fluxo linear de quatro etapas:

```
CSV
 │
 ▼
processor.py      — lê, limpa e agrega os dados por grupo
 │
 ▼
analyzer.py       — calcula métricas, detecta alertas, decide o vencedor
 │
 ├──▶ report_generator.py  — gera o HTML e salva em outputs/
 │
 └──▶ sheet_logger.py      — grava e formata a linha no Google Sheets
```

Cada módulo tem responsabilidade única e pode ser substituído ou testado de forma independente. Adicionar um novo dataset não requer nenhuma alteração de código — apenas `python3 main.py data/novo_arquivo.csv`.


---

## Interpretação dos resultados

Os três testes apontam para a mesma conclusão: **cashback menor gera mais lucro**, não menos negócio.

**Parceiro A** — o Grupo 1 (menor cashback) gerou R$ 404 mil de lucro líquido com ROI de 24x, retendo 63% da comissão. O Grupo 3, com cashback mais generoso, atraiu mais compradores (11.410 vs 9.633), mas só reteve 34% da comissão — prova de que o volume adicional não compensou o custo do cashback extra.

**Parceiro B** — padrão idêntico. Grupo 1 com ROI de 25x e margem de 63%, enquanto o Grupo 3 mal reteve 18% da comissão recebida. Escalar o Grupo 3 significaria transferir a maior parte da comissão para o usuário sem retorno proporcional de volume.

**Parceiro C** — caso mais crítico: o Grupo 2 operou com lucro zero (cashback = comissão), ou seja, todo o repasse do parceiro foi repassado ao usuário sem nenhuma retenção. O Grupo 1, mesmo com margem mais apertada (28,6%), é o único financeiramente viável.

**Decisão unânime: escalar Grupo 1 nos três parceiros.** O padrão consistente entre testes diferentes sugere que o nível de cashback do Grupo 1 é o ponto de equilíbrio entre atratividade para o usuário e sustentabilidade para o negócio.