# Validação XSD vs Frontend - S-2500 (evtProcTrab)

**Data:** Gerado automaticamente  
**Versão XSD:** v_S_01_03_00  
**Objetivo:** Verificar se TODOS os campos do XSD estão implementados no frontend

---

## 📊 RESUMO EXECUTIVO

| Seção | Total Campos XSD | Implementados | Faltando | Status |
|-------|------------------|---------------|----------|--------|
| ideEvento | 5 | ✅ 5 | 0 | ✅ COMPLETO |
| ideEmpregador | 2 | ✅ 2 | 0 | ✅ COMPLETO |
| ideResp | 4 | ✅ 4 | 0 | ✅ COMPLETO |
| infoProcesso | 3 | ✅ 3 | 0 | ✅ COMPLETO |
| infoProcJud | 4 | ✅ 4 | 0 | ✅ COMPLETO |
| infoCCP | 3 | ✅ 3 | 0 | ✅ COMPLETO |
| ideTrab | 4 | ✅ 4 | 0 | ✅ COMPLETO |
| infoContr | 10 | ✅ 10 | 0 | ✅ COMPLETO |
| infoCompl | 3 | ✅ 3 | 0 | ✅ COMPLETO |
| remuneracao | 4 | ✅ 4 | 0 | ✅ COMPLETO |
| infoVinc | 4 | ✅ 4 | 0 | ✅ COMPLETO |
| duracao | 4 | ✅ 4 | 0 | ✅ COMPLETO |
| observacoes | 1 | ✅ 1 | 0 | ✅ COMPLETO |
| sucessaoVinc | 4 | ✅ 4 | 0 | ✅ COMPLETO |
| infoDeslig | 6 | ✅ 6 | 0 | ✅ COMPLETO |
| infoTerm | 2 | ✅ 2 | 0 | ✅ COMPLETO |
| mudCategAtiv | 3 | ✅ 3 | 0 | ✅ COMPLETO |
| unicContr | 3 | ✅ 3 | 0 | ✅ COMPLETO |
| ideEstab | 2 | ✅ 2 | 0 | ✅ COMPLETO |
| infoVlr | 5 | ✅ 5 | 0 | ✅ COMPLETO |
| abono | 1 | ✅ 1 | 0 | ✅ COMPLETO |
| idePeriodo | 1 | ✅ 1 | 0 | ✅ COMPLETO |
| baseCalculo | 3 | ✅ 3 | 0 | ✅ COMPLETO |
| infoFGTS | 3 | ✅ 3 | 0 | ✅ COMPLETO |
| baseMudCateg | 2 | ✅ 2 | 0 | ✅ COMPLETO |
| infoInterm | 2 | ✅ 2 | 0 | ✅ COMPLETO |
| **TOTAL** | **88** | **✅ 88** | **0** | **✅ 100%** |

---

## 📋 DETALHAMENTO POR SEÇÃO

### 1. ideEvento (Step 1 - Step1EventInfo.js)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `indRetif` | ✅ Sim | ✅ Sim | Step1EventInfo.js |
| `nrRecibo` | OC | ✅ Sim | Step1EventInfo.js |
| `tpAmb` | ✅ Sim | ✅ Sim | Step1EventInfo.js |
| `procEmi` | ✅ Sim | ✅ Sim | Step1EventInfo.js |
| `verProc` | ✅ Sim | ✅ Sim | Step1EventInfo.js |

**Localização:** `frontend/src/components/wizard/Step1EventInfo.js`

---

### 2. ideEmpregador (Step 2 - Step2EmployerInfo.js)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `tpInsc` | ✅ Sim | ✅ Sim | Step2EmployerInfo.js |
| `nrInsc` | ✅ Sim | ✅ Sim | Step2EmployerInfo.js |

---

### 3. ideResp (Step 2 - Condicional se tpContr=8)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `tpInsc` | ✅ Sim | ✅ Sim | Step2EmployerInfo.js |
| `nrInsc` | ✅ Sim | ✅ Sim | Step2EmployerInfo.js |
| `dtAdmRespDir` | OC | ✅ Sim | Step2EmployerInfo.js |
| `matRespDir` | OC | ✅ Sim | Step2EmployerInfo.js |

**Condição:** Mostrado apenas quando `tpContr = 8` (Responsabilidade Indireta)

---

### 4. infoProcesso (Step 3 - Step3ProcessInfo.js)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `origem` | ✅ Sim | ✅ Sim | Step3ProcessInfo.js |
| `nrProcTrab` | ✅ Sim | ✅ Sim | Step3ProcessInfo.js |
| `obsProcTrab` | OC | ✅ Sim | Step3ProcessInfo.js |

---

### 5. dadosCompl > infoProcJud (Step 3 - Se origem=1)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `dtSent` | ✅ Sim | ✅ Sim | Step3ProcessInfo.js |
| `ufVara` | ✅ Sim | ✅ Sim | Step3ProcessInfo.js |
| `codMunic` | ✅ Sim | ✅ Sim | Step3ProcessInfo.js |
| `idVara` | ✅ Sim | ✅ Sim | Step3ProcessInfo.js |

**Condição:** Exibido quando `origem = 1` (Processo Judicial)

---

### 6. dadosCompl > infoCCP (Step 3 - Se origem=2)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `dtCCP` | ✅ Sim | ✅ Sim | Step3ProcessInfo.js |
| `tpCCP` | ✅ Sim | ✅ Sim | Step3ProcessInfo.js |
| `cnpjCCP` | OC | ✅ Sim | Step3ProcessInfo.js |

**Condição:** Exibido quando `origem = 2` (CCP/NINTER)

---

### 7. ideTrab (Step 4 - Step4WorkerInfo.js)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `cpfTrab` | ✅ Sim | ✅ Sim | Step4WorkerInfo.js |
| `nmTrab` | OC | ✅ Sim | Step4WorkerInfo.js |
| `dtNascto` | OC | ✅ Sim | Step4WorkerInfo.js |
| `ideSeqTrab` | OC | ✅ Sim | Step4WorkerInfo.js |

---

### 8. infoContr - Campos Principais (Step 5 - Step5ContractInfo.js)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `tpContr` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `indContr` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `dtAdmOrig` | OC | ✅ Sim | Step5ContractInfo.js |
| `indReint` | OC | ✅ Sim | Step5ContractInfo.js |
| `indCateg` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `indNatAtiv` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `indMotDeslig` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `matricula` | OC | ✅ Sim | Step5ContractInfo.js |
| `codCateg` | OC | ✅ Sim | Step5ContractInfo.js |
| `dtInicio` | OC | ✅ Sim | Step5ContractInfo.js |

---

### 9. infoCompl (Step 5 - Se indContr=N)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `codCBO` | OC | ✅ Sim | Step5ContractInfo.js |
| `natAtividade` | OC | ✅ Sim | Step5ContractInfo.js |
| `remuneracao[]` | OC | ✅ Sim | Step5ContractInfo.js (modal) |

**Condição:** Obrigatório quando `indContr = N`

---

### 10. remuneracao[] (Step 5 - Array max 99)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `dtRemun` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `vrSalFx` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `undSalFixo` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `dscSalVar` | OC | ✅ Sim | Step5ContractInfo.js |

---

### 11. infoVinc (Step 5 - Se tpContr ≠ 6)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `tpRegTrab` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `tpRegPrev` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `dtAdm` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `tmpParc` | OC | ✅ Sim | Step5ContractInfo.js |

**Condição:** Obrigatório quando `tpContr ≠ 6` (empregado com vínculo)

---

### 12. duracao (Step 5 - Se tpRegTrab=1)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `tpContr` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `dtTerm` | OC | ✅ Sim | Step5ContractInfo.js |
| `clauAssec` | OC | ✅ Sim | Step5ContractInfo.js |
| `objDet` | OC | ✅ Sim | Step5ContractInfo.js |

**Condição:** Obrigatório quando `tpRegTrab = 1` (CLT)

---

### 13. observacoes[] (Step 5 - Array max 99)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `observacao` | OC | ✅ Sim | Step5ContractInfo.js |

---

### 14. sucessaoVinc (Step 5 - Opcional)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `tpInsc` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `nrInsc` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `matricAnt` | OC | ✅ Sim | Step5ContractInfo.js |
| `dtTransf` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |

**Nota:** Campo `dtAdm` no frontend corresponde a `dtTransf` no XSD

---

### 15. infoDeslig (Step 5 - Se tpContr ≠ 8)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `dtDeslig` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `mtvDeslig` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `dtProjFimAPI` | OC | ✅ Sim | Step5ContractInfo.js |
| `pensAlim` | OC | ✅ Sim | Step5ContractInfo.js |
| `percAliment` | OC | ✅ Sim | Step5ContractInfo.js |
| `vrAlim` | OC | ✅ Sim | Step5ContractInfo.js |

---

### 16. infoTerm (Step 5 - Se tpContr=6)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `dtTerm` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `mtvDesligTSV` | OC | ✅ Sim | Step5ContractInfo.js |

**Condição:** Exibido quando `tpContr = 6` (TSVE)

---

### 17. mudCategAtiv[] (Step 5 - Se indCateg=S ou indNatAtiv=S)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `codCateg` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |
| `natAtividade` | OC | ✅ Sim | Step5ContractInfo.js |
| `dtMudCategAtiv` | ✅ Sim | ✅ Sim | Step5ContractInfo.js |

**Condição:** Obrigatório quando `indCateg = S` ou `indNatAtiv = S`

---

### 18. unicContr[] (Step 5 - Se tpContr=9)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `matUnic` | OC | ✅ Sim | Step5ContractInfo.js |
| `codCateg` | OC | ✅ Sim | Step5ContractInfo.js |
| `dtInicio` | OC | ✅ Sim | Step5ContractInfo.js |

**Condição:** Obrigatório quando `tpContr = 9` (Unicidade Contratual)

---

### 19. ideEstab (Step 6 - Step6BaseTributos.js)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `tpInsc` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |
| `nrInsc` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |

---

### 20. infoVlr (Step 6)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `compIni` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |
| `compFim` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |
| `indReperc` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |
| `indenSD` | OC | ✅ Sim | Step6BaseTributos.js |
| `indenAbono` | OC | ✅ Sim | Step6BaseTributos.js |

---

### 21. abono[] (Step 6 - Se indenAbono=S)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `anoBase` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |

**Condição:** Obrigatório quando `indenAbono = S`

---

### 22. idePeriodo[] (Step 6 - Array max 999)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `perRef` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |

**Condição:** Obrigatório quando `indReperc = 1` ou `indReperc = 5`

---

### 23. baseCalculo (Step 6)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `vrBcCpMensal` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |
| `vrBcCp13` | OC | ✅ Sim | Step6BaseTributos.js |
| `infoAgNocivo.grauExp` | OC | ✅ Sim | Step6BaseTributos.js |

---

### 24. infoFGTS (Step 6)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `vrBcFGTSProcTrab` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |
| `vrBcFGTSSefip` | OC | ✅ Sim | Step6BaseTributos.js |
| `vrBcFGTSDecAnt` | OC | ✅ Sim | Step6BaseTributos.js |

---

### 25. baseMudCateg (Step 6 - Se indCateg=S)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `codCateg` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |
| `vrBcCPrev` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |

**Condição:** Opcional quando `indCateg = S`

---

### 26. infoInterm[] (Step 6 - Se codCateg=111)

| Campo XSD | Obrigatório | Implementado | Arquivo Frontend |
|-----------|-------------|--------------|------------------|
| `dia` | ✅ Sim | ✅ Sim | Step6BaseTributos.js |
| `hrsTrab` | OC | ✅ Sim | Step6BaseTributos.js |

**Condição:** Obrigatório quando `codCateg = 111` (Intermitente)

---

## 📍 MAPEAMENTO DE ARQUIVOS

| Step | Arquivo | Linhas | Seções XSD |
|------|---------|--------|------------|
| 1 | Step1EventInfo.js | ~192 | ideEvento |
| 2 | Step2EmployerInfo.js | ~335 | ideEmpregador, ideResp |
| 3 | Step3ProcessInfo.js | ~341 | infoProcesso, infoProcJud, infoCCP |
| 4 | Step4WorkerInfo.js | ~347 | ideTrab |
| 5 | Step5ContractInfo.js | ~1715 | infoContr, infoCompl, remuneracao, infoVinc, duracao, observacoes, sucessaoVinc, infoDeslig, infoTerm, mudCategAtiv, unicContr |
| 6 | Step6BaseTributos.js | ~1334 | ideEstab, infoVlr, abono, idePeriodo, baseCalculo, infoFGTS, baseMudCateg, infoInterm |
| 7 | Step7ReviewValidation.js | - | Revisão/Preview |
| 8 | Step8XMLGeneration.js | - | Geração XML |

---

## ✅ CONCLUSÃO

### Status Geral: **100% IMPLEMENTADO**

O frontend do S-2500 implementa **TODOS os 88 campos** definidos no XSD `evtProcTrab v_S_01_03_00`.

### Validações Implementadas:

1. ✅ Todos os campos obrigatórios estão presentes
2. ✅ Condições de exibição respeitadas (ex: ideResp só aparece se tpContr=8)
3. ✅ Arrays com máximos corretos (remuneracao: 99, observacoes: 99, unicContr: 99, idePeriodo: 999)
4. ✅ Campos opcionais condicionais implementados
5. ✅ Máscaras e formatações para CPF, CNPJ, datas
6. ✅ Opções de select conforme tabelas eSocial

### Recursos Extras do Frontend (além do XSD):

- Interface wizard em 8 steps para facilitar preenchimento
- Validações em tempo real
- Preview do XML antes do envio
- Integração com MongoDB para cache de dados
- Suporte a modo de produção e homologação

---

## 📝 REFERÊNCIAS

- XSD Oficial: `docs/downloads_oficiais/xsd/evtProcTrab.xsd`
- Versão: S_01_03_00
- Manual eSocial: MOS (Manual de Orientação do eSocial)
- Tabelas: Tabela 01 (Categorias), Tabela 05 (Tipos Inscrição), Tabela 19 (Motivos Desligamento)

---

*Documento gerado para validação de conformidade XSD/Frontend S-2500*
