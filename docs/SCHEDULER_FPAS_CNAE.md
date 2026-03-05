# 📅 Scheduler Automático FPAS/CNAE — Tabelas 4, 24, 51, 56

> **Arquivo:** `python-backend/scheduler_tabelas_fpas_cnae.py` (~996 linhas)  
> **Criado em:** 03/03/2026  
> **Última atualização:** 03/03/2026

---

## 📋 Índice

1. [Visão Geral](#1-visão-geral)
2. [Tabelas Monitoradas](#2-tabelas-monitoradas)
3. [Arquitetura e Fluxo](#3-arquitetura-e-fluxo)
4. [Configuração](#4-configuração)
5. [Parsers por Tabela](#5-parsers-por-tabela)
6. [Lógica de Comparação](#6-lógica-de-comparação)
7. [Self-Healing FPAS](#7-self-healing-fpas)
8. [Endpoints da API](#8-endpoints-da-api)
9. [Frontend — Painel de Sincronização](#9-frontend--painel-de-sincronização)
10. [Logs e Resumo JSON](#10-logs-e-resumo-json)
11. [Resultados da Primeira Sincronização](#11-resultados-da-primeira-sincronização)
12. [Decisões Técnicas](#12-decisões-técnicas)
13. [Troubleshooting](#13-troubleshooting)
14. [Manutenção e Evolução](#14-manutenção-e-evolução)

---

## 1. Visão Geral

O scheduler FPAS/CNAE sincroniza automaticamente as tabelas de **FPAS** (Fundo de Previdência e Assistência Social) e **CNAE** (Classificação Nacional de Atividades Econômicas) com os dados oficiais do portal eSocial do governo.

**Por que existe:** O governo pode a qualquer momento incluir novos códigos FPAS/CNAE, encerrar códigos existentes (adicionando `dtFim`), ou alterar alíquotas/RAT. Sem monitoramento automático, o usuário poderia gerar XMLs com dados desatualizados.

**Exemplo real:** Na primeira sincronização, foi detectado o FPAS 744 com `cod_terc=0512` e alíquota 0,25% — um código totalmente novo que não existia no banco original.

---

## 2. Tabelas Monitoradas

| Tabela | ID Download | Descrição | Registros (~) |
|--------|------------|-----------|---------------|
| **Tabela 4** | `TABELA4\|1` | Código e Alíquotas FPAS/Terceiros | ~108 |
| **Tabela 24** | `TABELA24\|3` | Compatibilidade FPAS × Classificação Tributária | ~26 |
| **Tabela 51** | `TABELA51\|1` | Códigos de Terceiro | ~13 |
| **Tabela 56** | `TABELA56\|1` | CNAE — Classificação Nacional de Atividades Econômicas | ~1530 |

### Formato CSV por Tabela

**Tabela 4 (FPAS):**
```
CODFPAS|INDCOOP|DtInicio|DtFim|CLASSTRIB|CODTERC|ALIQTERC
507|0;Nulo|01012014|||0001|2,5
507|0;Nulo|01012014|||0002|0,2
```

**Tabela 24 (Compatibilidade):**
```
CODIGO|LCLASSTRIB|DTINICIO|DTFIM
507|01;02;03;...;99|01012014|
```

**Tabela 51 (Terceiros):**
```
CODIGO|DESCRICAO|DTINICIO|DTFIM|OBRIGA
0001|Salário Educação|01012014||S
```

**Tabela 56 (CNAE):**
```
CodCNAE|Descricao|DtInicio|DtFim|Aliquota
0111301|Cultivo de arroz|01012013||3
```

---

## 3. Arquitetura e Fluxo

### Fluxo Completo de Sincronização

```
┌─────────────────────────────────────────────────────┐
│ 1. SESSÃO HTTP                                       │
│    GET frontend.esocial.gov.br/adm/                  │
│    → Obter __RequestVerificationToken (anti-forgery) │
└──────────────────────┬──────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────┐
│ 2. DOWNLOAD (4 tabelas)                              │
│    POST BaixarConteudoTabela                         │
│    Body: CodigoTabela + Token                        │
│    → Retorna CSVs pipe-delimited (UTF-8 BOM)        │
└──────────────────────┬──────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────┐
│ 3. PARSE                                             │
│    _parse_tabela4()  → FPAS entries                  │
│    _parse_tabela24() → Compatibilidade entries       │
│    _parse_tabela51() → Terceiros entries             │
│    _parse_tabela56() → CNAE entries                  │
└──────────────────────┬──────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────┐
│ 4. COMPARAÇÃO                                        │
│    _compare_cnae()  → novos/encerrados/RAT/desc     │
│    _compare_fpas()  → novos/encerrados/alíquota     │
│    (ignora CODTERC=0000, linhas estruturais)         │
└──────────────────────┬──────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────┐
│ 5. SELF-HEALING                                      │
│    _reparar_fpas_vazios()                            │
│    → Remove cod_terc=0000                            │
│    → Herda tipo_contribuicao/cod_receita vazios      │
└──────────────────────┬──────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────┐
│ 6. APLICAR ALTERAÇÕES                                │
│    _aplicar_atualizacoes_cnae() → INSERT/UPDATE      │
│    _aplicar_atualizacoes_fpas() → INSERT/UPDATE      │
│    (com herança de tipo_contribuicao/cod_receita)    │
└──────────────────────┬──────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────┐
│ 7. FINALIZAR                                         │
│    Backup CSVs → TABELA4_backup.csv, etc.            │
│    Resumo JSON → fpas_cnae_scheduler_resumo.json     │
└─────────────────────────────────────────────────────┘
```

### Diagrama de Componentes

```
                    ┌──────────────────────┐
                    │  APScheduler         │
                    │  BackgroundScheduler  │
                    │  (30 dias interval)   │
                    └──────────┬───────────┘
                               │
                    ┌──────────▼───────────┐
                    │  job_wrapper()        │
                    │  → verificar_         │
                    │    atualizar_         │
                    │    fpas_cnae()        │
                    └──────────┬───────────┘
                               │
          ┌────────────────────┼────────────────────┐
          ▼                    ▼                     ▼
  ┌───────────────┐  ┌─────────────────┐  ┌─────────────────┐
  │ Portal eSocial│  │  SQLite s2501.db│  │  Backup CSVs    │
  │ (download)    │  │  (CNAE + FPAS)  │  │  + Resumo JSON  │
  └───────────────┘  └─────────────────┘  └─────────────────┘
```

---

## 4. Configuração

### Variáveis de Ambiente

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `FPAS_CNAE_INTERVAL_DAYS` | `30` | Intervalo em dias entre verificações automáticas |

### Controle Liga/Desliga

```python
# Linha 12 do scheduler_tabelas_fpas_cnae.py
SCHEDULER_FPAS_CNAE_ENABLED = True  # Altere para False para pausar
```

### Constantes Internas

```python
ESOCIAL_ADM_URL = 'https://frontend.esocial.gov.br/adm/'
ESOCIAL_DOWNLOAD_URL = 'https://frontend.esocial.gov.br/adm/Home/BaixarConteudoTabela'
RESUMO_PATH = 'fpas_cnae_scheduler_resumo.json'
SCHEDULER_INTERVAL_DAYS = 30  # (via env ou padrão)
```

### Registro no Startup (`main.py`)

```python
@app.on_event("startup")
async def startup_event():
    # ... outros schedulers ...
    iniciar_scheduler_fpas_cnae()

@app.on_event("shutdown")
async def shutdown_event():
    parar_scheduler_fpas_cnae()
```

---

## 5. Parsers por Tabela

Cada tabela tem um parser dedicado que converte o CSV pipe-delimited em lista de dicts.

### `_parse_tabela4()` — FPAS/Terceiros

| Campo CSV | Campo Dict | Tipo | Exemplo |
|-----------|-----------|------|---------|
| `CODFPAS` | `codfpas` | str | `"507"` |
| `INDCOOP` | `indcoop` | str | `"0;Nulo"` |
| `DtInicio` | `dtinicio` | date | `2014-01-01` |
| `DtFim` | `dtfim` | date\|None | `None` |
| `CLASSTRIB` | `classtrib` | str | `"01;02;03"` |
| `CODTERC` | `codterc` | str | `"0001"` |
| `ALIQTERC` | `aliqterc` | float | `2.5` |

### `_parse_tabela56()` — CNAE

| Campo CSV | Campo Dict | Tipo | Exemplo |
|-----------|-----------|------|---------|
| `CodCNAE` | `codcnae` | str(7) | `"0111301"` |
| `Descricao` | `descricao` | str | `"Cultivo de arroz"` |
| `DtInicio` | `dtinicio` | date | `2013-01-01` |
| `DtFim` | `dtfim` | date\|None | `None` |
| `Aliquota` | `aliquota` | float | `3.0` (RAT) |

### `_parse_tabela24()` e `_parse_tabela51()`

Tabelas complementares parseadas mas atualmente usadas apenas para backup e referência futura.

---

## 6. Lógica de Comparação

### CNAE — `_compare_cnae()`

**Chave de comparação:** `codcnae` (7 dígitos)

| Tipo de Mudança | Detecção | Ação no Banco |
|-----------------|----------|---------------|
| **Novo** | `codcnae` existe no eSocial mas não no banco | INSERT com `codfpas`, `rat`, `descr_ativ`, `cod_terc` |
| **Encerrado** | eSocial tem `dtFim`, banco não | UPDATE `dtfim` no registro |
| **RAT alterado** | `aliquota` diverge > 0.001 | UPDATE `rat` |
| **Descrição alterada** | `descricao` diferente (case-insensitive) | UPDATE `descr_ativ` |

### FPAS — `_compare_fpas()`

**Chave de comparação:** `(codfpas, cod_terc)` — chave composta

| Tipo de Mudança | Detecção | Ação no Banco |
|-----------------|----------|---------------|
| **Novo** | Par `(codfpas, codterc)` não existe no banco | INSERT herdando `tipo_contribuicao`/`cod_receita` |
| **Encerrado** | eSocial tem `dtFim`, banco não | UPDATE `dtfim` |
| **Alíquota alterada** | `aliqterc` diverge > 0.001 | UPDATE `percentual` |

**Filtro importante:** Registros com `CODTERC=0000` são **ignorados** na comparação. São linhas estruturais da Tabela 4 que sempre têm `ALIQTERC=0` e não representam contribuição real.

---

## 7. Self-Healing FPAS

### O Problema

A Tabela 4 do eSocial fornece apenas: `CODFPAS|INDCOOP|DtInicio|DtFim|CLASSTRIB|CODTERC|ALIQTERC`. 

Os campos `tipo_contribuicao` e `cod_receita` (essenciais para a classificação fiscal) **não existem** no CSV. Esses campos são parte da estrutura interna do banco e precisam ser herdados de registros pré-existentes.

### A Solução — `_reparar_fpas_vazios()`

Executa a cada sync, **independentemente** de haver mudanças:

```python
def _reparar_fpas_vazios(db) -> int:
    # 1. Remover registros cod_terc=0000 (lixo estrutural)
    lixo_0000 = db.query(Fpas).filter(Fpas.cod_terc == '0000').all()
    for reg in lixo_0000:
        db.delete(reg)
    
    # 2. Reparar registros sem tipo_contribuicao/cod_receita
    registros_vazios = db.query(Fpas).filter(
        (Fpas.tipo_contribuicao == '') | (Fpas.tipo_contribuicao.is_(None))
    ).all()
    for reg in registros_vazios:
        tipo, receita = _buscar_referencia_fpas(db, reg.codfpas)
        if tipo:
            reg.tipo_contribuicao = tipo
            reg.cod_receita = receita
    db.commit()
```

### Herança de Referência — `_buscar_referencia_fpas()`

```python
def _buscar_referencia_fpas(db, codfpas):
    """Busca tipo_contribuicao e cod_receita de registro existente com mesmo codfpas."""
    ref = db.query(Fpas).filter(
        Fpas.codfpas == codfpas,
        Fpas.tipo_contribuicao != '',
        Fpas.tipo_contribuicao.isnot(None),
    ).first()
    return (ref.tipo_contribuicao, ref.cod_receita) if ref else ('', '')
```

### Resultados do Self-Healing (03/03/2026)

| Ação | Quantidade |
|------|-----------|
| Registros `cod_terc=0000` removidos | 9 |
| `tipo_contribuicao`/`cod_receita` reparados | 69 |
| Sem referência (código totalmente novo) | 1 (FPAS 744/0512) |
| **Total FPAS após limpeza** | **179** |

---

## 8. Endpoints da API

### Status do Scheduler

```
GET /api/esocial/fpas-cnae/scheduler/status
```

**Resposta:**
```json
{
  "rodando": true,
  "nome": "Verificar FPAS/CNAE eSocial (a cada 30 dias)",
  "proxima_execucao": "03/04/2026 21:44:11",
  "intervalo": "30 dias"
}
```

### Logs de Execução

```
GET /api/esocial/fpas-cnae/scheduler/logs
```

**Resposta:** Array de execuções anteriores (do resumo JSON).

### Forçar Sincronização

```
POST /api/esocial/fpas-cnae/atualizar
```

**Resposta:** Resultado completo da sincronização:
```json
{
  "data_execucao": "03/03/2026 21:45:19",
  "tabelas_baixadas": {
    "TABELA4": {"nome": "Código e Alíquotas FPAS/Terceiros", "bytes": 3228, "status": "ok"},
    "TABELA24": {"nome": "Compatibilidade FPAS x Classificação Tributária", "bytes": 1251, "status": "ok"},
    "TABELA51": {"nome": "Códigos de Terceiro", "bytes": 370, "status": "ok"},
    "TABELA56": {"nome": "CNAE", "bytes": 120634, "status": "ok"}
  },
  "cnae": {"total_bd": 1358, "total_esocial": 1358, "novos": 0, "encerrados": 0, "rat_alterados": 0, "desc_alterados": 0},
  "fpas": {"total_bd": 179, "total_esocial": 77, "novos": 0, "encerrados": 0, "aliq_alterados": 0, "reparos_aplicados": 0},
  "status": "sucesso",
  "duracao_segundos": 1.8
}
```

---

## 9. Frontend — Painel de Sincronização

**Arquivo:** `frontend/src/components/Tabelas.js`

### Funcionalidades Adicionadas

- **Indicador de status:** Badge visual mostrando se o scheduler está ativo/inativo
- **Botão "Sincronizar Agora":** Dispara `POST /api/esocial/fpas-cnae/atualizar`
- **Tabela de histórico:** Mostra data, duração e resumo das últimas execuções

### States Adicionados

```javascript
const [schedulerStatus, setSchedulerStatus] = useState(null);
const [schedulerLogs, setSchedulerLogs] = useState([]);
const [showSchedulerPanel, setShowSchedulerPanel] = useState(false);
const [syncLoading, setSyncLoading] = useState(false);
```

---

## 10. Logs e Resumo JSON

### Arquivo de Log: `fpas_cnae_scheduler.log`

```
2026-03-03 21:45:19 - FpasCnaeScheduler - INFO - 🔄 Verificação FPAS/CNAE – Tabelas 4, 24, 51, 56
2026-03-03 21:45:19 - FpasCnaeScheduler - INFO - ✅ Sessão eSocial criada, token obtido
2026-03-03 21:45:19 - FpasCnaeScheduler - INFO - 📊 Tabela 4: 108 registros parseados
2026-03-03 21:45:19 - FpasCnaeScheduler - INFO - 📊 Tabela 56: 1530 registros parseados
2026-03-03 21:45:21 - FpasCnaeScheduler - INFO - 🗑️ Removendo 9 registros FPAS cod_terc=0000
2026-03-03 21:45:21 - FpasCnaeScheduler - INFO - 🔧 Reparando 1 registros FPAS sem tipo_contribuicao
2026-03-03 21:45:21 - FpasCnaeScheduler - INFO - ✅ FPAS sem alterações
2026-03-03 21:45:21 - FpasCnaeScheduler - INFO - ✅ Verificação FPAS/CNAE concluída em 1.8s
```

**Rotação:** RotatingFileHandler, 200 KB máx, 3 backups.

### Resumo JSON: `fpas_cnae_scheduler_resumo.json`

Array com histórico de execuções, cada entrada com:
```json
{
  "data_execucao": "03/03/2026 21:45:19",
  "cnae": {"total_bd": 1358, "novos": 0, "encerrados": 0, "rat_alterados": 0},
  "fpas": {"total_bd": 179, "novos": 0, "reparos_aplicados": 9},
  "status": "sucesso",
  "duracao_segundos": 1.8
}
```

### Backups CSV

Após cada sincronização, os CSVs originais são salvos em:
- `python-backend/TABELA4_backup.csv`
- `python-backend/TABELA24_backup.csv`
- `python-backend/TABELA51_backup.csv`
- `python-backend/TABELA56_backup.csv`

---

## 11. Resultados da Primeira Sincronização

**Data:** 03/03/2026

### CNAE (Tabela 56)

| Tipo | Quantidade |
|------|-----------|
| Novos CNAEs | 70 |
| Encerrados (com dtFim) | 145 |
| RAT alterado | 6 |
| Descrição alterada | 122 |

### FPAS (Tabela 4)

| Tipo | Quantidade |
|------|-----------|
| Novos FPAS | 71 |
| Alíquotas alteradas | 6 |

### Segunda Execução

- **0 alterações** — idempotência confirmada ✅

---

## 12. Decisões Técnicas

### Por que excluir `CODTERC=0000`?

Na Tabela 4, cada código FPAS tem uma "linha-mãe" com `CODTERC=0000` e `ALIQTERC=0`. É apenas um marcador de existência — as alíquotas reais estão nas linhas com `CODTERC` específico (0001=Sal.Educação, 0002=Incra, etc.). Incluir no banco poluía a visualização com registros sem percentual.

**Evidência:** Todos os 8 registros `CODTERC=0000` da Tabela 4 tinham `ALIQTERC=0`. Os 2 registros antigos pré-existentes (582, 779) com `cod_terc=0000` também não tinham percentual preenchido.

### Por que herdar `tipo_contribuicao` e `cod_receita`?

O CSV da Tabela 4 não fornece esses campos. Porém, são essenciais para a geração correta de guias de pagamento (DARF). A solução é herdar do primeiro registro existente no banco com o mesmo `codfpas` que já tenha esses campos preenchidos.

**Limitação:** Códigos FPAS totalmente novos (sem qualquer registro pré-existente) ficarão com esses campos vazios até serem classificados manualmente. Exemplo: FPAS 744 (novo, único registro `cod_terc=0512`, alíq 0,25%).

### Por que usar chave composta `(codfpas, cod_terc)`?

Um mesmo código FPAS pode ter múltiplas linhas com alíquotas diferentes por terceiro. Exemplo do FPAS 507:

| cod_terc | Significado | Alíquota |
|----------|------------|----------|
| 0001 | Sal. Educação | 2,5% |
| 0002 | Incra | 0,2% |
| 0004 | Senai | 1,0% |
| 0008 | Sesi | 1,5% |
| 0064 | Sebrae | 0,6% |
| 4096 | Sesc | 2,5% |

### Por que o self-healing roda a cada sync?

Garante robustez: se por qualquer motivo um registro for inserido sem `tipo_contribuicao` (erro, import manual, etc.), será reparado na próxima execução do scheduler.

---

## 13. Troubleshooting

### Scheduler não inicia

1. Verificar `SCHEDULER_FPAS_CNAE_ENABLED = True` (linha 12)
2. Verificar se `apscheduler` está instalado: `pip install apscheduler`
3. Verificar logs: `fpas_cnae_scheduler.log`

### Token anti-forgery não encontrado

O portal eSocial pode estar fora do ar. O scheduler logará o erro e tentará novamente no próximo intervalo.

### Registros FPAS sem tipo_contribuicao

Se um código FPAS é totalmente novo (sem registros pré-existentes), o self-healing não consegue herdar. É necessário classificar manualmente via interface ou SQL:

```sql
UPDATE fpas 
SET tipo_contribuicao = 'Prev. Social', cod_receita = '113851'
WHERE codfpas = '744' AND tipo_contribuicao = '';
```

### Erro de conexão SSL

`urllib3.disable_warnings` está ativo e `session.verify = False`. Se houver problemas de proxy/firewall, verificar acesso a `frontend.esocial.gov.br`.

---

## 14. Manutenção e Evolução

### Alterar Intervalo de Sincronização

```bash
# Variável de ambiente (antes de iniciar o backend)
set FPAS_CNAE_INTERVAL_DAYS=15
```

Ou editar o valor padrão na linha 66 do arquivo.

### Adicionar Nova Tabela ao Monitoramento

1. Adicionar entrada em `TABELAS_CONFIG`
2. Criar parser `_parse_tabelaXX()`
3. Criar comparador `_compare_XX()`
4. Criar aplicador `_aplicar_atualizacoes_XX()`
5. Integrar na função principal `verificar_atualizar_fpas_cnae()`

### Usar Tabelas 24 e 51

Atualmente parseadas e salvas em backup, mas não comparadas com banco. Para ativar:
- **Tabela 24:** Criar tabela SQLAlchemy de compatibilidade FPAS×ClassTrib
- **Tabela 51:** Poderia enriquecer a coluna `tipo_contribuicao` automaticamente a partir da descrição do código de terceiro

### Forçar Sincronização via API

```bash
curl -X POST http://localhost:8001/api/esocial/fpas-cnae/atualizar
```

---

**📅 Scheduler FPAS/CNAE — Sistema eSocial S-2500/S-2501**  
*Sincronização automática mensal com portal eSocial*  
*Documentação criada em 03 de Março de 2026*
