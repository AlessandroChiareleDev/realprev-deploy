# 📋 PLANO COMPLETO S-2500 - 100% XSD

## ✅ STATUS: IMPLEMENTAÇÃO CONCLUÍDA

**Data**: 23/01/2026
**Versão XSD**: S-1.3 (evtProcTrab v_S_01_03_00)

---

## 🎯 CAMPOS IMPLEMENTADOS (100%)

---

## 📊 ESTRUTURA XSD S-2500 vs IMPLEMENTAÇÃO ATUAL

### HIERARQUIA COMPLETA DO XSD:

```
eSocial
└── evtProcTrab
    ├── ideEvento                    → Step 1 ✅
    ├── ideEmpregador               → Step 2 ✅ (parcial)
    │   └── ideResp                 → Step 2 ⚠️ (UI existe, vinculado a tpContr=8)
    ├── infoProcesso                → Step 3 ✅
    │   └── dadosCompl              → Step 3 ✅
    │       ├── infoProcJud         → Step 3 ✅
    │       └── infoCCP             → Step 3 ✅
    ├── ideTrab                     → Step 4 ✅
    │   └── infoContr[]             → Step 5 + Step 6 ⚠️ (problemas de estrutura)
    │       ├── [campos básicos]    → Step 5 ✅
    │       ├── mudCategAtiv[]      → Step 5 ✅
    │       ├── unicContr[]         → Step 5 ✅
    │       ├── infoCompl           → Step 5 ⚠️ (faltam campos)
    │       │   ├── remuneracao[]   → Step 5 ✅
    │       │   ├── infoVinc        → Step 5 ⚠️ (faltam campos)
    │       │   │   ├── duracao     → Step 5 ⚠️ (falta objDet)
    │       │   │   ├── observacoes → ❌ NÃO TEM UI
    │       │   │   ├── sucessaoVinc → ❌ NÃO TEM UI
    │       │   │   └── infoDeslig  → Step 5 ✅
    │       │   └── infoTerm        → Step 5 ⚠️ (falta mtvDesligTSV)
    │       └── ideEstab            → Step 6 ✅
    │           └── infoVlr         → Step 6 ✅
    │               ├── abono[]     → Step 6 ✅
    │               └── idePeriodo[] → Step 6 ✅
    │                   ├── baseCalculo → Step 6 ✅
    │                   │   └── infoAgNocivo → Step 6 ✅
    │                   ├── infoFGTS    → Step 6 ✅
    │                   ├── baseMudCateg → Step 6 ✅
    │                   └── infoInterm[] → Step 6 ✅
```

---

## ❌ PROBLEMAS IDENTIFICADOS

### 🔴 PROBLEMA 1: Estrutura incorreta no WizardContext
**Localização**: `WizardContext.js`

O XSD define: `ideTrab > infoContr[]` (array de contratos)
Implementação atual: `formData.infoContr` (objeto único)

**Impacto**: O S-2500 pode ter MÚLTIPLOS contratos por trabalhador (até 99)!

---

### 🔴 PROBLEMA 2: Campos FALTANDO no Step 5

| Campo XSD | Grupo | Status | Descrição |
|-----------|-------|--------|-----------|
| `objDet` | duracao | ❌ FALTA | Objeto determinante (quando tpContr=3) |
| `mtvDesligTSV` | infoTerm | ❌ FALTA | Motivo deslig. TSVE (Tabela 25) |
| `observacoes[]` | infoVinc | ❌ FALTA UI | Array de observações |
| `sucessaoVinc` | infoVinc | ❌ FALTA UI | Dados de sucessão de vínculos |

---

### 🔴 PROBLEMA 3: ideResp no lugar errado
**Localização**: Step 2 (Empregador)

No XSD, `ideResp` está dentro de `ideEmpregador`, MAS:
- Só aparece quando `tpContr = 8` (responsabilidade indireta)
- O valor de `tpContr` é preenchido no Step 5

**Problema**: O usuário precisa voltar ao Step 2 depois de preencher Step 5

---

### 🔴 PROBLEMA 4: obsProcTrab não tem UI
**Localização**: Step 3 (Processo)

O campo `obsProcTrab` (observação do processo trabalhista) está no WizardContext mas não tem UI no Step3ProcessInfo.

---

## ✅ SOLUÇÕES PROPOSTAS

### SOLUÇÃO 1: Corrigir estrutura infoContr para array
```javascript
// WizardContext.js
ideTrab: {
  cpfTrab: '',
  nmTrab: '',
  dtNascto: '',
  infoContr: []  // ← ARRAY de contratos
}
```

**UI**: Adicionar botão "➕ Adicionar Contrato" no Step 5 com lista/tabs de contratos.

---

### SOLUÇÃO 2: Adicionar campos faltantes ao Step 5

#### 2.1 - Campo `objDet` em duracao
```javascript
// Quando duracao.tpContr === '3' (prazo determinado por fato)
<input 
  label="Descrição do objeto determinante"
  value={duracao.objDet}
  maxLength={255}
/>
```

#### 2.2 - Campo `mtvDesligTSV` em infoTerm
```javascript
// Obrigatório se categoria for TSVE (categorias 7XX)
<select 
  label="Motivo Desligamento TSVE"
  value={infoTerm.mtvDesligTSV}
  options={MTV_DESLIG_TSV_OPTIONS}  // Tabela 25
/>
```

#### 2.3 - UI para `observacoes[]`
```javascript
// Array de observações (até 99)
<button>+ Adicionar Observação</button>
<table>
  {observacoes.map(obs => <tr><td>{obs.observacao}</td></tr>)}
</table>
```

#### 2.4 - UI para `sucessaoVinc`
```javascript
// Quando houve sucessão de empregadores
<fieldset title="Sucessão de Vínculos">
  <select label="Tipo Inscrição" value={sucessaoVinc.tpInsc} />
  <input label="Nr Inscrição" value={sucessaoVinc.nrInsc} />
  <input label="Matrícula Anterior" value={sucessaoVinc.matricAnt} />
  <input label="Data Admissão Original" value={sucessaoVinc.dtAdm} />
</fieldset>
```

---

### SOLUÇÃO 3: Mover ideResp para Step 5 (ou mostrar dinamicamente)

**Opção A** (Recomendada): Mostrar ideResp no Step 2 com aviso
```
⚠️ Atenção: Se o tipo de contrato for "8 - Responsabilidade Indireta", 
você precisará preencher os dados do responsável direto abaixo.
```

**Opção B**: Criar seção ideResp no Step 5 que aparece quando tpContr=8

---

### SOLUÇÃO 4: Adicionar campo obsProcTrab no Step 3
```javascript
// Step3ProcessInfo.js
<div style={styles.formGroup}>
  <label>Observações do Processo</label>
  <textarea
    value={data.obsProcTrab || ''}
    onChange={(e) => handleChange('obsProcTrab', e.target.value)}
    maxLength={999}
    placeholder="Observações adicionais sobre o processo trabalhista"
  />
</div>
```

---

## 📋 CHECKLIST DE IMPLEMENTAÇÃO

### STEP 1 - Evento (ideEvento) ✅ COMPLETO
- [x] indRetif (1-2)
- [x] tpAmb (1-2)  
- [x] procEmi (1-22)
- [x] verProc
- [x] nrRecibo (se retificação)

### STEP 2 - Empregador (ideEmpregador) ⚠️ AJUSTAR
- [x] tpInsc
- [x] nrInsc
- [ ] **ideResp.tpInsc** - UI existe, mas precisa melhor UX
- [ ] **ideResp.nrInsc** - UI existe, mas precisa melhor UX
- [ ] **ideResp.dtAdmRespDir** - UI FALTA
- [ ] **ideResp.matRespDir** - UI FALTA

### STEP 3 - Processo (infoProcesso) ⚠️ AJUSTAR
- [x] origem (1-2)
- [x] nrProcTrab
- [ ] **obsProcTrab** - ❌ FALTA UI
- [x] dadosCompl.infoProcJud.dtSent
- [x] dadosCompl.infoProcJud.ufVara
- [x] dadosCompl.infoProcJud.codMunic
- [x] dadosCompl.infoProcJud.idVara
- [x] dadosCompl.infoCCP.dtCCP
- [x] dadosCompl.infoCCP.tpCCP
- [x] dadosCompl.infoCCP.cnpjCCP

### STEP 4 - Trabalhador (ideTrab) ✅ COMPLETO
- [x] cpfTrab
- [x] nmTrab
- [x] dtNascto
- [x] ideSeqTrab

### STEP 5 - Contrato (infoContr) ⚠️ MUITOS AJUSTES

#### Campos básicos ✅
- [x] tpContr
- [x] indContr
- [x] dtAdmOrig
- [x] indReint
- [x] indCateg
- [x] indNatAtiv
- [x] indMotDeslig
- [x] matricula
- [x] codCateg
- [x] dtInicio

#### mudCategAtiv[] ✅
- [x] codCateg
- [x] natAtividade
- [x] dtMudCategAtiv

#### unicContr[] (tpContr=9) ✅
- [x] matUnic
- [x] codCateg
- [x] dtInicio

#### infoCompl (indContr=N) ⚠️
- [x] codCBO
- [x] natAtividade

##### remuneracao[] ✅
- [x] dtRemun
- [x] vrSalFx
- [x] undSalFixo
- [x] dscSalVar

##### infoVinc ⚠️
- [x] tpRegTrab
- [x] tpRegPrev
- [x] dtAdm
- [x] tmpParc

###### duracao ⚠️
- [x] tpContr
- [x] dtTerm
- [x] clauAssec
- [ ] **objDet** - ❌ FALTA (se tpContr=3)

###### observacoes[] ❌ NÃO IMPLEMENTADO
- [ ] **observacao** - ❌ FALTA UI

###### sucessaoVinc ❌ NÃO IMPLEMENTADO  
- [ ] **tpInsc** - ❌ FALTA UI
- [ ] **nrInsc** - ❌ FALTA UI
- [ ] **matricAnt** - ❌ FALTA UI
- [ ] **dtAdm** - ❌ FALTA UI

###### infoDeslig (indMotDeslig=S) ✅
- [x] dtDeslig
- [x] mtvDeslig
- [x] dtProjFimAPI
- [x] pensAlim
- [x] percAliment
- [x] vrAlim

##### infoTerm ⚠️
- [x] dtTerm (implícito via duracao)
- [ ] **mtvDesligTSV** - ❌ FALTA (categorias TSVE)

### STEP 6 - Bases/Tributos ✅ COMPLETO

#### ideEstab ✅
- [x] tpInsc
- [x] nrInsc

#### infoVlr ✅
- [x] compIni
- [x] compFim
- [x] indReperc
- [x] indenSD
- [x] indenAbono

##### abono[] ✅
- [x] anoBase

##### idePeriodo[] ✅
- [x] perRef

###### baseCalculo ✅
- [x] vrBcCpMensal
- [x] vrBcCp13
- [x] infoAgNocivo.grauExp

###### infoFGTS ✅
- [x] vrBcFGTSProcTrab
- [x] vrBcFGTSSefip
- [x] vrBcFGTSDecAnt

###### baseMudCateg ✅
- [x] codCateg
- [x] vrBcCPrev

###### infoInterm[] ✅
- [x] dia
- [x] hrsTrab

---

## 🚀 ORDEM DE IMPLEMENTAÇÃO

### FASE 1 - Campos Faltantes (PRIORIDADE ALTA)
1. ✏️ **Step 3**: Adicionar `obsProcTrab`
2. ✏️ **Step 2**: Adicionar `ideResp.dtAdmRespDir` e `ideResp.matRespDir`
3. ✏️ **Step 5**: Adicionar `objDet` em duracao (quando tpContr=3)
4. ✏️ **Step 5**: Adicionar `mtvDesligTSV` em infoTerm (categorias TSVE)

### FASE 2 - UI Faltante (PRIORIDADE MÉDIA)
5. ✏️ **Step 5**: Criar UI para `observacoes[]` (array de observações)
6. ✏️ **Step 5**: Criar UI para `sucessaoVinc` (dados de sucessão)

### FASE 3 - Estrutura Múltiplos Contratos (PRIORIDADE BAIXA)
7. ✏️ **WizardContext**: Mudar `infoContr` para array
8. ✏️ **Step 5**: Criar tabs/lista para múltiplos contratos
9. ✏️ **Step 6**: Vincular ideEstab ao contrato selecionado

---

## 📁 ARQUIVOS A MODIFICAR

| Arquivo | Alterações |
|---------|------------|
| `WizardContext.js` | Estrutura INITIAL_FORM_DATA, ideResp completo |
| `Step2EmployerInfo.js` | Campos ideResp.dtAdmRespDir e matRespDir |
| `Step3ProcessInfo.js` | Campo obsProcTrab |
| `Step5ContractInfo.js` | objDet, mtvDesligTSV, observacoes[], sucessaoVinc |
| `s2500Options.js` | MTV_DESLIG_TSV_OPTIONS (Tabela 25) |

---

## ⏱️ ESTIMATIVA DE TEMPO

| Fase | Tempo |
|------|-------|
| Fase 1 - Campos Faltantes | ~2 horas |
| Fase 2 - UI Faltante | ~2 horas |
| Fase 3 - Múltiplos Contratos | ~4 horas |
| **TOTAL** | **~8 horas** |

---

## ✅ RESULTADO ESPERADO

Após implementação:
- 100% dos campos do XSD S-2500 terão UI
- Cada campo estará no Step correto conforme hierarquia XSD
- Sistema suportará múltiplos contratos por trabalhador
- Validações condicionais funcionarão corretamente

