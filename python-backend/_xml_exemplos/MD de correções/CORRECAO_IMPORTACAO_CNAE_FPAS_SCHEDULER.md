# Correção: Importação CNAE/FPAS + Pausa do Scheduler

**Data:** 09/03/2026  
**Arquivos afetados:** 2 (1 banco de dados + 1 scheduler)  
**Severidade:** Bloqueante (tabela CNAE invisível no frontend)

---

## Problema 1: Tabela CNAE não carregava no frontend

### Sintoma

A tela de Tabelas no frontend exibia os dados de FPAS corretamente, mas a tabela CNAE aparecia vazia — apesar de o banco conter 2.584 registros.

### Causa Raiz

O script `imports/reimport_cnae.py` (executado anteriormente) fazia **DROP TABLE + CREATE TABLE** com uma Primary Key composta:

```sql
-- Schema ERRADO criado pelo reimport_cnae.py
CREATE TABLE cnae (
    codcnae VARCHAR(7) NOT NULL,
    ...
    PRIMARY KEY (codcnae, codfpas, cod_terc)
);
```

Porém, o modelo SQLAlchemy (`models.py`) espera:

```python
class Cnae(database.Base):
    __tablename__ = 'cnae'
    id = Column(Integer, primary_key=True, autoincrement=True)  # ← obrigatório
    ...
    dtinicio = Column(Date)   # ← não existia
    dtfim = Column(Date)      # ← não existia
```

Sem a coluna `id`, o ORM falhava silenciosamente ao tentar mapear os registros, resultando em lista vazia na API `/tabelas/cnae/`.

### Correção Aplicada

1. Backup dos 2.584 registros existentes em memória
2. `DROP TABLE cnae`
3. Recriação com schema correto (incluindo `id AUTOINCREMENT`, `dtinicio`, `dtfim`)
4. Reinserção dos 2.584 registros

**Schema correto:**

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

---

## Problema 2: Scheduler FPAS/CNAE zerava colunas

### Sintoma

O scheduler automático de atualização FPAS/CNAE (`scheduler_tabelas_fpas_cnae.py`) baixava dados do portal eSocial e, ao atualizar o banco, **zerava colunas** como `cod_terc`, `op_simples`, `mei` e `tipo` na tabela CNAE — porque o mapeamento de campos do scheduler não incluía todas as colunas do CSV/modelo.

### Correção Aplicada

Scheduler **pausado** via flag de controle:

```python
# scheduler_tabelas_fpas_cnae.py (linha 12-14)
# CONTROLE DO SCHEDULER — altere para False para pausar
# PAUSADO em 09/03/2026: Scheduler zerava colunas (cod_terc, op_simples, mei, tipo).
# Necessita revisão antes de reativar.
SCHEDULER_FPAS_CNAE_ENABLED = False
```

A função `iniciar_scheduler_fpas_cnae()` verifica esse flag e não inicia o job quando `False`.

### Para reativar

1. Revisar a função de atualização no scheduler para garantir que **todas** as colunas do modelo são preservadas
2. Alterar `SCHEDULER_FPAS_CNAE_ENABLED = True`
3. Reiniciar o backend

---

## Problema 3: Importação FPAS zerada

### Sintoma

A tabela FPAS estava com 0 registros no banco.

### Correção

Reimportação a partir do arquivo `imports/FPAS.txt` — 117 registros inseridos com sucesso.

---

## Resumo das Ações

| Ação | Resultado |
|------|-----------|
| Recriação tabela `cnae` com schema correto | 2.584 registros restaurados, coluna `id` + `dtinicio`/`dtfim` presentes |
| Importação FPAS de `imports/FPAS.txt` | 117 registros |
| Pausa do scheduler FPAS/CNAE | `SCHEDULER_FPAS_CNAE_ENABLED = False` |

## Arquivos Relevantes

| Arquivo | O que faz |
|---------|-----------|
| `scheduler_tabelas_fpas_cnae.py` | Scheduler mensal (pausado) |
| `imports/CNAE.txt` | Fonte de dados CNAE (2.584 linhas) |
| `imports/FPAS.txt` | Fonte de dados FPAS (117 linhas) |
| `imports/reimport_cnae.py` | ⚠️ Script que causou o problema (dropa tabela sem coluna `id`) |
| `models.py` (classe `Cnae`, linha 384) | Modelo SQLAlchemy correto |

## Atenção

O script `imports/reimport_cnae.py` **não deve ser executado novamente** sem correção — ele dropa a tabela e recria com schema incompatível (sem `id`, sem `dtinicio`, sem `dtfim`). Use os scripts de importação via ORM (`import_cnae.py`) ou importe diretamente via SQL respeitando o schema do modelo.
