# Plano de Implementação — Correção compIni / Regras 1762-1763

**Data**: 09/03/2026  
**Baseado em**: RELATORIO_CORRECAO_COMPINI_REGRA1762.md

---

## Diagnóstico (estado atual vs relatório)

| Item | Relatório diz | Estado atual | Ação necessária |
|------|---------------|--------------|-----------------|
| handleInfoVlrChange hoisting | Estava após useEffect | Já está na linha 314, **DEPOIS** de todos os useEffects que o usam (linha 248-310) — **NÃO** há erro de hoisting | **Nenhuma** (já está correto) |
| Auto-preenchimento compIni | Existia lógica errada usando dtAdmOrig | **NÃO EXISTE** lógica de auto-fill de compIni no Step6 | **Criar** useEffect de auto-preenchimento |
| Backend validação tpContr [2,4,5] | Era bloqueante (append em avisos_comp_ini → HTTPException 422) | Ainda **BLOQUEANTE** (linha 5016: `avisos_comp_ini.append(...)`) | **Mudar** para `logging.warning()` |
| Banco compIni draft_id=12 | Mudar 2016-05 → 2015-06 | Precisa verificar | **Atualizar** se necessário |

---

## Tarefas

### T1 — Frontend: Auto-preenchimento do compIni no Step6BaseTributos.js
**Arquivo**: `frontend/src/components/wizard/Step6BaseTributos.js`  
**O quê**: Criar um `useEffect` que auto-preenche `compIni` baseado no tipo de contrato:
- **tpContr 6** (TSVE): usar `dtInicio`
- **tpContr 2, 4, 5**: usar `dtAdm` (do infoVinc — equivale ao S-2200)
- **Outros** (1, 3, 7, 8, 9): usar `dtAdmOrig` (fallback para `dtAdm`)

**Dados acessíveis no Step6** (via `formData.infoContr`):
- `formData.infoContr.tpContr` → tipo do contrato
- `formData.infoContr.dtInicio` → data início TSVE
- `formData.infoContr.dtAdmOrig` → data admissão original (S-2500)
- `formData.infoContr.infoCompl.infoVinc.dtAdm` → data admissão (= S-2200)

**Lógica**:
```js
useEffect(() => {
  if (infoVlr.compIni) return; // Não sobrescrever se já preenchido

  const tpContr = infoContr.tpContr || '';
  let dtRef = null;

  if (tpContr === '6') {
    dtRef = infoContr.dtInicio;
  } else if (['2', '4', '5'].includes(tpContr)) {
    dtRef = infoContr.infoCompl?.infoVinc?.dtAdm;
  } else {
    dtRef = infoContr.dtAdmOrig || infoContr.infoCompl?.infoVinc?.dtAdm;
  }

  if (dtRef) {
    const compIni = formatDateToYYYYMM(dtRef);
    handleInfoVlrChange('compIni', compIni);
  }
}, [infoContr.tpContr, infoContr.dtInicio, infoContr.dtAdmOrig, infoContr.infoCompl?.infoVinc?.dtAdm]);
```

**Posição**: Após a declaração do `handleInfoVlrChange` (linha ~325), antes dos handlers de período.

**Risco**: Baixo — só auto-preenche se `compIni` estiver vazio.

---

### T2 — Backend: Mudar validação de bloqueante para warning
**Arquivo**: `python-backend/main.py`  
**Linha**: ~5014-5019

**De** (bloqueante):
```python
elif tp_contr in ["2", "4", "5"]:
    if comp_ano != ref_ano or comp_mes != ref_mes:
        avisos_comp_ini.append(...)
```

**Para** (apenas warning no log):
```python
elif tp_contr in ["2", "4", "5"]:
    # compIni deve ser IGUAL ao mês/ano da admissão do S-2200 (RET)
    # Como dtAdmOrig(S-2500) pode diferir de dtAdm(S-2200), apenas logamos aviso
    if comp_ano != ref_ano or comp_mes != ref_mes:
        logging.warning(
            f"Contrato tpContr={tp_contr}: compIni ({comp_ini_str}) difere do mês/ano da "
            f"{dt_ref_label}. O eSocial valida contra dtAdm do S-2200 no RET (regra 1763)."
        )
```

**Motivo**: O backend não tem acesso à dtAdm do S-2200 (RET). Bloquear localmente gera falso-positivo. O eSocial fará a validação real no envio.

**Risco**: Baixo — a validação do eSocial continua funcionando normalmente.

---

### T3 — Banco de Dados: Atualizar compIni do draft 12
**Arquivo**: `python-backend/s2501.db`

**SQL**:
```sql
UPDATE s2500_ide_estab
SET compIni = '2015-06'
WHERE info_contr_id IN (SELECT id FROM s2500_info_contr WHERE draft_id = 12);
```

**Verificação prévia**: Consultar valor atual antes de alterar.

**Risco**: Nenhum — afeta apenas 1 registro específico (draft_id=12).

---

### T4 — Testes
1. **Frontend build**: `npm run build` deve passar sem erros
2. **Backend import**: `from main import app` deve funcionar
3. **Backend start**: main.py deve subir na porta 8001
4. **Verificar draft 12**: Confirmar compIni = 2015-06 no banco

---

## Ordem de Execução

1. T2 (backend — 1 edição simples)
2. T3 (banco — 1 UPDATE SQL)
3. T1 (frontend — criar useEffect)
4. T4 (testes de validação)

---

## Resumo de Impacto

| Componente | Risco | Arquivos alterados |
|------------|-------|--------------------|
| Frontend Step6 | Baixo | Step6BaseTributos.js |
| Backend main.py | Baixo | main.py (1 bloco ~5014-5019) |
| Banco s2501.db | Nenhum | 1 registro, draft_id=12 |
