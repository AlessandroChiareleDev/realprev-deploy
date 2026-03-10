# Relatório de Correção - Tabela CNAE (s2501.db)

**Data:** 10/03/2026  
**Banco:** `python-backend/s2501.db`  
**Tabela:** `cnae`  
**Total de registros na tabela:** 2.584  

---

## Problemas Identificados

### 1. Campo `cnae_org` com valores incorretos (962 registros)

O campo `cnae_org` deveria conter o código CNAE no formato oficial `XXXX-X/XX` (ex: `1922-5/01`), mas em 962 registros continha um ID sequencial numérico sem relação com o `codcnae`.

**Exemplo do problema:**

| codcnae | cnae_org (ANTES) | cnae_org (DEPOIS) |
|---------|------------------|-------------------|
| 1922501 | 8157 | 1922-5/01 |
| 2013401 | 41365 | 2013-4/01 |
| 2930103 | 376204 | 2930-1/03 |
| 4322303 | 884680 | 4322-3/03 |

### 2. Descrições com "específico" no lugar de "veículos" (21 registros)

A palavra "veículos" foi substituída erroneamente por "específico" em diversas descrições de atividades do setor automotivo, ferroviário e militar.

**CNAEs afetados:**

| codcnae | descr_ativ (ANTES) | descr_ativ (DEPOIS) |
|---------|-------------------|---------------------|
| 2930103 | ...para outros **específico** automotores... | ...para outros **veículos** automotores... |
| 2941700 | ...sistema motor de **específico** automotores | ...sistema motor de **veículos** automotores |
| 2942500 | ...transmissão de **específico** automotores | ...transmissão de **veículos** automotores |
| 2943300 | ...freios de **específico** automotores | ...freios de **veículos** automotores |
| 2944100 | ...suspensão de **específico** automotores | ...suspensão de **veículos** automotores |
| 2945000 | ...para **específico** automotores, exceto baterias | ...para **veículos** automotores, exceto baterias |
| 2949201 | ...estofados para **específico** automotores | ...estofados para **veículos** automotores |
| 2949299 | ...para **específico** automotores não especificadas... | ...para **veículos** automotores não especificadas... |
| 2950600 | ...motores para **específico** automotores | ...motores para **veículos** automotores |
| 3032600 | ...para **específico** ferroviários | ...para **veículos** ferroviários |
| 3050400 | Fabricação de **específico** militares de combate | Fabricação de **veículos** militares de combate |

### 3. Erro ortográfico "incândio" → "incêndio" (2 registros)

| codcnae | descr_ativ (ANTES) | descr_ativ (DEPOIS) |
|---------|-------------------|---------------------|
| 4322303 | Instalações de sistema de prevenção contra **incândio** | Instalações de sistema de prevenção contra **incêndio** |

---

## Correções Aplicadas

### FIX 1 — Recalcular `cnae_org` a partir de `codcnae`

```sql
UPDATE cnae 
SET cnae_org = SUBSTR(codcnae,1,4) || '-' || SUBSTR(codcnae,5,1) || '/' || SUBSTR(codcnae,6,2)
WHERE REPLACE(REPLACE(cnae_org, '-', ''), '/', '') != codcnae;
-- 962 registros atualizados
```

### FIX 2 — Substituir "específico" por "veículos"

```sql
UPDATE cnae 
SET descr_ativ = REPLACE(descr_ativ, 'específico automotores', 'veículos automotores')
WHERE descr_ativ LIKE '%específico automotores%';
-- 17 registros

UPDATE cnae 
SET descr_ativ = REPLACE(descr_ativ, 'específico ferroviários', 'veículos ferroviários')
WHERE descr_ativ LIKE '%específico ferroviários%';
-- 2 registros

UPDATE cnae 
SET descr_ativ = REPLACE(descr_ativ, 'específico militares', 'veículos militares')
WHERE descr_ativ LIKE '%específico militares%';
-- 2 registros
```

### FIX 3 — Corrigir ortografia "incândio" → "incêndio"

```sql
UPDATE cnae 
SET descr_ativ = REPLACE(descr_ativ, 'incândio', 'incêndio')
WHERE descr_ativ LIKE '%incândio%';
-- 2 registros
```

---

## Resumo

| Correção | Registros Atualizados |
|----------|----------------------|
| `cnae_org` recalculado (formato `XXXX-X/XX`) | 962 |
| "específico automotores" → "veículos automotores" | 17 |
| "específico ferroviários" → "veículos ferroviários" | 2 |
| "específico militares" → "veículos militares" | 2 |
| "incândio" → "incêndio" | 2 |
| **Total** | **985** |

---

## Verificação Pós-Correção

| Verificação | Resultado |
|-------------|-----------|
| Registros com `cnae_org` incorreto | **0** |
| Registros com "específico" incorreto | **0** |
| Registros com "incândio" | **0** |

> **Nota:** O CNAE `2869100` possui "uso industrial específico" na descrição, que é o texto oficial correto do IBGE e **não** foi alterado.
