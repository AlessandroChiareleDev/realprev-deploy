# Estudo Completo do Wizard S-2500 — Mapeamento Campo a Campo

**Data:** 2026-06-18  
**Branch:** `feature/s2500-sem-draft`  
**XSD:** `evtProcTrab v_S_01_03_00`

---

## Visão Geral do Wizard

| Step | Componente | Linhas | formData key | Descrição |
|------|-----------|--------|-------------|-----------|
| 1 | Step1EventInfo | 192 | `ideEvento` | Identificação do Evento |
| 2 | Step2EmployerInfo | 403 | `ideEmpregador` | Empregador + ideResp |
| 3 | Step3ProcessInfo | 522 | `infoProcesso` | Processo Trabalhista |
| 4 | Step4WorkerInfo | ~350 | `ideTrab` | Trabalhador (CPF, nome) |
| 5 | Step5ContractInfo | 2029 | `infoContr` | **CONTRATO** (o mais complexo) |
| 6 | Step6BaseTributos | 1344 | `infoContr.ideEstab` | Bases de Cálculo e Tributos |
| 7 | Step7Validation | 661 | - | Revisão + Salvamento |
| 8 | Step8XMLGeneration | 766 | `xmlGerado` | Geração XML + Download |

---

## Step 1 — ideEvento (Identificação do Evento)

### Campos

| Campo | Tipo | Obrigatório | Auto-preenchido? | Valores válidos | Valor teste sugerido |
|-------|------|-------------|-------------------|-----------------|---------------------|
| `indRetif` | select | **Sim** | Não | `1` = Original, `2` = Retificação | `1` |
| `nrRecibo` | text | Se indRetif=2 | Não | String 23-40 chars | (só se retificação) |
| `tpAmb` | select | **Sim** | Não | `1` = Produção, `2` = Produção Restrita | `2` |
| `procEmi` | select | **Sim** | Não | `1` = App empregador | `1` |
| `verProc` | text | **Sim** | Não | String 1-20 chars | `1.0` |

### Notas
- Nenhum campo é auto-preenchido neste step.
- `nrRecibo` só aparece quando `indRetif = 2`.
- Para testes, usar sempre `indRetif=1`, `tpAmb=2`, `procEmi=1`, `verProc=1.0`.

---

## Step 2 — ideEmpregador (Empregador)

### Campos Principais

| Campo | Tipo | Obrigatório | Auto-preenchido? | Valores válidos | Valor teste |
|-------|------|-------------|-------------------|-----------------|-------------|
| Empresa (select) | dropdown | **Sim** | Não (seleção manual) | Empresas do usuário | Selecionar empresa |
| `tpInsc` | select | **Sim** | **SIM** (da empresa selecionada) | `1` = CNPJ, `2` = CPF | `1` |
| `nrInsc` | text | **Sim** | **SIM** (da empresa selecionada) | 8, 11 ou 14 dígitos | CNPJ da empresa |

### Campos Condicionais — ideResp (responsável direto)

**Aparece quando:** `tpContr = 6` (TSVE) ou `tpContr = 8` (Resp. indireta) — definido no Step 5  
**Obrigatório quando:** `tpContr = 8`  
**Opcional quando:** `tpContr = 6`

| Campo | Tipo | Obrigatório | Valores | Valor teste |
|-------|------|-------------|---------|-------------|
| `ideResp.tpInsc` | select | Sim | `1` = CNPJ, `2` = CPF | `1` |
| `ideResp.nrInsc` | text | Sim | 11 ou 14 dígitos | CNPJ diferente do empregador |
| `ideResp.dtAdmRespDir` | date | Condicional | AAAA-MM-DD | `2020-01-15` |
| `ideResp.matRespDir` | text | Condicional | String 1-30 | (alternativo a dtAdmRespDir) |

### Auto-preenchimento
- **Ao selecionar empresa** → `tpInsc` e `nrInsc` preenchidos automaticamente.

---

## Step 3 — infoProcesso (Processo Trabalhista)

### Campos Principais

| Campo | Tipo | Obrigatório | Auto-preenchido? | Valores válidos | Valor teste |
|-------|------|-------------|-------------------|-----------------|-------------|
| `origem` | select | **Sim** | Não | `1` = Judicial, `2` = CCP/NINTER | `1` |
| `nrProcTrab` | text (mask) | **Sim** | Não | 20 dígitos (judicial), 15 dígitos (CCP) | Ex: `00012345620235020001` |
| `obsProcTrab` | textarea | Não | Não | até 999 chars | `Processo trabalhista de teste` |

### Campos Condicionais — infoProcJud (se origem=1)

| Campo | Tipo | Obrigatório | Auto-preenchido? | Valores válidos | Valor teste |
|-------|------|-------------|-------------------|-----------------|-------------|
| `dtSent` | date | **Sim** | **SIM via Datajud** | AAAA-MM-DD, ≤ hoje | `2025-06-15` |
| `ufVara` | select | **Sim** | **SIM via Datajud** | UF (2 chars) | `SP` |
| `codMunic` | autocomplete | **Sim** | **SIM via Datajud** | 7 dígitos IBGE | `3550308` (São Paulo) |
| `idVara` | text | **Sim** | **SIM via Datajud** | 1-4 dígitos (auto-pad) | `0001` |

### Campos Condicionais — infoCCP (se origem=2)

| Campo | Tipo | Obrigatório | Valores | Valor teste |
|-------|------|-------------|---------|-------------|
| `dtCCP` | date | **Sim** | AAAA-MM-DD | `2025-06-15` |
| `tpCCP` | select | **Sim** | `1` = CCP empresa, `2` = CCP sindicato, `3` = NINTER | `1` |
| `cnpjCCP` | text | Se tpCCP=2 ou 3 | 14 dígitos | CNPJ do sindicato |

### Auto-preenchimento
- **Botão Datajud/CNJ**: Preenche `ufVara`, `codMunic`, `idVara` automaticamente a partir do número do processo.

---

## Step 4 — ideTrab (Trabalhador)

### Campos

| Campo | Tipo | Obrigatório | Auto-preenchido? | Valores válidos | Valor teste |
|-------|------|-------------|-------------------|-----------------|-------------|
| Funcionário (select) | dropdown | Não | Não | Funcionários da empresa | Selecionar ou digitar CPF |
| `cpfTrab` | text (mask) | **Sim** | **SIM** (da seleção ou digitação) | 11 dígitos | CPF válido |
| `nmTrab` | text | Sim (se indContr=N) | **SIM** (SERPRO lookup) | String 2-70 | Nome do trabalhador |
| `dtNascto` | date | Sim (se indContr=N) | **SIM** (SERPRO lookup) | AAAA-MM-DD | `1990-05-20` |
| `ideSeqTrab` | number | Não | Não (default 1) | 1-999 | `1` |

### Auto-preenchimento
- **Selecionar funcionário** → Preenche `cpfTrab`, `nmTrab`, `dtNascto`
- **Botão SERPRO** → Consulta CPF e preenche `nmTrab` e `dtNascto`

---

## Step 5 — infoContr (Informações do Contrato) ⭐ MAIS COMPLEXO

### Estrutura de dados no formData:
```
formData.infoContr = {
  tpContr, indContr, codCateg, dtAdmOrig, matricula, dtInicio,
  indReint, indCateg, indNatAtiv, indMotDeslig,
  unicContr: [],         // se tpContr=9
  mudCategAtiv: [],      // se indCateg=S ou indNatAtiv=S
  infoCompl: {           // se indContr=N
    codCBO, natAtividade,
    remuneracao: [],
    infoVinc: {          // se tpContr≠6
      tpRegTrab, tpRegPrev, dtAdm, tmpParc,
      duracao: { tpContr, dtTerm, clauAssec, objDet },
      observacoes: [],
      sucessaoVinc: { tpInsc, nrInsc, matricAnt, dtAdm },
      infoDeslig: {
        dtDeslig, mtvDeslig/mtvDesligTSV, dtProjFimAPI,
        pensAlim, percAliment, vrAlim
      }
    },
    infoTerm: { dtTerm, mtvDesligTSV }  // se tpContr=6
  }
}
```

### SEÇÃO 1: Tipo de Contrato (Campos raiz de infoContr)

| Campo | Tipo | Obrigatório | Valores | Regras condicionais |
|-------|------|-------------|---------|---------------------|
| **`tpContr`** | select | **Sim** | 1-9 (ver tabela abaixo) | Determina quase tudo no Step 5 |
| **`indContr`** | select | **Sim** | `S`/`N` | S: contrato já no eSocial. N: preencher infoCompl |

**Regras de consistência tpContr × indContr:**
- tpContr `1,2,3,4` → indContr DEVE ser `S` (vínculo formalizado)
- tpContr `8` → indContr DEVE ser `N` (resp. indireta)
- tpContr `5,6,7,9` → ambos podem funcionar dependendo do caso

### Tabela de tpContr (9 tipos):

| Valor | Descrição | indContr | Matrícula? | Requer ideResp? |
|-------|-----------|----------|------------|-----------------|
| 1 | Vínculo sem alteração | obrig. S | Sim | Não |
| 2 | Alteração data admissão | obrig. S | Sim | Não |
| 3 | Alteração data deslig. | obrig. S | Sim | Não |
| 4 | Alteração ambas datas | obrig. S | Sim | Não |
| 5 | Reconhecimento vínculo | S ou N | Não se S | Não |
| 6 | TSVE sem vínculo | S ou N | Não | Opcional |
| 7 | Vínculo pré-eSocial | S ou N | Sempre | Não |
| 8 | Responsabilidade indireta | obrig. N | Não | **Obrigatório** |
| 9 | Unicidade contratual | S ou N | Sim | Não |

### SEÇÃO 2: Dados do Vínculo

| Campo | Tipo | Obrigatório | Condição de exibição | Valores | Valor teste |
|-------|------|-------------|---------------------|---------|-------------|
| `codCateg` | select | **Sim** (se indContr=N ou sem matrícula) | Sempre visível | Tabela 01 do eSocial (101-905) | `101` (Empregado Geral) |
| `dtAdmOrig` | date | **Sim** se tpContr=2,4 | Sempre visível | AAAA-MM-DD | `2020-01-15` |
| `matricula` | text | Obrig se indContr=S e tpContr≠5,6 | `showMatricula=true` | String 1-30 | `MAT001` |
| `dtInicio` | date | Se tpContr=6+indContr=N ou sem matrícula | Visível exceto tpContr=7 | AAAA-MM-DD | `2023-01-10` |

### SEÇÃO 3: Indicadores

| Campo | Tipo | Obrigatório | Condição de exibição | Valores | Valor teste |
|-------|------|-------------|---------------------|---------|-------------|
| `indReint` | select S/N | Sim (se tpContr≠6 e indContr=S) | tpContr≠6 e indContr=S | S/N | `N` |
| `indCateg` | select S/N | Não | Sempre | S/N (mudança categoria?) | `N` |
| `indNatAtiv` | select S/N | Não | Sempre | S/N (mudança natureza?) | `N` |
| `indMotDeslig` | select S/N | **Sim** | Sempre | S/N (deslig alterado?) | `S` |

### SEÇÃO 3.1: unicContr (se tpContr=9)

Lista de contratos a unificar. Mínimo 1 registro.

| Campo modal | Tipo | Obrigatório | Valores |
|------------|------|-------------|---------|
| `matUnic` | text | Sim | String 1-30 |
| `codCateg` | select | Sim | Tabela 01 |
| `dtInicio` | date | Sim | AAAA-MM-DD |

### SEÇÃO 3.2: mudCategAtiv (se indCateg=S ou indNatAtiv=S)

Lista de mudanças. Mínimo 1 registro.

| Campo modal | Tipo | Obrigatório | Valores |
|------------|------|-------------|---------|
| `codCateg` | select | Sim | Tabela 01 |
| `natAtividade` | select | Sim | 1=Urbano, 2=Rural |
| `dtMudCategAtiv` | date | Sim | AAAA-MM-DD |

### SEÇÃO 4: infoCompl (se indContr=N)

Grupo INTEIRO obrigatório quando contrato NÃO está no eSocial.

| Campo | Tipo | Obrigatório | Valores | Valor teste |
|-------|------|-------------|---------|-------------|
| `codCBO` | autocomplete | **Sim** (exceto categ 901,903,904) | 6 dígitos (cbo_esocial.json) | `411010` (Assistente Adm.) |
| `natAtividade` | select | **Sim** (para categ 1XX,2XX,3XX,731,734,738) | 1=Urbano, 2=Rural | `1` |

### SEÇÃO 4 sub: infoVinc (se tpContr≠6 e indContr=N)

| Campo | Tipo | Obrigatório | Valores | Valor teste |
|-------|------|-------------|---------|-------------|
| `tpRegTrab` | select | **Sim** | 1=CLT, 2=Estatutário | `1` |
| `tpRegPrev` | select | **Sim** | 1=RGPS, 2=RPPS, 3=Exterior | `1` |
| `dtAdm` | date | **Sim** | AAAA-MM-DD | `2020-01-15` |
| `tmpParc` | select | **Sim** (se CLT) | 0=Não, 1=25h, 2=30h, 3=26h | `0` |

### SEÇÃO 4 sub: duracao (dentro de infoVinc, se CLT)

| Campo | Tipo | Obrigatório | Condição | Valores | Valor teste |
|-------|------|-------------|----------|---------|-------------|
| `duracao.tpContr` | select | Sim | Sempre | 1=Indeterminado, 2=Prazo(dias), 3=Prazo(fato) | `1` |
| `duracao.dtTerm` | date | Se tpContr=2 | tpContr=2 | AAAA-MM-DD | `2025-12-31` |
| `duracao.clauAssec` | select S/N | Se tpContr=2 | tpContr=2 | S/N | `N` |
| `duracao.objDet` | text | **Sim** se tpContr=3 | tpContr=3 | String 1-255 | Descrição fato |

### SEÇÃO 4 sub: remuneracao[] (dentro de infoCompl, se indContr=N)

Lista de salários/reajustes. Modal para adicionar.

| Campo modal | Tipo | Obrigatório | Valores | Valor teste |
|------------|------|-------------|---------|-------------|
| `dtRemun` | date | **Sim** | AAAA-MM-DD | `2020-01-15` |
| `vrSalFx` | currency | **Sim** | Decimal | `2500.00` |
| `undSalFixo` | select | Sim | 1-7 (padrão 5=mês) | `5` |
| `dscSalVar` | text | Se undSalFixo=6,7 | String até 999 | (opcional) |

### SEÇÃO 5: infoDeslig (se indMotDeslig=S ou tpContr=3,4,7)

| Campo | Tipo | Obrigatório | Condição | Valores | Valor teste |
|-------|------|-------------|----------|---------|-------------|
| `dtDeslig` | date | **Sim** | Sempre | AAAA-MM-DD | `2025-05-30` |
| `mtvDeslig` | select | **Sim** (categ ≤300) | Categ não TSVE | Tabela 19 | `02` (sem justa causa) |
| `mtvDesligTSV` | select | **Sim** (categ 7XX/9XX) | Categ TSVE | Tabela 25 | `07` |
| `dtProjFimAPI` | date | Não | Sempre | AAAA-MM-DD | (opcional) |
| `pensAlim` | select | **Sim** (se CLT) | Sempre | 0-3 | `0` |
| `percAliment` | number | Se pensAlim=1,3 | pensAlim=1 ou 3 | 0-100 | `30.00` |
| `vrAlim` | currency | Se pensAlim=2,3 | pensAlim=2 ou 3 | Decimal | `1500.00` |

### SEÇÃO 6: Observações (se indContr=N, opcional, até 99)

Lista de observações, cada uma até 255 caracteres. Modal para adicionar.

### SEÇÃO 7: Sucessão de Vínculos (se indContr=N, opcional)

| Campo | Tipo | Obrigatório | Valores | Valor teste |
|-------|------|-------------|---------|-------------|
| `tpInsc` | select | Sim | 1=CNPJ, 2=CPF | `1` |
| `nrInsc` | text | Sim | 8-14 dígitos | CNPJ anterior |
| `matricAnt` | text | Se dtAdm ≥ 2024-04-22 | String 1-30 | `MAT_ANT001` |
| `dtAdm` | date | Sim | AAAA-MM-DD | `2018-06-01` |

### SEÇÃO 8: infoTerm (se tpContr=6 e indContr=N)

| Campo | Tipo | Obrigatório | Valores | Valor teste |
|-------|------|-------------|---------|-------------|
| `dtTerm` | date | **Sim** | AAAA-MM-DD | `2025-05-30` |
| `mtvDesligTSV` | select | **Sim** se codCateg=721 | Tabela 25 | `01` |

---

## Step 6 — ideEstab + infoVlr (Bases e Tributos)

### Dados no formData:
```
formData.infoContr.ideEstab = {
  tpInsc, nrInsc,
  infoVlr: {
    compIni, compFim, indReperc, indenSD, indenAbono,
    abono: [],
    idePeriodo: [
      {
        perRef,
        baseCalculo: { vrBcCpMensal, vrInss, vrBcCp13, vrInss13, infoAgNocivo: { grauExp } },
        infoFGTS: { vrBcFGTSProcTrab, vrBcFGTSSefip, vrBcFGTSDecAnt },
        baseMudCateg: { codCateg, vrBcCPrev },
        infoInterm: [{ dia, hrsTrab }]
      }
    ]
  }
}
```

### SEÇÃO 1: Identificação do Estabelecimento

| Campo | Tipo | Obrigatório | Auto-preenchido? | Valores | Valor teste |
|-------|------|-------------|------------------|---------|-------------|
| `tpInsc` | select | **Sim** | Não (default 1) | 1=CNPJ, 2=CPF | `1` |
| `nrInsc` | text | **Sim** | Não | 14 dígitos | CNPJ da empresa |

### SEÇÃO 2: Informações de Valores

| Campo | Tipo | Obrigatório | Valores | Valor teste |
|-------|------|-------------|---------|-------------|
| `compIni` | month (MM/AAAA) | **Sim** | AAAA-MM | `2024-01` |
| `compFim` | month (MM/AAAA) | **Sim** | AAAA-MM | `2024-03` |
| `indReperc` | select | **Sim** | 1-5 (ver abaixo) | `1` |
| `indenSD` | select S/N | Não | S/N | `N` |
| `indenAbono` | select S/N | Não | S/N | `N` |
| `abono[].anoBase` | text (se indenAbono=S) | Sim | Ano (4 dígitos) | `2024` |

**Valores de indReperc:**
| Valor | Descrição | Requer períodos? |
|-------|-----------|-----------------|
| 1 | Repercussão tributária/FGTS COM discriminação S-2501 | **SIM** |
| 2 | Sem repercussão tributária/FGTS | Não |
| 3 | Repercussão exclusiva IR - COM discriminação S-2501 | Não |
| 4 | Repercussão exclusiva IR - depósito judicial | Não |
| 5 | Repercussão tributária/FGTS - depósito judicial | **SIM** |

### SEÇÃO 3: Bases de Cálculo por Período (se indReperc=1 ou 5)

Períodos são auto-gerados entre `compIni` e `compFim` (máx 120 meses).

Para cada período (`perRef` formato AAAA-MM):

| Campo | Tipo | Obrigatório | Valores | Valor teste |
|-------|------|-------------|---------|-------------|
| `vrBcCpMensal` | currency | **Sim** | Decimal | `2500.00` |
| `vrInss` | currency | Não | Decimal | `275.00` |
| `vrBcCp13` | currency | Não | Decimal | `0.00` |
| `vrInss13` | currency | Não | Decimal | `0.00` |
| `grauExp` | select | Sim (categ 1XX,2XX,3XX,731,734,738) | 1-4 | `1` |

**FGTS (toggle, opcional):**

| Campo | Tipo | Valores | Valor teste |
|-------|------|---------|-------------|
| `vrBcFGTSProcTrab` | currency | Decimal | `2500.00` |
| `vrBcFGTSSefip` | currency | Decimal | `0.00` |
| `vrBcFGTSDecAnt` | currency | Decimal | `0.00` |

**baseMudCateg (se indCateg=S, toggle):**

| Campo | Tipo | Valores |
|-------|------|---------|
| `codCateg` | select | Categoria anterior |
| `vrBcCPrev` | currency | Valor da BC declarada em GFIP |

**infoInterm (se codCateg=111, toggle):**

| Campo | Tipo | Valores |
|-------|------|---------|
| `dia` | text (múltiplos, vírgula) | 0-31 |
| `hrsTrab` | text | HHMM (obrig se classTrib=22/MEI) |

### Funcionalidades de produtividade:
- **"Preencher 0,00"** — zera todos os campos do período atual
- **"Copiar do anterior"** — copia valores do mês anterior
- **"Replicar para todos"** — copia o período atual para todos os períodos

---

## Step 7 — Validação e Salvamento

### Validações executadas:
1. `ideEmpregador.nrInsc` — CNPJ/CPF obrigatório
2. `infoProcesso.nrProcTrab` — Número do processo obrigatório
3. `ideTrab.cpfTrab` — CPF do trabalhador obrigatório
4. `ideTrab.nmTrab` — Nome obrigatório
5. `infoContr.tpContr` — Tipo de contrato obrigatório
6. `infoContr.codCateg` — Categoria obrigatória

### Ação: "SALVAR NO REPOSITÓRIO"
- Cria processo via `POST /api/s2500/processos` (se novo)
- Salva via `POST /api/s2500/{id}/save-all` (tabelas normalizadas)
- **Não usa JSON blob** (migração feature/s2500-sem-draft)

---

## Step 8 — Geração XML S-2500

### Funcionalidades:
- **Gerar XML** — Monta XML completo conforme XSD
- **Download XML** — Arquivo `.xml`
- **Copiar** — Clipboard
- **Salvar Rascunho** — Via `POST /api/s2500/draft` (antigo blob, deprecated)
- **Limpar e Regenerar** — Deleta draft e limpa XML

### Estrutura XML gerada:
```xml
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00">
  <evtProcTrab Id="ID...">
    <ideEvento>...</ideEvento>
    <ideEmpregador>
      <ideResp>...</ideResp>    <!-- se tpContr=6,8 -->
    </ideEmpregador>
    <infoProcesso>
      <dadosCompl>
        <infoProcJud>...</infoProcJud>    <!-- se origem=1 -->
        <infoCCP>...</infoCCP>            <!-- se origem=2 -->
      </dadosCompl>
    </infoProcesso>
    <ideTrab>
      <infoContr>
        <infoCompl>...</infoCompl>        <!-- se indContr=N -->
        <mudCategAtiv>...</mudCategAtiv>   <!-- se indCateg=S -->
        <unicContr>...</unicContr>         <!-- se tpContr=9 -->
        <ideEstab>
          <infoVlr>
            <idePeriodo>...</idePeriodo>   <!-- se indReperc=1,5 -->
          </infoVlr>
        </ideEstab>
      </infoContr>
    </ideTrab>
  </evtProcTrab>
</eSocial>
```

---

## Cenários de Teste por tpContr

### Cenário A: tpContr=1 (Vínculo sem alteração) — SIMPLES
```
indContr=S, codCateg via matrícula, matrícula obrigatória
indReint=N, indCateg=N, indNatAtiv=N, indMotDeslig=S
→ Não precisa infoCompl
→ Precisa ideEstab + infoVlr
```

### Cenário B: tpContr=5 (Reconhecimento de vínculo) — MÉDIO
```
indContr=N, codCateg=101, sem matrícula  
→ Precisa infoCompl completo (CBO, natAtividade, remuneração, infoVinc, infoDeslig)
→ Precisa ideEstab + infoVlr
```

### Cenário C: tpContr=6 (TSVE) — MÉDIO
```
indContr=N, codCateg=721, dtInicio obrigatório
→ Precisa infoCompl (CBO, natAtividade)
→ NÃO precisa infoVinc (tpContr=6)
→ Pode ter infoTerm
→ ideResp opcional no Step 2
```

### Cenário D: tpContr=8 (Responsabilidade indireta) — ESPECIAL
```
indContr=N obrigatório
→ ideResp OBRIGATÓRIO no Step 2
→ Precisa infoCompl
→ infoDeslig OPCIONAL
```

### Cenário E: tpContr=9 (Unicidade contratual) — ESPECIAL
```
→ unicContr obrigatório (lista de contratos)
→ Precisa ideEstab + infoVlr
```

---

## Cenário de Teste RECOMENDADO (mais completo)

**tpContr=5 (Reconhecimento de vínculo)** — testa todos os sub-grupos:

| Step | Valores sugeridos |
|------|-------------------|
| 1 | indRetif=1, tpAmb=2, procEmi=1, verProc=1.0 |
| 2 | Selecionar empresa (auto-fill CNPJ) |
| 3 | origem=1, nrProcTrab=FORNECIDO_PELO_USUARIO, dtSent, ufVara, codMunic, idVara |
| 4 | Selecionar funcionário OU digitar CPF (auto-fill via SERPRO) |
| 5 | tpContr=5, indContr=N, codCateg=101, indReint=N, indCateg=N, indNatAtiv=N, indMotDeslig=S |
| 5-infoCompl | codCBO=411010, natAtividade=1, remuneração(2020-01-15, 2500.00, mês) |
| 5-infoVinc | tpRegTrab=1(CLT), tpRegPrev=1(RGPS), dtAdm=2020-01-15, tmpParc=0 |
| 5-duracao | tpContr=1(indeterminado) |
| 5-infoDeslig | dtDeslig=2025-05-30, mtvDeslig=02, pensAlim=0 |
| 6 | tpInsc=1, nrInsc=CNPJ, compIni=2024-01, compFim=2024-03, indReperc=1 |
| 6-per | vrBcCpMensal=2500, vrInss=275, grauExp=1 |
| 7 | Validar e Salvar |
| 8 | Gerar XML |

---

## Problemas Conhecidos / Potenciais

1. **Step 5 mistura `tpContr` de níveis diferentes**: O campo `duracao.tpContr` (1=indeterminado, 2=prazo) é DIFERENTE do `infoContr.tpContr` (1-9 tipos de contrato). O código trata corretamente via nesting (`duracao.tpContr` vs `data.tpContr`).

2. **Step 7 `getTpContrLabel` tem mapeamento inconsistente**: Os labels de tpContr=1,2,3 no Step 7 não batem com as definições reais do XSD. Ex: tpContr=2 é mapeado como "Trabalhador sem vínculo (TSVE)" mas na verdade é "Alteração data admissão".

3. **Step 8 tem `saveDraft` que usa blob antigo** (`POST /api/s2500/draft`): Esse endpoint foi deprecated na feature `s2500-sem-draft`, mas Step 8 ainda tem botão "Salvar Rascunho" que o chama.

4. **infoDeslig condição no Step 5**: `showDesligamento` é ativado por `indMotDeslig=S` OU `tpContr=3,4,7`. Mas o XSD diz que infoDeslig é obrigatório quando `tpContr ≠ 8` (dentro de infoVinc). A lógica de exibição pode não cobrir todos os casos.

5. **Observações no XML**: O Step 8 trata `observacoes` como string simples (`vinc.observacoes typeof string`), mas o Step 5 armazena como array de objetos `[{ observacao, id }]`. Pode haver incompatibilidade na geração do XML.

6. **codCateg condicional no XML**: A linha que emite `<codCateg>` no XML verifica `(indContr=N || !matricula) && codCateg`, mas `codCateg` é exibido SEMPRE no Step 5 (não só quando indContr=N).

---

## Resumo de Auto-preenchimento por Step

| Step | Campo | Origem do auto-fill |
|------|-------|---------------------|
| 2 | tpInsc, nrInsc | Seleção de empresa |
| 3 | ufVara, codMunic, idVara | Botão Datajud/CNJ |
| 4 | cpfTrab, nmTrab, dtNascto | Seleção de funcionário |
| 4 | nmTrab, dtNascto | Botão SERPRO (CPF lookup) |
| 5 | Nenhum | Nada auto-preenchido |
| 6 | idePeriodo[] | Auto-gerado de compIni/compFim quando indReperc=1,5 |
