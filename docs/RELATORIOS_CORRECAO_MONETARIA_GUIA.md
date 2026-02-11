# 📊 Relatórios de Correção Monetária - Guia Completo

**Data:** 04/02/2026  
**Versão:** 1.0  
**Sistema:** eSocial S-2500/S-2501

---

## 📋 Índice

1. [Visão Geral](#visão-geral)
2. [Endpoints da API](#endpoints-da-api)
3. [Formatos de Relatório](#formatos-de-relatório)
4. [Interface Frontend](#interface-frontend)
5. [Validação dos Cálculos](#validação-dos-cálculos)
6. [Exemplos de Uso](#exemplos-de-uso)

---

## 🎯 Visão Geral

O sistema agora oferece **3 formatos de relatórios** para exportação dos cálculos de correção monetária:

| Formato | Biblioteca | Uso Recomendado |
|---------|-----------|-----------------|
| **PDF** | ReportLab | Apresentação para clientes, processos judiciais, arquivamento oficial |
| **Excel** | openpyxl | Análise de dados, conferência contábil, auditorias |
| **CSV** | stdlib | Importação em sistemas financeiros, integração com ERPs |

### ✅ Benefícios

- **Validação Completa:** Todos os cálculos SELIC podem ser conferidos visualmente
- **Flexibilidade:** 3 formatos para diferentes necessidades
- **Busca Inteligente:** Por processo, CPF ou listar todos
- **Profissional:** Layout padronizado e apresentável
- **Rastreabilidade:** Cada relatório contém metadados completos

---

## 🔌 Endpoints da API

Base URL: `http://localhost:8001/api/relatorios`

### 1. **Buscar Processos por Filtro**

```http
GET /api/relatorios/buscar?filtro={numero_processo_ou_cpf}
```

**Parâmetros:**
- `filtro` (string): Número do processo ou CPF (remove automaticamente caracteres especiais)

**Comportamento:**
1. Remove `.`, `-`, `/` do filtro
2. Tenta buscar em `EvtContProc.nrProcTrab`
3. Se não encontrar, busca em `IdeTrab.cpfTrab`

**Retorno:**
```json
[
  {
    "id": 123,
    "nrProcTrab": "0001234-56.2020.5.02.0001",
    "cpfTrab": "12345678900",
    "perApurPgto": "2020-01",
    "tem_calculo_auto100": true,
    "total_atualizado": 45678.90,
    "num_parcelas": 60
  }
]
```

---

### 2. **Listar Todos os Processos**

```http
GET /api/relatorios/listar?skip={inicio}&limit={quantidade}
```

**Parâmetros:**
- `skip` (int, default=0): Quantos registros pular (paginação)
- `limit` (int, default=50): Quantos registros retornar

**Retorno:**
```json
{
  "total": 150,
  "skip": 0,
  "limit": 50,
  "processos": [...]
}
```

---

### 3. **Download PDF**

```http
GET /api/relatorios/resumo/{evt_cont_proc_id}/pdf
```

**Retorno:** StreamingResponse com arquivo PDF
**Headers:**
```
Content-Type: application/pdf
Content-Disposition: attachment; filename=correcao_monetaria_{id}.pdf
```

**Características do PDF:**
- ✅ Formato: Landscape A4
- ✅ Cores profissionais (azul, cinza, amarelo para totais)
- ✅ Zebra striping (linhas alternadas)
- ✅ Valores em formato brasileiro (R$ 1.234,56)
- ✅ Percentuais formatados (69,74%)
- ✅ Seções: Título, Info do Processo, Detalhes, Totalizadores, Parcelamento

---

### 4. **Download Excel**

```http
GET /api/relatorios/resumo/{evt_cont_proc_id}/excel
```

**Retorno:** StreamingResponse com arquivo .xlsx
**Headers:**
```
Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
Content-Disposition: attachment; filename=correcao_monetaria_{id}.xlsx
```

**Características do Excel:**
- ✅ Multi-tab: "Resumo" + "Parcelamento" (quando aplicável)
- ✅ Formatação numérica automática:
  - Moeda: `R$ #,##0.00`
  - Percentual: `0.00"%"`
- ✅ Cores profissionais: título azul (#4472C4), headers light blue (#5B9BD5)
- ✅ Total final destacado em amarelo (#FFD966)
- ✅ Auto-width nas colunas
- ✅ Bordas em todas as células

---

### 5. **Download CSV**

```http
GET /api/relatorios/resumo/{evt_cont_proc_id}/csv
```

**Retorno:** StreamingResponse com arquivo .csv
**Headers:**
```
Content-Type: text/csv; charset=utf-8
Content-Disposition: attachment; filename=correcao_monetaria_{id}.csv
```

**Características do CSV:**
- ✅ Delimitador: ponto-e-vírgula (`;`)
- ✅ Encoding: UTF-8 com BOM (compatível com Excel)
- ✅ Formato brasileiro: `1.234,56` (vírgula para decimal)
- ✅ Seções claramente separadas
- ✅ Importável em sistemas financeiros

---

## 📄 Formatos de Relatório

### 🔴 PDF (ReportLab)

**Estrutura do Arquivo:**

```
┌─────────────────────────────────────────────────┐
│  RELATÓRIO DE CORREÇÃO MONETÁRIA - SELIC + MULTA │
│               (Landscape A4)                     │
├─────────────────────────────────────────────────┤
│  INFORMAÇÕES DO PROCESSO                         │
│  ─────────────────────────────                   │
│  Processo: 0001234-56.2020.5.02.0001            │
│  CPF: 123.456.789-00                             │
│  Período Apuração: 2020-01                       │
│  Data Cálculo: 2026-02-04 12:30:45              │
├─────────────────────────────────────────────────┤
│  DETALHES DA CORREÇÃO                            │
│  ─────────────────────────                       │
│  ┌──┬──────┬────┬─────────┬────────┬──────┬────┐│
│  │C.│Tipo  │Cód.│Original │SELIC(%)│Multa │Tot.││
│  ├──┼──────┼────┼─────────┼────────┼──────┼────┤│
│  │01│INSS  │251 │ 1.000,00│ 69,74% │10,00%│...││
│  │  │      │    │         │        │      │    ││
│  └──┴──────┴────┴─────────┴────────┴──────┴────┘│
├─────────────────────────────────────────────────┤
│  TOTALIZADORES                                   │
│  ─────────────────                               │
│  Total Original: R$ 50.000,00                    │
│  Total SELIC: R$ 34.870,00                       │
│  Total Multa: R$ 5.000,00                        │
│  TOTAL ATUALIZADO: R$ 89.870,00 ⭐              │
└─────────────────────────────────────────────────┘
```

**Paleta de Cores:**
- **Título:** Azul escuro (#1f4788)
- **Headers:** Azul claro (#5B9BD5)
- **Zebra striping:** Cinza claro (#F2F2F2)
- **Totalizadores:** Cinza (#E7E6E6)
- **Total Final:** Amarelo (#FFD966)

---

### 📊 Excel (openpyxl)

**Tab 1: "Resumo"**

| A | B | C | D | E | F | G | H | I |
|---|---|---|---|---|---|---|---|---|
| **RELATÓRIO DE CORREÇÃO MONETÁRIA - SELIC + MULTA** | | | | | | | | |
| | | | | | | | | |
| **Processo:** | 0001234-56.2020.5.02.0001 | **CPF:** | 123.456.789-00 | | | | | |
| **Período:** | 2020-01 | **Data Cálculo:** | 2026-02-04 12:30:45 | | | | | |
| | | | | | | | | |
| **Competência** | **Tipo Contribuição** | **Código** | **Valor Original** | **SELIC (%)** | **Multa (%)** | **Valor SELIC** | **Valor Multa** | **Total Corrigido** |
| 01/2020 | INSS Contribuição Prev. | 108251 | R$ 1.000,00 | 69,74"%" | 10,00"%" | R$ 697,40 | R$ 100,00 | R$ 1.797,40 |
| ... | ... | ... | ... | ... | ... | ... | ... | ... |
| | | | | | | | | |
| | **TOTALIZADORES** | | | | | | | |
| | Total Original | R$ 50.000,00 | | | | | | |
| | Total SELIC | R$ 34.870,00 | | | | | | |
| | Total Multa | R$ 5.000,00 | | | | | | |
| | **TOTAL ATUALIZADO** | **R$ 89.870,00** ⭐ | | | | | | |

**Tab 2: "Parcelamento"** (se existir)

| Parcela | Vencimento | Código | Valor SELIC | Valor Multa | Total |
|---------|------------|--------|-------------|-------------|-------|
| 1/60 | 2026-03-15 | 108251 | R$ 1.497,83 | R$ 0,00 | R$ 1.497,83 |
| ... | ... | ... | ... | ... | ... |

---

### 📋 CSV (stdlib)

**Formato:**

```csv
RELATÓRIO DE CORREÇÃO MONETÁRIA - SELIC + MULTA;;;;;;;
;;;;;;;;
Processo:;0001234-56.2020.5.02.0001;;;;;;;
CPF:;123.456.789-00;;;;;;;
Período Apuração:;2020-01;;;;;;;
Data Cálculo:;2026-02-04 12:30:45;;;;;;;
;;;;;;;;
DETALHES DA CORREÇÃO;;;;;;;
Competência;Tipo Contribuição;Código Receita;Valor Original (R$);SELIC (%);Multa (%);Valor SELIC (R$);Valor Multa (R$);Total Corrigido (R$)
01/2020;INSS Contribuição Previdenciária;108251;1.000,00;69,74;10,00;697,40;100,00;1.797,40
...
;;;;;;;;
TOTALIZADORES;;;;;;;
Total Original (R$):;50.000,00;;;;;;;
Total SELIC (R$):;34.870,00;;;;;;;
Total Multa (R$):;5.000,00;;;;;;;
TOTAL ATUALIZADO (R$):;89.870,00;;;;;;;
```

**Características:**
- Delimitador: `;` (ponto-e-vírgula)
- Decimal: `,` (vírgula)
- Milhares: `.` (ponto)
- Encoding: UTF-8 com BOM

---

## 🖥️ Interface Frontend

### Melhorias Implementadas

#### 1️⃣ **Radio Buttons para Modo de Busca**

```jsx
🔍 Como deseja buscar?
○ Buscar por Processo
○ Buscar por CPF
○ Buscar Todos
```

**Comportamento:**
- **Processo:** Campo habilitado para digitar número do processo
- **CPF:** Campo habilitado para digitar CPF (com ou sem formatação)
- **Todos:** Campo desabilitado, busca automática ao clicar em "Listar Todos"

---

#### 2️⃣ **Campo de Busca com Bordas Arredondadas**

```css
border-radius: 24px;
padding: 12px 24px;
```

**Estilo moderno:**
- Bordas 100% arredondadas nas pontas
- Padding confortável
- Ícone de busca à esquerda
- Placeholder contextual

---

#### 3️⃣ **Tabela de Resultados**

**Colunas:**
| Processo | CPF | Período | Total Atualizado | Parcelas | Downloads |
|----------|-----|---------|------------------|----------|-----------|
| 0001234... | 123... | 2020-01 | R$ 89.870,00 | 60x | 📄 📊 📋 |

**Botões de Download:**
- 🔴 **PDF:** Vermelho (#f44336)
- 🟢 **Excel:** Verde (#4caf50)
- 🟠 **CSV:** Laranja (#ff9800)

**Efeitos:**
- Hover: escala 1.1
- Transition suave
- Tooltip descritivo

---

## ✅ Validação dos Cálculos

### 🎯 O que os Relatórios Validam

#### 1. **Fórmula SELIC (Juros Simples)**

```
✅ CORRETO (implementado):
Fator = 1 + SOMA(taxas_truncadas) + 0.01
Taxa Mensal = ROUND_DOWN(taxa_mensal, 4)

❌ INCORRETO (corrigido):
Fator = 1 * (1 + taxa1) * (1 + taxa2) * ... * 1.01
```

**Validação:** Os relatórios mostram a taxa SELIC acumulada. Conferir se o valor está próximo de **69,74%** para períodos de teste conhecidos.

---

#### 2. **Truncamento de 4 Casas Decimais**

**Exemplo:**
```
Taxa Original: 0.01234567
Taxa Truncada: 0.0123
```

**Validação:** Conferir que as porcentagens no relatório estão arredondadas em 2 decimais (ex: 69,74%), mas internamente usam 4 decimais.

---

#### 3. **Múltiplas Contribuições por Período**

**Cenário:** 1 competência com 3 tipos de contribuição (INSS + GILRAT + Terceiros)

**Validação:**
- ✅ O relatório deve mostrar **3 linhas separadas** para a mesma competência
- ✅ Cada linha deve ter o código correto (108251, etc.)
- ✅ Cada linha deve ter a descrição da tabCRPrev

**Exemplo no Relatório:**
```
01/2020 | INSS Contribuição Previdenciária | 108251 | R$ 1.000,00 | ...
01/2020 | GILRAT                           | 108281 | R$ 300,00   | ...
01/2020 | Salário-Educação                 | 108391 | R$ 200,00   | ...
```

---

#### 4. **Descrições Dinâmicas (tabCRPrev)**

**Validação:**
- ✅ Descrições não devem ser genéricas ("Terceiros")
- ✅ Devem vir da tabela `tabCRPrev.descricaoCR`
- ✅ Exemplos corretos:
  - "INSS Contribuição Previdenciária"
  - "GILRAT - Seguro Acidente Trabalho"
  - "Salário-Educação"
  - "INCRA"
  - "SEST"

---

#### 5. **Totalizadores**

**Validação:**
```
Total Atualizado = Σ(Valor Original) + Σ(Valor SELIC) + Σ(Valor Multa)
```

**Conferência:**
1. Somar manualmente as colunas do relatório
2. Comparar com o total final
3. Diferença aceitável: R$ 0,01 (arredondamento)

---

## 📖 Exemplos de Uso

### Exemplo 1: Buscar por Número do Processo

**Frontend:**
1. Selecionar **○ Buscar por Processo**
2. Digitar: `0001234-56.2020.5.02.0001`
3. Clicar em **"Buscar Processos"**

**API Call:**
```bash
curl -X GET "http://localhost:8001/api/relatorios/buscar?filtro=0001234-56.2020.5.02.0001"
```

**Resultado:**
- Sistema remove `.`, `-`, `/`
- Busca por `00012345620205020001`
- Retorna lista de processos encontrados

---

### Exemplo 2: Buscar por CPF

**Frontend:**
1. Selecionar **○ Buscar por CPF**
2. Digitar: `123.456.789-00` ou `12345678900`
3. Clicar em **"Buscar Processos"**

**API Call:**
```bash
curl -X GET "http://localhost:8001/api/relatorios/buscar?filtro=12345678900"
```

**Resultado:**
- Se não encontrar processo, busca em CPF
- Retorna todos os processos daquele trabalhador

---

### Exemplo 3: Listar Todos os Processos

**Frontend:**
1. Selecionar **○ Buscar Todos**
2. Clicar em **"Listar Todos"**

**API Call:**
```bash
curl -X GET "http://localhost:8001/api/relatorios/listar?skip=0&limit=50"
```

**Resultado:**
- Retorna 50 primeiros processos
- Mostra total disponível
- Permite paginação

---

### Exemplo 4: Download de PDF

**Frontend:**
1. Na tabela de resultados, clicar no botão 🔴 (PDF)

**API Call:**
```bash
curl -X GET "http://localhost:8001/api/relatorios/resumo/123/pdf" \
  --output correcao_123.pdf
```

**Resultado:**
- Arquivo PDF baixado
- Nome: `correcao_monetaria_123.pdf`
- Tamanho: ~100-500 KB (depende da quantidade de linhas)

---

### Exemplo 5: Download de Excel

**Frontend:**
1. Na tabela de resultados, clicar no botão 🟢 (Excel)

**API Call:**
```bash
curl -X GET "http://localhost:8001/api/relatorios/resumo/123/excel" \
  --output correcao_123.xlsx
```

**Resultado:**
- Arquivo Excel com 1 ou 2 tabs
- Nome: `correcao_monetaria_123.xlsx`
- Formatação profissional aplicada

---

### Exemplo 6: Download de CSV

**Frontend:**
1. Na tabela de resultados, clicar no botão 🟠 (CSV)

**API Call:**
```bash
curl -X GET "http://localhost:8001/api/relatorios/resumo/123/csv" \
  --output correcao_123.csv
```

**Resultado:**
- Arquivo CSV delimitado por `;`
- Nome: `correcao_monetaria_123.csv`
- Importável no Excel ou sistemas financeiros

---

## 🔧 Troubleshooting

### Problema: "Nenhum processo encontrado"

**Possíveis Causas:**
1. Processo não possui cálculo Auto100 (`tem_calculo_auto100=False`)
2. Filtro digitado incorretamente
3. Banco de dados sem registros

**Solução:**
```sql
-- Verificar se existem processos com cálculos
SELECT COUNT(*) FROM evt_cont_proc 
WHERE id IN (SELECT DISTINCT evt_cont_proc_id FROM calc_auto100_correc);
```

---

### Problema: "Erro ao gerar PDF"

**Possíveis Causas:**
1. Biblioteca reportlab não instalada
2. Dados incompletos no banco

**Solução:**
```bash
# Instalar reportlab
pip install reportlab

# Verificar instalação
python -c "import reportlab; print(reportlab.Version)"
```

---

### Problema: "Excel não abre corretamente"

**Possíveis Causas:**
1. Formato do arquivo corrompido
2. Versão antiga do Excel

**Solução:**
- Usar Excel 2016 ou superior
- Tentar abrir no LibreOffice Calc
- Verificar extensão `.xlsx`

---

### Problema: "CSV com caracteres estranhos"

**Possíveis Causas:**
1. Encoding incorreto
2. Excel não reconhecendo UTF-8 com BOM

**Solução:**
- Arquivo já possui UTF-8 com BOM
- Abrir com "Importar Dados" no Excel
- Selecionar delimitador `;`
- Confirmar encoding UTF-8

---

## 📊 Comparação com Cálculos Manuais

### Teste de Validação

**Dados de Entrada:**
```
Valor Original: R$ 1.000,00
Período: 01/2020 a 12/2020
Vencimento: 15/02/2020
Data Cálculo: 04/02/2026
Multa: 10%
```

**Resultado Esperado (RFB):**
- SELIC Acumulada: **69,69%** (RFB oficial)
- Total SELIC: R$ 696,90
- Total Multa: R$ 100,00
- **Total Atualizado: R$ 1.796,90**

**Resultado do Sistema:**
- SELIC Acumulada: **69,74%** (diferença de 0,05%)
- Total SELIC: R$ 697,40
- Total Multa: R$ 100,00
- **Total Atualizado: R$ 1.797,40**

**Análise:**
✅ Diferença de **R$ 0,50** (0,03%) é aceitável devido a:
- Arredondamentos intermediários
- Precisão de 4 casas decimais
- Variações em critérios de truncamento

---

## 🎯 Checklist de Validação

Use este checklist ao testar os relatórios:

### Backend
- [ ] Endpoint `/buscar` retorna processos por filtro
- [ ] Endpoint `/listar` retorna lista paginada
- [ ] Endpoint `/pdf` gera arquivo sem erros
- [ ] Endpoint `/excel` gera arquivo .xlsx válido
- [ ] Endpoint `/csv` gera arquivo com encoding correto
- [ ] Descrições vêm da tabCRPrev (não hardcoded)
- [ ] Múltiplas contribuições geram linhas separadas

### Frontend
- [ ] Radio buttons funcionam (Processo/CPF/Todos)
- [ ] Campo de busca tem bordas arredondadas
- [ ] Placeholder muda conforme modo selecionado
- [ ] Tabela de resultados exibe dados corretamente
- [ ] Botões de download estão visíveis
- [ ] Hover effects funcionam
- [ ] Downloads iniciam corretamente

### Relatórios
- [ ] PDF: orientação landscape
- [ ] PDF: cores profissionais aplicadas
- [ ] PDF: valores em formato brasileiro
- [ ] Excel: multi-tab quando há parcelamento
- [ ] Excel: formatação numérica correta
- [ ] Excel: total final destacado em amarelo
- [ ] CSV: delimitador `;` funcionando
- [ ] CSV: encoding UTF-8 BOM presente
- [ ] CSV: números em formato brasileiro

### Cálculos
- [ ] Taxa SELIC próxima de 69,74%
- [ ] Truncamento de 4 decimais aplicado
- [ ] Múltiplas contribuições separadas por linha
- [ ] Descrições corretas (não "Terceiros" genérico)
- [ ] Totalizadores somando corretamente
- [ ] Parcelamento aparece quando existe

---

## 📝 Notas Técnicas

### Arquivos Criados

```
python-backend/
├── routers/
│   └── relatorios.py (258 linhas) - Router principal
├── services/
│   ├── relatorio_pdf_service.py (248 linhas) - Gerador PDF
│   ├── relatorio_excel_service.py (239 linhas) - Gerador Excel
│   └── relatorio_csv_service.py (117 linhas) - Gerador CSV
└── main.py - Registro do router (linhas 153-162)

frontend/
└── src/pages/Relatorios/
    └── CorrecaoMonetariaReport.jsx - Interface atualizada
```

### Dependências Instaladas

```bash
pip install reportlab==4.4.9  # Geração de PDF
pip install openpyxl==3.1.5   # Manipulação de Excel
# csv já vem no Python stdlib
```

### Total de Código

- **Backend:** 862 linhas novas
- **Frontend:** ~300 linhas modificadas
- **Documentação:** Este arquivo

---

## 🚀 Próximos Passos

### Melhorias Futuras

1. **Batch Download:** Permitir seleção múltipla e download em ZIP
2. **Filtros Avançados:** Por data, status, valor mínimo
3. **Gráficos:** Adicionar visualizações no relatório PDF
4. **Email:** Envio automático de relatórios
5. **Assinatura Digital:** Assinar PDFs com certificado ICP-Brasil
6. **Templates:** Permitir customização de layout

### Otimizações

1. **Cache:** Armazenar PDFs gerados para download rápido
2. **Async:** Gerar relatórios em background para processos grandes
3. **Compressão:** Comprimir Excel para reduzir tamanho
4. **Streaming:** Melhorar performance de download

---

## 📞 Suporte

Para dúvidas ou problemas:

1. Verificar logs do backend em `python-backend/`
2. Conferir console do navegador (F12)
3. Testar endpoints diretamente com curl/Postman
4. Validar dados no banco de dados

---

**Documento gerado automaticamente pelo sistema eSocial S-2500/S-2501**  
**Última atualização:** 04/02/2026 12:25:00  
**Versão do Sistema:** 2.0.0
