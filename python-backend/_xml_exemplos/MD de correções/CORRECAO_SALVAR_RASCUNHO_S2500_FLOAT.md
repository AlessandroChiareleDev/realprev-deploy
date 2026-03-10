# Correção: Erro ao Salvar Rascunho S-2500 — Conversão String Vazia para Float

**Data:** 09/03/2026  
**Arquivo afetado:** `python-backend/main.py`  
**Severidade:** Bloqueante (impedia salvamento do rascunho)

---

## Erro Reportado

```
❌ Erro: (builtins.ValueError) could not convert string to float: ''
[SQL: INSERT INTO s2500_ide_periodo (...) VALUES (?, ?, ?, ...)]
```

**Parâmetros com problema:**
- `vrBcFGTSSefip`: `''` (string vazia)
- `vrBcFGTSDecAnt`: `''` (string vazia)

## Causa Raiz

O frontend (Step6BaseTributos.js) inicializa os campos de FGTS com string vazia:

```javascript
infoFGTS: { vrBcFGTSProcTrab: '', vrBcFGTSSefip: '', vrBcFGTSDecAnt: '' }
```

No backend, os campos `vrBcFGTSSefip`, `vrBcFGTSDecAnt` e `vrBcCPrev` usavam o padrão:

```python
vrBcFGTSSefip=info_fgts.get("vrBcFGTSSefip") if info_fgts else None,
```

Esse padrão **verifica se o dicionário `info_fgts` existe**, mas **não verifica se o valor é string vazia**. Como `info_fgts` existe (é um dict com chaves), a condição `if info_fgts` é `True`, e o valor `''` é passado direto para a coluna `Float` do SQLAlchemy — causando o `ValueError`.

Outros campos como `vrBcCpMensal` já usavam o padrão seguro `or None`, que converte `''` → `None`.

## Correção Aplicada

Substituição do padrão em **2 locais** no `main.py`:

| Local | Função | Linhas aprox. |
|-------|--------|---------------|
| 1 | Sync de tabelas normalizadas (salvar completo) | ~3928-3931 |
| 2 | Salvamento granular de períodos (salvar step) | ~4457-4460 |

### Antes (código com bug)

```python
vrBcFGTSProcTrab=info_fgts.get("vrBcFGTSProcTrab") if info_fgts else None,
vrBcFGTSSefip=info_fgts.get("vrBcFGTSSefip") if info_fgts else None,
vrBcFGTSDecAnt=info_fgts.get("vrBcFGTSDecAnt") if info_fgts else None,
vrBcCPrev=base_mud.get("vrBcCPrev") if base_mud else None,
```

### Depois (correção)

```python
vrBcFGTSProcTrab=info_fgts.get("vrBcFGTSProcTrab") or None,
vrBcFGTSSefip=info_fgts.get("vrBcFGTSSefip") or None,
vrBcFGTSDecAnt=info_fgts.get("vrBcFGTSDecAnt") or None,
vrBcCPrev=base_mud.get("vrBcCPrev") or None,
```

## Por que `or None` funciona

| Valor recebido | `x if dict else None` | `x or None` |
|----------------|----------------------|-------------|
| `"170.48"` | `"170.48"` ✅ | `"170.48"` ✅ |
| `""` (vazia) | `""` ❌ **ValueError** | `None` ✅ |
| `None` | `None` ✅ | `None` ✅ |
| `0` | `0` ✅ | `None` ⚠️ |
| `"0.00"` | `"0.00"` ✅ | `"0.00"` ✅ |

> **Nota:** `0` numérico vira `None`, mas neste contexto os valores vêm como strings do JSON (`"0.00"`), então não há impacto.

## Modelo de Dados (referência)

```python
# models.py — S2500IdePeriodo
vrBcFGTSProcTrab = Column(Float, nullable=True)
vrBcFGTSSefip = Column(Float, nullable=True)
vrBcFGTSDecAnt = Column(Float, nullable=True)
vrBcCPrev = Column(Float, nullable=True)
```

Todas as colunas são `Float, nullable=True` — portanto `None` é o valor correto quando o campo está vazio.

## Verificação

- Backend reiniciado com sucesso após a correção
- Nenhuma outra ocorrência do padrão `if info_fgts else None` restante no código
