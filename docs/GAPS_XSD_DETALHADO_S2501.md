# 📋 GAPS XSD DETALHADO - S-2501 e S-2500

**Data:** 2025-01-14  
**Versão XSD Analisada:** S-1.3  
**Arquivo Base:** evtContProc.xsd (873 linhas) e evtProcTrab.xsd (978 linhas)

---

## 🎯 OBJETIVO

Mapear TODOS os campos dos schemas XSD oficiais e identificar quais estão implementados, parcialmente implementados ou faltando no sistema atual.

---

## 📊 S-2501 (evtContProc.xsd) - ANÁLISE CAMPO A CAMPO

### Legenda
- ✅ = Implementado e funcional
- ⚠️ = Parcialmente implementado ou com problemas
- ❌ = Não implementado
- 📍 = Localização no código

---

### 1. IDENTIFICAÇÃO DO EVENTO (ideEvento)

| Campo XSD | Tipo | Obrigatório | Status | Arquivo/Linha |
|-----------|------|-------------|--------|---------------|
| tpAmb | enum 1-2 | Sim | ✅ | xml_generator.py L78 |
| indRetif | enum 1-2 | Sim | ✅ | xml_generator.py L74 |
| nrRecibo | string 23 | Cond. | ✅ | xml_generator.py (se retificação) |
| procEmi | enum 1-4 | Sim | ✅ | xml_generator.py (hardcoded=1) |
| verProc | string 20 | Sim | ✅ | xml_generator.py (hardcoded) |

**Status:** ✅ **100% COMPLETO**

---

### 2. IDENTIFICAÇÃO DO EMPREGADOR (ideEmpregador)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| tpInsc | enum 1-2 | Sim | ✅ | models.py |
| nrInsc | 8-14 dígitos | Sim | ✅ | models.py |

**Status:** ✅ **100% COMPLETO**

---

### 3. IDENTIFICAÇÃO DO PROCESSO (ideProc)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| nrProcTrab | 15-20 dígitos | Sim | ✅ | models.py EvtContProc |
| perApurPgto | AAAA-MM | Sim | ✅ | models.py |
| ideSeqProc | 1-3 dígitos | Não | ⚠️ | Existe mas não validado |
| obs | string 999 | Não | ✅ | models.py |

**Status:** ⚠️ **90% COMPLETO** - Falta validação de ideSeqProc

---

### 4. IDENTIFICAÇÃO DO TRABALHADOR (ideTrab)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| cpfTrab | 11 dígitos | Sim | ✅ | models.py IdeTrab |
| maxOccurs | unbounded | - | ✅ | Suporta múltiplos |

**Status:** ✅ **100% COMPLETO**

---

### 5. CÁLCULO DE TRIBUTOS (calcTrib)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| perRef | AAAA-MM | Sim | ✅ | models.py CalcTrib |
| vrBcCpMensal | decimal | Sim | ✅ | models.py |
| vrBcCp13 | decimal | Sim | ✅ | models.py |
| maxOccurs | 999 | - | ✅ | Array |

**Status:** ✅ **100% COMPLETO**

---

### 6. CONTRIBUIÇÕES SOCIAIS (infoCRContrib)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| tpCR | 6 dígitos | Sim | ✅ | Tabela 29 |
| vrCR | decimal > 0 | Sim | ✅ | |
| maxOccurs | 99 | - | ✅ | |

**Códigos de Receita Implementados:**
- ✅ 108201 - Contribuição Previdenciária - CP
- ✅ 109001 - Contribuição Previdenciária - GILRAT
- ✅ 108402 - Contribuição SEST
- ✅ 108502 - Contribuição SENAT
- ✅ 106102 - Outras Entidades (Terceiros)

**Status:** ✅ **100% COMPLETO**

---

### 7. IRRF (infoCRIRRF)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| tpCR | enum | Sim | ✅ | 593656, 056152, 188951 |
| vrCR | decimal | Sim | ✅ | |
| vrCR13 | decimal | Não | ✅ | |
| maxOccurs | 99 | - | ✅ | |

**Códigos de Receita IRRF:**
- ✅ 593656 - IRRF - Decisão da Justiça do Trabalho
- ✅ 056152 - IRRF - CCP/NINTER
- ✅ 188951 - IRRF - RRA (Rendimentos Recebidos Acumuladamente)

**Status:** ✅ **100% COMPLETO**

---

### 8. INFORMAÇÕES DE IR (infoIR)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| vrRendTrib | decimal | Não | ✅ | MainForm.js |
| vrRendTrib13 | decimal | Não | ✅ | |
| vrRendMoleGrave | decimal | Não | ✅ | Moléstia grave |
| vrRendMoleGrave13 | decimal | Não | ✅ | |
| vrRendIsen65 | decimal | Não | ✅ | Aposentado 65+ |
| vrRendIsen65Dec | decimal | Não | ✅ | 13º |
| vrJurosMora | decimal | Não | ✅ | |
| vrJurosMora13 | decimal | Não | ✅ | |
| vrRendIsenNTrib | decimal | Não | ✅ | |
| descIsenNTrib | string 60 | Cond. | ⚠️ | Falta validação |
| vrPrevOficial | decimal | Não | ✅ | |
| vrPrevOficial13 | decimal | Não | ✅ | |

**Status:** ⚠️ **95% COMPLETO** - Falta validação condicional de descIsenNTrib

---

### 9. RENDIMENTOS ISENTOS CR 0561 (rendIsen0561)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| vlrDiarias | decimal | Não | ✅ | |
| vlrAjudaCusto | decimal | Não | ✅ | |
| vlrIndResContrato | decimal | Não | ✅ | PDV/Rescisão |
| vlrAbonoPec | decimal | Não | ✅ | |
| vlrAuxMoradia | decimal | Não | ✅ | |

**Validação:** Só permitido se tpCR = [056152]

**Status:** ✅ **100% COMPLETO**

---

### 10. RENDIMENTOS RECEBIDOS ACUMULADAMENTE (infoRRA)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| descRRA | string 50 | Cond. | ✅ | |
| qtdMesesRRA | decimal 3.1 | Cond. | ✅ | |

**Validação:** Obrigatório se tpCR = [188951]

**Status:** ✅ **100% COMPLETO**

---

### 11. DESPESAS PROCESSO JUDICIAL (despProcJud)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| vlrDespCustas | decimal | Não | ✅ | |
| vlrDespAdvogados | decimal | Não | ✅ | |

**Status:** ✅ **100% COMPLETO**

---

### 12. IDENTIFICAÇÃO ADVOGADOS (ideAdv)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| tpInsc | enum 1-2 | Cond. | ⚠️ | Existe mas parcial |
| nrInsc | 11-14 dígitos | Cond. | ⚠️ | |
| vlrAdv | decimal | Não | ❌ | **NÃO IMPLEMENTADO** |
| maxOccurs | 99 | - | ⚠️ | Só suporta 1 |

**Problemas Identificados:**
1. ❌ vlrAdv não existe no modelo
2. ⚠️ Não suporta múltiplos advogados (maxOccurs=99)
3. ⚠️ Validação: soma(vlrAdv) <= vlrDespAdvogados não implementada

**Status:** ❌ **50% COMPLETO**

---

### 13. DEDUÇÃO DEPENDENTES (dedDepen)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| tpRend | enum 11,12 | Sim | ✅ | 11=Mensal, 12=13º |
| cpfDep | 11 dígitos | Sim | ✅ | |
| vlrDeducao | decimal | Sim | ✅ | |
| maxOccurs | 999 | - | ✅ | |

**Validação:** Não permitido se tpCR = [188951]

**Status:** ✅ **100% COMPLETO**

---

### 14. PENSÃO ALIMENTÍCIA (penAlim)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| tpRend | enum 11,12,18,79 | Sim | ⚠️ | Falta 79 |
| cpfDep | 11 dígitos | Sim | ✅ | |
| vlrPensao | decimal | Sim | ✅ | |
| maxOccurs | 99 | - | ✅ | |

**Tipos de Rendimento:**
- ✅ 11 - Remuneração mensal
- ✅ 12 - 13º salário
- ✅ 18 - RRA
- ❌ 79 - Rendimento isento ou não tributável (não implementado)

**Status:** ⚠️ **90% COMPLETO** - Falta tpRend=79

---

### 15. PROCESSOS RETENÇÃO (infoProcRet)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| tpProcRet | enum 1-2 | Sim | ✅ | |
| nrProcRet | string 20 | Sim | ✅ | |
| codSusp | int 14 | Cond. | ⚠️ | Falta validação |
| maxOccurs | 50 | - | ⚠️ | Só suporta 1? |

**Status:** ⚠️ **80% COMPLETO**

---

### 16. VALORES RETENÇÃO (infoValores)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| indApuracao | enum 1-2 | Sim | ✅ | |
| vlrNRetido | decimal | Não | ✅ | |
| vlrDepJud | decimal | Não | ⚠️ | Falta validação S-1070 |
| vlrCmpAnoCal | decimal | Não | ⚠️ | Só se tpProcRet=2 |
| vlrCmpAnoAnt | decimal | Não | ⚠️ | Só se tpProcRet=2 |
| vlrRendSusp | decimal | Não | ✅ | |
| maxOccurs | 2 | - | ⚠️ | (1 mensal + 1 13º) |

**Status:** ⚠️ **70% COMPLETO**

---

### 17. DEDUÇÕES SUSPENSAS (dedSusp)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| indTpDeducao | enum 1,5,7 | Sim | ❌ | **NÃO IMPLEMENTADO** |
| vlrDedSusp | decimal | Não | ❌ | **NÃO IMPLEMENTADO** |
| maxOccurs | 25 | - | ❌ | |

**Tipos de Dedução:**
- ❌ 1 - Previdência oficial
- ❌ 5 - Pensão alimentícia
- ❌ 7 - Dependentes

**Status:** ❌ **0% COMPLETO**

---

### 18. BENEFICIÁRIOS PENSÃO SUSPENSA (benefPen)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| cpfDep | 11 dígitos | Sim | ❌ | **NÃO IMPLEMENTADO** |
| vlrDepenSusp | decimal | Sim | ❌ | **NÃO IMPLEMENTADO** |
| maxOccurs | 99 | - | ❌ | |

**Status:** ❌ **0% COMPLETO**

---

### 19. INFO IR COMPLEMENTAR (infoIRComplem)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| dtLaudo | date | Não | ✅ | Moléstia grave |

**Status:** ✅ **100% COMPLETO**

---

### 20. DEPENDENTES NÃO CADASTRADOS (infoDep)

| Campo XSD | Tipo | Obrigatório | Status | Observação |
|-----------|------|-------------|--------|------------|
| cpfDep | 11 dígitos | Sim | ✅ | |
| dtNascto | date | Não | ✅ | |
| nome | string 70 | Não | ✅ | |
| depIRRF | enum S | Não | ⚠️ | Falta validação |
| tpDep | Tabela 07 | Cond. | ⚠️ | |
| descrDep | string 100 | Cond. | ⚠️ | Só se tpDep=99 |
| maxOccurs | 999 | - | ✅ | |

**Status:** ⚠️ **80% COMPLETO**

---

## 📈 RESUMO S-2501

### Status Geral por Seção

| Seção | Campos XSD | Implementados | % |
|-------|------------|---------------|---|
| ideEvento | 5 | 5 | 100% |
| ideEmpregador | 2 | 2 | 100% |
| ideProc | 4 | 4 | 100% |
| ideTrab | 1 | 1 | 100% |
| calcTrib | 3 | 3 | 100% |
| infoCRContrib | 2 | 2 | 100% |
| infoCRIRRF | 3 | 3 | 100% |
| infoIR | 12 | 11 | 92% |
| rendIsen0561 | 5 | 5 | 100% |
| infoRRA | 2 | 2 | 100% |
| despProcJud | 2 | 2 | 100% |
| ideAdv | 3 | 1 | 33% |
| dedDepen | 3 | 3 | 100% |
| penAlim | 3 | 3 | 100% |
| infoProcRet | 3 | 2 | 67% |
| infoValores | 6 | 4 | 67% |
| dedSusp | 2 | 0 | **0%** |
| benefPen | 2 | 0 | **0%** |
| infoIRComplem | 1 | 1 | 100% |
| infoDep | 6 | 4 | 67% |
| **TOTAL** | **70** | **58** | **83%** |

---

## 🔴 ITENS CRÍTICOS FALTANDO

### Prioridade 1 (Bloqueia validação XSD)

1. **dedSusp** - Deduções com exigibilidade suspensa
   - Necessário para processos judiciais pendentes
   - 2 campos + grupo benefPen

2. **benefPen** - Beneficiários pensão suspensa
   - Vinculado a dedSusp
   - 2 campos

3. **ideAdv.vlrAdv** - Valor por advogado
   - Falta campo no modelo
   - Falta suporte múltiplos advogados

### Prioridade 2 (Pode causar rejeição)

4. **penAlim.tpRend=79** - Rendimento isento
   - Enum faltando no código

5. **infoProcRet.codSusp** - Validação S-1070
   - Campo existe mas não valida

6. **infoValores** - Campos condicionais
   - vlrDepJud, vlrCmpAnoCal, vlrCmpAnoAnt

---

## 📋 PLANO DE IMPLEMENTAÇÃO

### Sprint 1 - Críticos (2-3 dias)

```
1. [ ] Criar models.py: DedSusp, BenefPen
2. [ ] Atualizar xml_generator.py: _add_ded_susp()
3. [ ] Adicionar ideAdv.vlrAdv + array advogados
4. [ ] Frontend: Campos para dedSusp
```

### Sprint 2 - Validações (1-2 dias)

```
5. [ ] Enum penAlim.tpRend += 79
6. [ ] Validação condicional codSusp x S-1070
7. [ ] Validação infoValores condicionais
8. [ ] Testes unitários
```

### Sprint 3 - Testes (1-2 dias)

```
9. [ ] Validar XML gerado contra XSD oficial
10. [ ] Teste integração homologação
11. [ ] Documentar casos de uso
```

---

## 🔗 REFERÊNCIAS

| Documento | Seção |
|-----------|-------|
| evtContProc.xsd | Schema completo S-2501 |
| MOS_S-1.3.pdf | Manual de Orientação pág. 215+ |
| Manual_Desenvolvedor.pdf | Integração WebService |

---

**Última atualização:** 2025-01-14  
**Próxima revisão:** Após implementação Sprint 1
