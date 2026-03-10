# Relatório de Correção - Aba Funcionários (Lista de Funcionários)

**Data:** 10/03/2026  
**Status:** ✅ Validado e funcionando em produção local  
**Página:** `/employees/company/{id}` — Aba Funcionários → Lista de Funcionários  
**Arquivos alterados:**
- `python-backend/main.py` (linha ~997)
- `frontend/src/components/Employees.js` (coluna Data Nasc.)
- `frontend/src/components/Employees.css` (centralização botão S-2500)
- `python-backend/s2501.db` (3 registros corrigidos via SQL)

---

## Problemas Identificados e Correções

### 1. Coluna "Nome" não salvava o nome do funcionário

**Causa raiz:** O endpoint de salvamento do S-2501 (`POST /api/s2501/save`) na linha ~997 do `main.py` sobrescrevia **incondicionalmente** o campo `observacao` (que armazena o nome) do trabalhador (`IdeTrab`):

```python
# ANTES (bug) — sobrescrevia o nome mesmo quando vazio
db_ide_trab.observacao = data.ideTrab.observacao
```

Quando o usuário salvava um processo S-2501 e o campo `observacao` vinha vazio no payload, o nome previamente cadastrado era apagado.

**Correção aplicada em** `python-backend/main.py`:

```python
# DEPOIS — preserva o nome se o novo valor estiver vazio
if data.ideTrab.observacao:
    db_ide_trab.observacao = data.ideTrab.observacao
```

**Dados corrigidos no banco:** Também foram atualizados 3 registros de funcionários que tinham nome vazio, populando a partir do cache SERPRO existente:

```sql
UPDATE ide_trabs SET observacao = (
    SELECT json_extract(sc.data, '$.nome')
    FROM serpro_cache_cpf sc
    WHERE sc.cpf = ide_trabs.cpfTrab
)
WHERE (observacao IS NULL OR observacao = '')
AND cpfTrab IN (SELECT cpf FROM serpro_cache_cpf);
-- 3 registros atualizados
```

| id | CPF | Nome (ANTES) | Nome (DEPOIS) |
|----|-----|-------------|---------------|
| 1 | 17610623873 | *(vazio)* | Populado do SERPRO |
| 2 | 89259378249 | *(vazio)* | Populado do SERPRO |
| 5 | 11634750845 | *(vazio)* | DOMINGOS RIBEIRO DE SOUSA |

---

### 2. Coluna "Data Nasc." exibia formato ISO (YYYY-MM-DD)

**Problema:** A data de nascimento era exibida no formato ISO `1967-07-08` em vez do formato brasileiro `08/07/1967`.

**Correção aplicada em** `frontend/src/components/Employees.js`:

```jsx
// ANTES — exibia formato ISO
<td>{emp.data_nascimento || '-'}</td>

// DEPOIS — converte para formato BR (DD/MM/YYYY)
<td>{emp.data_nascimento ? emp.data_nascimento.split('-').reverse().join('/') : '-'}</td>
```

| Exemplo ANTES | Exemplo DEPOIS |
|--------------|----------------|
| 1967-07-08 | 08/07/1967 |
| 1986-03-12 | 12/03/1986 |

---

### 3. Coluna "Processos" — Botão S-2500 não centralizado

**Problema:** O botão `📝 S-2500` na coluna Processos não estava centralizado na célula da tabela.

**Correção aplicada em** `frontend/src/components/Employees.css`:

```css
/* ANTES */
.emp-process-btns {
  display: flex;
  gap: 6px;
}

/* DEPOIS — adicionado justify-content: center */
.emp-process-btns {
  display: flex;
  justify-content: center;
  gap: 6px;
}
```

---

## Resumo das Alterações

| Arquivo | Alteração | Tipo |
|---------|-----------|------|
| `python-backend/main.py` | Preservar nome ao salvar S-2501 | Bug fix (backend) |
| `frontend/src/components/Employees.js` | Data nascimento formato DD/MM/YYYY | Bug fix (frontend) |
| `frontend/src/components/Employees.css` | Centralizar botão S-2500 | UI fix (CSS) |
| `python-backend/s2501.db` | 3 nomes populados do cache SERPRO | Dados |

---

## Como Testar

1. Acessar `http://localhost:3001/employees/company/14`
2. **Nome:** Verificar que o nome "DOMINGOS RIBEIRO DE SOUSA" aparece na coluna Nome
3. **Data Nasc.:** Verificar que a data exibe `08/07/1967` (formato BR)
4. **Processos:** Verificar que o botão `📝 S-2500` está centralizado na coluna
5. **Persistência:** Editar um funcionário, salvar, e depois salvar um processo S-2501 — o nome do funcionário deve ser preservado

## Observações Importantes

- O campo `nome` no frontend é mapeado para a coluna `observacao` na tabela `ide_trabs` do banco. Essa correspondência existe em dois pontos:
  - **GET** `/api/employees` → `"nome": e.observacao or ''`
  - **POST/PUT** `/api/employees` → `observacao=employee.get('nome', '')`
- O endpoint S-2501 (`POST /s2501`) compartilha a mesma tabela `ide_trabs` via CPF. A correção garante que ele **não** sobrescreva o nome ao salvar dados do trabalhador quando o campo `observacao` vier vazio.
- Após reiniciar o backend (`py main.py`), fazer **Ctrl+Shift+R** no navegador para garantir que o frontend recarregue sem cache.
