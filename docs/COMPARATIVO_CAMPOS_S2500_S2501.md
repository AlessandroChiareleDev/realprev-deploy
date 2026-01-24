# 🔄 COMPARATIVO DE CAMPOS S-2500 vs S-2501

> **Análise de campos idênticos, similares e exclusivos**
> Sistema eSocial - Janeiro 2026

---

## 📊 RESUMO EXECUTIVO

| Categoria | Quantidade | % Total |
|-----------|------------|---------|
| ✅ **EXATAMENTE IGUAIS** | 18 campos | ~25% |
| 🔶 **POSSIVELMENTE IGUAIS** (similares) | 12 campos | ~17% |
| 🔵 **EXCLUSIVOS S-2500** | ~40 campos | ~55% |
| 🟣 **EXCLUSIVOS S-2501** | ~45 campos | ~60% |

---

## ✅ CAMPOS EXATAMENTE IGUAIS (18 campos)

Campos com **mesmo nome e mesma finalidade** nos dois eventos:

| Campo | S-2500 | S-2501 | Tipo | Descrição |
|-------|--------|--------|------|-----------|
| `tpInsc` / `tplnsc` | ideEmpregador.tpInsc | ideEmpregador.tplnsc | Select | Tipo inscrição (1=CNPJ, 2=CPF) |
| `nrInsc` / `nrinsc` | ideEmpregador.nrInsc | ideEmpregador.nrinsc | Input | Número inscrição empregador |
| `nrProcTrab` | infoProcesso.nrProcTrab | evtContProc.nrProcTrab | Input | Número do processo trabalhista |
| `cpfTrab` | ideTrab.cpfTrab | ideTrab.cpfTrab | Input | **CPF do trabalhador** |
| `codCateg` | infoContr.codCateg | - | Select | **Código categoria (Tab.01)** |
| `vrBcCpMensal` | idePeriodo.baseCalculo.vrBcCpMensal | calculoTributos.vrBcCpMensal | Input | Base cálculo CP mensal |
| `vrBcCp13` | idePeriodo.baseCalculo.vrBcCp13 | calculoTributos.vrBcCp13 | Input | Base cálculo CP 13º |
| `tpCR` | - | infoCRIRRF.tpCR | Select | Código da Receita |
| `vrCR` | - | infoCRIRRF.vrCR | Input | Valor do CR |
| `cpfDep` | - | dedDepen/penAlim.cpfDep | Input | CPF dependente |
| `dtNascto` | ideTrab.dtNascto | infoDep.dtNascto | Input | Data nascimento |
| `nome` | - | infoDep.nome | Input | Nome pessoa |
| `perRef` | idePeriodo.perRef | calculoTributos.perRef | Input | Período referência |
| `obs` | infoProcesso.obsProcTrab | evtContProc.obs | TextArea | Observações |
| `vlrPensao` | - | penAlim.vlrPensao | Input | Valor pensão |
| `tpRend` | - | dedDepen/penAlim.tpRend | Select | Tipo rendimento |
| `pensAlim` | infoDeslig.pensAlim | - | Select | Pensão alimentícia |
| `indApuracao` | - | infoValores.indApuracao | Select | Indicador apuração |

---

## 🔶 CAMPOS POSSIVELMENTE IGUAIS (Similares) - 12 campos

Campos com **nomes diferentes mas mesma/similar finalidade**:

| S-2500 | S-2501 | Semelhança | Descrição |
|--------|--------|------------|-----------|
| `tpAmb` | - | 🟡 | Tipo ambiente (S-2501 não tem, pois herda do evento anterior) |
| `origem` (1=Judicial, 2=CCP) | `tpProc` (1=Judicial, 2=CCP) | ✅ **IGUAL** | Origem/Tipo do processo |
| `dtSent` | - | 🟡 | Data sentença (S-2501 não precisa - já informada no S-2500) |
| `matricula` | - | 🟡 | Matrícula empregado |
| `dtAdm` | - | 🟡 | Data admissão |
| `dtDeslig` | - | 🟡 | Data desligamento |
| `mtvDeslig` | - | 🟡 | Motivo desligamento |
| `vrSalFx` | - | 🟡 | Valor salário fixo |
| `compIni` | `perprocini` | ✅ **SIMILAR** | Competência/Período inicial |
| `compFim` | `perprocfim` | ✅ **SIMILAR** | Competência/Período final |
| `nmTrab` | - | 🟡 | Nome trabalhador (S-2501 consulta no cache) |
| `indenSD` | - | 🟡 | Indenização seguro desemprego |

---

## 🎯 MAPEAMENTO DIRETO PARA CACHE S-2500 → S-2501

### Campos que DEVEM ser cacheados do S-2500:

| Campo S-2500 | Campo S-2501 | Uso no S-2501 |
|--------------|--------------|---------------|
| `cpfTrab` | `cpfTrab` | Identificação trabalhador (chave) |
| `codCateg` | consulta | Determinar regras de cálculo |
| `nmTrab` | exibição | Mostrar nome na tela |
| `dtNascto` | `dtNascto` | Validações de idade |
| `nrProcTrab` | `nrProcTrab` | Vincular ao processo |
| `origem` | `tpProc` | Tipo do processo |
| `matricula` | - | Referência |
| `tpContr` | - | Tipo contrato |
| `compIni` | `perprocini` | Período inicial |
| `compFim` | `perprocfim` | Período final |
| `vrBcCpMensal` | `vrBcCpMensal` | Base cálculo CP |
| `vrBcCp13` | `vrBcCp13` | Base cálculo 13º |
| `tpInsc` (empregador) | `tplnsc` | Tipo inscrição |
| `nrInsc` (empregador) | `nrinsc` | Número inscrição |

---

## 🔵 CAMPOS EXCLUSIVOS DO S-2500

Campos que **existem apenas no S-2500** (não são necessários no S-2501):

### Step 1 - ideEvento
| Campo | Descrição |
|-------|-----------|
| `indRetif` | Indicador retificação |
| `procEmi` | Processo emissão |
| `verProc` | Versão processo |
| `nrRecibo` | Número recibo |

### Step 3 - infoProcesso
| Campo | Descrição |
|-------|-----------|
| `dtSent` | Data sentença |
| `ufVara` | UF da Vara |
| `codMunic` | Código município |
| `idVara` | ID da Vara |
| `dtCCP` | Data CCP |
| `tpCCP` | Tipo CCP |
| `cnpjCCP` | CNPJ CCP |

### Step 4 - ideTrab
| Campo | Descrição |
|-------|-----------|
| `nmTrab` | Nome trabalhador |
| `ideSeqTrab` | Sequencial trabalhador |

### Step 5 - infoContr (MUITOS exclusivos)
| Campo | Descrição |
|-------|-----------|
| `tpContr` | Tipo contrato |
| `indContr` | Indicativo contrato |
| `dtAdmOrig` | Data admissão original |
| `indReint` | Indicativo reintegração |
| `indCateg` | Mudança categoria |
| `indNatAtiv` | Mudança natureza atividade |
| `indMotDeslig` | Alteração desligamento |
| `matricula` | Matrícula |
| `dtInicio` | Data início |
| `codCBO` | Código CBO |
| `natAtividade` | Natureza atividade |
| `tpRegTrab` | Regime trabalho |
| `tpRegPrev` | Regime previdenciário |
| `dtAdm` | Data admissão |
| `tmpParc` | Tempo parcial |
| `dtTerm` | Data término |
| `clauAssec` | Cláusula assecuratória |
| `objDet` | Objeto determinante |
| `dtDeslig` | Data desligamento |
| `mtvDeslig` | Motivo desligamento |
| `dtProjFimAPI` | Data projetada fim |
| `percAliment` | Percentual alimentos |
| `vrAlim` | Valor alimentos |
| `indReperc` | Indicativo repercussão |
| `indenSD` | Indenização SD |
| `indenAbono` | Indenização abono |
| `anoBase` | Ano base abono |
| `grauExp` | Grau exposição |
| `vrBcFGTSProcTrab` | BC FGTS processo |
| `vrBcFGTSSefip` | BC FGTS SEFIP |
| `vrBcFGTSDecAnt` | BC FGTS anterior |
| `dia` | Dia intermitente |
| `hrsTrab` | Horas trabalhadas |

---

## 🟣 CAMPOS EXCLUSIVOS DO S-2501

Campos que **existem apenas no S-2501** (específicos de tributos):

### Empregador
| Campo | Descrição |
|-------|-----------|
| `codCNAE` | Código CNAE |
| `natJur` | Natureza jurídica |
| `fae_id` | Alíquota FAE |
| `gilratAdjustments` | Ajustes GILRAT |

### Processo
| Campo | Descrição |
|-------|-----------|
| `perApurPgto` | Período apuração pagamento |
| `ideSeqProc` | Sequencial processo |

### Cálculos
| Campo | Descrição |
|-------|-----------|
| `vrinss` | INSS salário |
| `vrinss13` | INSS 13º |
| `manualEntryMode` | Modo lançamento manual |
| `hasInstallment` | Habilitar parcelamento |
| `installmentType` | Tipo parcelamento |
| `numInstallments` | Número parcelas |

### IRRF (infoCRIRRF / infoIR)
| Campo | Descrição |
|-------|-----------|
| `tpCR` | Código receita (593656, 056152, 188951) |
| `vrCR` | Valor IR |
| `vrCR13` | Valor IR 13º |
| `vrRendTrib` | Rendimento tributável |
| `vrRendTrib13` | Rendimento tributável 13º |
| `vrRendMoleGrave` | Moléstia grave |
| `vrRendMoleGrave13` | Moléstia grave 13º |
| `vrRendIsen65` | Isenção 65 anos |
| `vrRendIsen65Dec` | Isenção 65 anos 13º |
| `vrJurosMora` | Juros de mora |
| `vrJurosMora13` | Juros de mora 13º |
| `vrPrevOficial` | Previdência oficial |
| `vrPrevOficial13` | Previdência oficial 13º |
| `vlrRendIsenNTrib` | Outros isentos |
| `descRedimentolsenNTrib` | Descrição isentos |
| `dtLaudo` | Data laudo moléstia |

### RRA
| Campo | Descrição |
|-------|-----------|
| `descRRA` | Descrição RRA |
| `qtdMesesRRA` | Quantidade meses |
| `vlrDespCustas` | Custas judiciais |
| `vlrDespAdvogados` | Honorários advocatícios |
| `vlrAdv` | Valor advogado |

### Rendimentos Isentos (0561)
| Campo | Descrição |
|-------|-----------|
| `vlrDiarias` | Diárias |
| `vlrAjudaCusto` | Ajuda de custo |
| `vlrindResContrato` | Indenização rescisão |
| `vlrAbonoPec` | Abono pecuniário |
| `vlrAuxMoradia` | Auxílio moradia |

### Deduções / Pensão
| Campo | Descrição |
|-------|-----------|
| `vlrDeducao` | Valor dedução |
| `vlrPensao` | Valor pensão |
| `tpRend` | Tipo rendimento |

### Processos Não Retenção
| Campo | Descrição |
|-------|-----------|
| `tpProcRet` | Tipo processo retenção |
| `nrProcRet` | Número processo |
| `codSusp` | Código suspensão |
| `vlrNRetido` | Valor não retido |
| `vlrDepJud` | Depósito judicial |
| `vlrCmpAnoCal` | Compensação ano atual |
| `vlrCmpAnoAnt` | Compensação ano anterior |
| `vlrRendSusp` | Rendimento suspenso |
| `indTpDeducao` | Tipo dedução |
| `vlrDedSusp` | Dedução suspensa |
| `vlrDepenSusp` | Dependência suspensa |

### Dependentes
| Campo | Descrição |
|-------|-----------|
| `depIRRF` | Dependente IRRF |
| `tpDep` | Tipo dependente |
| `descrDep` | Descrição dependente |

---

## 📋 CONCLUSÃO: O QUE CACHEAR DO S-2500 PARA S-2501

### ✅ CAMPOS PRIORITÁRIOS (devem ser cacheados):

```javascript
{
    // Identificação única
    cpfTrab: "string",         // Chave primária
    nrProcTrab: "string",      // Vincular processo
    
    // Dados do trabalhador
    nmTrab: "string",          // Nome para exibição
    dtNascto: "string",        // Validações
    codCateg: "string",        // ⭐ CRÍTICO - regras de cálculo
    matricula: "string",       // Referência
    
    // Dados do empregador (para validação cruzada)
    tpInsc: "string",          // Tipo inscrição
    nrInsc: "string",          // CNPJ/CPF
    
    // Períodos
    compIni: "string",         // → perprocini
    compFim: "string",         // → perprocfim
    
    // Origem do processo
    origem: "string",          // → tpProc
    
    // Tipo contrato (referência)
    tpContr: "string",         // Tipo contrato
    indContr: "string"         // Indicativo
}
```

### 🔶 CAMPOS OPCIONAIS (úteis mas não críticos):

```javascript
{
    // Bases de cálculo (se já calculadas no S-2500)
    vrBcCpMensal: "string",
    vrBcCp13: "string",
    
    // Desligamento
    dtDeslig: "string",
    mtvDeslig: "string",
    
    // FGTS
    vrBcFGTSProcTrab: "string"
}
```

---

## 🎯 RECOMENDAÇÃO FINAL

Para a integração S-2500 → S-2501, o **codCateg** é o campo mais importante pois:
1. Define regras de cálculo de contribuição
2. Determina alíquotas aplicáveis
3. Influencia códigos de receita (tpCR)

O cache atual em `s2500_worker_cache` já está correto com a estrutura implementada.

---

*Documento gerado - Sistema eSocial S-2500/S-2501*
*Janeiro 2026*
