# Histórico Completo: CNAE, FPAS e Scheduler

**Período:** 09/03/2026 — 10/03/2026  
**Arquivos afetados:** banco `s2501.db`, `scheduler_tabelas_fpas_cnae.py`, `imports/CNAE.txt`, `imports/FPAS.txt`

---

## 1. Problema Inicial: Tabela CNAE Invisível no Frontend (09/03)

### Sintoma
A tela de Tabelas no frontend exibia FPAS corretamente, mas CNAE aparecia **vazia** — apesar de 2.584 registros no banco.

### Causa Raiz
O script `imports/reimport_cnae.py` criava a tabela com Primary Key composta `(codcnae, codfpas, cod_terc)`, sem coluna `id` autoincrement. O ORM SQLAlchemy (`models.py`) espera `id INTEGER PRIMARY KEY AUTOINCREMENT`, causando falha silenciosa na serialização.

### Correção
Tabela recriada com schema correto:

```sql
CREATE TABLE cnae (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    codcnae VARCHAR(7) NOT NULL,
    cnae_org VARCHAR(9),
    codfpas VARCHAR(3) NOT NULL,
    rat DECIMAL(5, 4) NOT NULL,
    descr_ativ VARCHAR(200),
    cod_terc VARCHAR(4) NOT NULL,
    op_simples VARCHAR(10),
    mei VARCHAR(10),
    tipo VARCHAR(40),
    dtinicio DATE,
    dtfim DATE
);
```

2.584 registros restaurados com sucesso.

---

## 2. Importação FPAS (09/03)

### Sintoma
Tabela FPAS com 0 registros.

### Correção
Reimportação a partir de `imports/FPAS.txt` (formato CSV com aspas): **117 registros**.

Colunas FPAS:
| Coluna | Tipo |
|--------|------|
| codfpas | VARCHAR(3) |
| tipo_contribuicao | VARCHAR(50) |
| percentual | DECIMAL |
| cod_receita | VARCHAR(10) |
| cod_terc | VARCHAR(4) |
| ini_per | VARCHAR(10) |
| fim_per | VARCHAR(10) |
| coop | VARCHAR(1) |
| ccp | VARCHAR(1) |
| agro | VARCHAR(1) |
| dtinicio | DATE |
| dtfim | DATE |

---

## 3. Desativação do Scheduler FPAS/CNAE (09/03)

### Motivo
O scheduler automático (`scheduler_tabelas_fpas_cnae.py`) baixava dados do portal eSocial e, ao atualizar, **zerava colunas** `cod_terc`, `op_simples`, `mei` e `tipo` na CNAE — porque o mapeamento de campos era incompleto.

### Correção
Flag de controle desativado:

```python
# scheduler_tabelas_fpas_cnae.py (linha 14)
SCHEDULER_FPAS_CNAE_ENABLED = False
```

### Para reativar futuramente
1. Revisar mapeamento de todas as colunas no scheduler
2. Alterar `SCHEDULER_FPAS_CNAE_ENABLED = True`
3. Reiniciar o backend

---

## 4. Dados Sujos na Coluna `tipo` da CNAE (09/03)

### Sintoma
Valores `tipo` continham dados concatenados:
```
'Rural CCP,01/01/2013,'    ← tipo + dtinicio + dtfim grudados
'Cooperativa,01/01/2013,'
```

### Causa Raiz
O arquivo `CNAE.txt` original usava aspas duplas (`"Rural CCP""`) com double-double-quote antes da vírgula, quebrando o parser CSV. Os campos `tipo`, `dtinicio` e `dtfim` eram lidos como um único campo.

### Correção Temporária (09/03)
Split na vírgula diretamente no banco — 2.584 registros corrigidos:
- `tipo` limpo: `Rural CCP`, `Cooperativa`, `Agroindústria Dec. 1.146`, NULL
- `dtinicio` extraído: `2013-01-01`

---

## 5. Correção Definitiva do CNAE.txt (10/03)

### Problema Residual
Após a primeira limpeza, o arquivo `CNAE.txt` original ainda tinha dois problemas:
1. **Header sem nomes de coluna** — campos 10 e 11 tinham `01/01/2013` e vazio em vez de `dtinicio` e `dtfim`
2. **Vírgulas em descrições** — 656 linhas tinham vírgula em `descr_ativ` (ex: "Horticultura, exceto morango"), quebrando o parsing por vírgula

### Solução Adotada: Separador Pipe (`|`)
O TXT foi reformatado com separador `|` (pipe) e valores dos tipos atualizados:

**Header:**
```
codcnae|cnae_org|codfpas|rat|descr_ativ|cod_terc|op_simples|mei|tipo|dtinicio|dtfim|
```

**Exemplo de dados:**
```
0111301|0111-3/01|787|3|Cultivo de arroz|0515|Sim|Não|Rural (Folha de Pagamento)|01/01/2013||
0121101|0121-1/01|787|3|Horticultura, exceto morango|0515|Sim|Sim|Rural (Folha de Pagamento)|01/01/2013||
```

### Reimportação (10/03)
- DELETE de todos os registros antigos
- Importação com parser pipe: **2.584 registros, 0 erros**
- Datas convertidas de `DD/MM/YYYY` → `YYYY-MM-DD` (ISO)

### Valores distintos após reimportação:
| Campo | Valores |
|-------|---------|
| tipo | `Rural (Folha de Pagamento)`, `Cooperativa`, `Agroindústria Dec. 1.146`, NULL |
| dtinicio | `2013-01-01` |
| dtfim | NULL |

---

## Resumo Geral

| Data | Ação | Resultado |
|------|------|-----------|
| 09/03 | Recriação tabela CNAE (schema correto com `id`) | 2.584 registros, frontend funcional |
| 09/03 | Importação FPAS de `FPAS.txt` | 117 registros |
| 09/03 | Desativação scheduler FPAS/CNAE | `ENABLED = False` |
| 09/03 | Limpeza campo `tipo` (split vírgula) | 2.584 registros corrigidos |
| 10/03 | CNAE.txt reformatado para pipe (`\|`) | Arquivo fonte definitivo |
| 10/03 | Reimportação CNAE do TXT corrigido | 2.584 registros, 0 erros |

---

## Arquivos Relevantes

| Arquivo | Status | Descrição |
|---------|--------|-----------|
| `imports/CNAE.txt` | ✅ Corrigido | Separador pipe, 11 colunas, 2.584 linhas |
| `imports/FPAS.txt` | ✅ OK | CSV com aspas, 12 colunas, 117 linhas |
| `scheduler_tabelas_fpas_cnae.py` | ⏸️ Pausado | `ENABLED = False` (linha 14) |
| `models.py` (classe `Cnae`, linha 384) | ✅ OK | Schema com id, dtinicio, dtfim |
| `models.py` (classe `Fpas`, linha 400) | ✅ OK | Schema com id, dtinicio, dtfim |
| `imports/reimport_cnae.py` | ⚠️ NÃO USAR | Dropa tabela com schema incompatível |

---

## Layout Final dos Arquivos de Importação

### CNAE.txt — Separador: `|` (pipe)
| # | Coluna | Tipo SQLite | Exemplo |
|---|--------|-------------|---------|
| 1 | codcnae | VARCHAR(7) | `0111301` |
| 2 | cnae_org | VARCHAR(9) | `0111-3/01` |
| 3 | codfpas | VARCHAR(3) | `787` |
| 4 | rat | DECIMAL(5,4) | `3` |
| 5 | descr_ativ | VARCHAR(200) | `Cultivo de arroz` |
| 6 | cod_terc | VARCHAR(4) | `0515` |
| 7 | op_simples | VARCHAR(10) | `Sim` |
| 8 | mei | VARCHAR(10) | `Não` |
| 9 | tipo | VARCHAR(40) | `Rural (Folha de Pagamento)` |
| 10 | dtinicio | DATE (DD/MM/YYYY) | `01/01/2013` |
| 11 | dtfim | DATE (DD/MM/YYYY) | *(vazio)* |

### FPAS.txt — Separador: `,` (vírgula) com aspas duplas
| # | Coluna | Tipo SQLite | Exemplo |
|---|--------|-------------|---------|
| 1 | codfpas | VARCHAR(3) | `507` |
| 2 | tipo_contribuicao | VARCHAR(50) | `Prev. Social` |
| 3 | percentual | DECIMAL | `20` |
| 4 | cod_receita | VARCHAR(10) | `113851` |
| 5 | cod_terc | VARCHAR(4) | `0079` |
| 6 | ini_per | VARCHAR(10) | *(vazio)* |
| 7 | fim_per | VARCHAR(10) | *(vazio)* |
| 8 | coop | VARCHAR(1) | `N` |
| 9 | ccp | VARCHAR(1) | `N` |
| 10 | agro | VARCHAR(1) | `N` |
| 11 | dtinicio | DATE (DD/MM/YYYY) | `01/01/2013` |
| 12 | dtfim | DATE (DD/MM/YYYY) | *(vazio)* |
