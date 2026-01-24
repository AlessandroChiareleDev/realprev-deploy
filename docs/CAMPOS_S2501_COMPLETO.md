# 📋 CAMPOS DO S-2501 - Implementação Atual

> **Mapeamento completo de todos os campos implementados no formulário S-2501**
> Sistema RealizandoPrev - Janeiro 2026

---

## 📊 VISÃO GERAL

| Seção | Quantidade de Campos |
|-------|---------------------|
| ideEmpregador | 5 |
| evtContProc | 7 |
| ideTrab | 5 |
| calculoTributos | 7+ por período |
| infoCRIRRF | 3 |
| infoIR | 12 |
| infoRRA | 2 |
| despProcJud | 2 |
| ideAdv | 3 |
| rendIsen0561 | 5 |
| dedDepen | 3 |
| penAlim | 3 |
| infoProcRet | 3 |
| infoValores | 6 |
| dedSusp | 2 |
| benefPen | 2 |
| infoIRComplem | 2 |
| **TOTAL** | **~70+ campos** |

---

## 1️⃣ ideEmpregador (Identificação do Empregador)

**Arquivo**: `MainForm.js`
**Tab**: Empregador

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tplnsc` | string | Tipo de inscrição (1=CNPJ, 2=CPF) | ✅ Sim |
| `nrinsc` | string | Número de inscrição (CNPJ/CPF) | ✅ Sim |
| `codCNAE` | string | Código CNAE (7 dígitos) | ✅ Sim |
| `natJur` | string | Natureza jurídica | ✅ Sim |
| `fae_id` | string | ID da alíquota FAE | Não |

---

## 2️⃣ evtContProc (Evento de Contribuição no Processo)

**Arquivo**: `MainForm.js`
**Tab**: Processo

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tpProc` | string | Tipo de processo (1=Judicial, 2=CCP/NINTER) | ✅ Sim |
| `nrProcTrab` | string | Número do processo trabalhista (20 dígitos) | ✅ Sim |
| `perApurPgto` | string | Período de apuração do pagamento (MM/YYYY) | ✅ Sim |
| `ideSeqProc` | string | Sequencial do processo (1-99) | Não |
| `obs` | string | Observações (até 999 caracteres) | Não |
| `perprocini` | string | Período inicial do processo (MM/YYYY) | Não |
| `perprocfim` | string | Período final do processo (MM/YYYY) | Não |

---

## 3️⃣ ideTrab (Identificação do Trabalhador)

**Arquivo**: `MainForm.js`
**Tab**: Trabalhador

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `cpfTrab` | string | CPF do trabalhador (11 dígitos) | ✅ Sim |
| `observacao` | string | Observações sobre o trabalhador | Não |
| `has_installment` | boolean | Tem parcelamento? | Não |
| `installment_type` | string | Tipo de parcelamento | Não |
| `num_installments` | number | Número de parcelas | Não |

---

## 4️⃣ calculoTributos (Cálculo de Tributos)

**Arquivo**: `MainForm.js`
**Tab**: Tributos
**Tipo**: Array (múltiplos períodos)

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `perRef` | string | Período de referência (YYYY-MM) | ✅ Sim |
| `vrBcCpMensal` | string | Base de cálculo CP Mensal | ✅ Sim |
| `vrinss` | string | Valor INSS | Calculado |
| `vrBcCp13` | string | Base de cálculo 13º | Não |
| `vrinss13` | string | Valor INSS 13º | Calculado |

### infoCRContrib (dentro de calculoTributos)

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tpCR` | string | Tipo de código de receita | ✅ Sim |
| `vrCR` | string | Valor do código de receita | ✅ Sim |
| `descrRec` | string | Descrição da receita | Não |

---

## 5️⃣ infoCRIRRF (Código de Receita IRRF)

**Arquivo**: `MainForm.js`
**Tab**: IRRF
**Tipo**: Array

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tpCR` | string | Tipo de código de receita IRRF | ✅ Sim |
| `vrCR` | string | Valor IRRF | ✅ Sim |
| `vrCR13` | string | Valor IRRF 13º | Não |

---

## 6️⃣ infoIR (Informações de Imposto de Renda)

**Arquivo**: `MainForm.js`
**Tab**: IRRF
**Tipo**: Array

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `vrRendTrib` | string | Rendimento tributável | Não |
| `vrRendTrib13` | string | Rendimento tributável 13º | Não |
| `vrRendMoleGrave` | string | Rendimento moléstia grave | Não |
| `vrRendMoleGrave13` | string | Rendimento moléstia grave 13º | Não |
| `vrRendIsen65` | string | Rendimento isento 65+ | Não |
| `vrRendIsen65Dec` | string | Rendimento isento 65+ declaração | Não |
| `vrPrevOficial` | string | Previdência oficial | Não |
| `vrPrevOficial13` | string | Previdência oficial 13º | Não |
| `vrJurosMora` | string | Juros de mora | Não |
| `vrJurosMora13` | string | Juros de mora 13º | Não |
| `vlrRendIsenNTrib` | string | Rendimento isento não tributável | Não |
| `descRedimentolsenNTrib` | string | Descrição rendimento isento | Não |

---

## 7️⃣ infoRRA (Rendimentos Recebidos Acumuladamente)

**Arquivo**: `MainForm.js`
**Tab**: RRA

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `descRRA` | string | Descrição do RRA | Não |
| `qtdMesesRRA` | string | Quantidade de meses RRA | Não |

---

## 8️⃣ despProcJud (Despesas Processuais Judiciais)

**Arquivo**: `MainForm.js`
**Tab**: RRA

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `vlrDespCustas` | string | Valor despesas custas | Não |
| `vlrDespAdvogados` | string | Valor despesas advogados | Não |

---

## 9️⃣ ideAdv (Identificação do Advogado)

**Arquivo**: `MainForm.js`
**Tab**: RRA

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tplnsc` | string | Tipo inscrição advogado (1=CNPJ, 2=CPF) | Não |
| `nrlnsc` | string | Número inscrição advogado | Não |
| `vlrAdv` | string | Valor honorários advocatícios | Não |

---

## 🔟 rendIsen0561 (Rendimentos Isentos CR 0561)

**Arquivo**: `MainForm.js`
**Tab**: Isentos

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `vlrDiarias` | string | Valor diárias | Não |
| `vlrAjudaCusto` | string | Valor ajuda de custo | Não |
| `vlrindResContrato` | string | Valor indenização rescisão | Não |
| `vlrAbonoPec` | string | Valor abono pecuniário | Não |
| `vlrAuxMoradia` | string | Valor auxílio moradia | Não |

---

## 1️⃣1️⃣ dedDepen (Dedução Dependentes)

**Arquivo**: `MainForm.js`
**Tab**: Deduções
**Tipo**: Array

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tpRend` | string | Tipo de rendimento | Não |
| `cpfDep` | string | CPF do dependente | Não |
| `vlrDeducao` | string | Valor da dedução | Não |

---

## 1️⃣2️⃣ penAlim (Pensão Alimentícia)

**Arquivo**: `MainForm.js`
**Tab**: Pensão
**Tipo**: Array

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tpRend` | string | Tipo de rendimento | Não |
| `cpfDep` | string | CPF do beneficiário | Não |
| `vlrPensao` | string | Valor da pensão | Não |

---

## 1️⃣3️⃣ infoProcRet (Processo de Não Retenção)

**Arquivo**: `MainForm.js`
**Tab**: Processo Retenção

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tpProcRet` | string | Tipo processo retenção (1-3) | Não |
| `nrProcRet` | string | Número processo retenção | Não |
| `codSusp` | string | Código de suspensão | Não |

---

## 1️⃣4️⃣ infoValores (Informações de Valores)

**Arquivo**: `MainForm.js`
**Tab**: Valores

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `indApuracao` | string | Indicativo de apuração | Não |
| `vlrNRetido` | string | Valor não retido | Não |
| `vlrDepJud` | string | Valor depósito judicial | Não |
| `vlrCmpAnoCal` | string | Valor compensação ano calendário | Não |
| `vlrCmpAnoAnt` | string | Valor compensação ano anterior | Não |
| `vlrRendSusp` | string | Valor rendimento suspenso | Não |

---

## 1️⃣5️⃣ dedSusp (Deduções Suspensas)

**Arquivo**: `MainForm.js`
**Tab**: Deduções Suspensas
**Tipo**: Array

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `indTpDeducao` | string | Indicativo tipo dedução | Não |
| `vlrDedSusp` | string | Valor dedução suspensa | Não |

---

## 1️⃣6️⃣ benefPen (Beneficiários de Pensão)

**Arquivo**: `MainForm.js`
**Tab**: Beneficiários
**Tipo**: Array

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `cpfDep` | string | CPF do beneficiário | Não |
| `vlrDepenSusp` | string | Valor dependente suspenso | Não |

---

## 1️⃣7️⃣ infoIRComplem (Informações IR Complementar)

**Arquivo**: `MainForm.js`
**Tab**: IR Complementar

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `dtLaudo` | string | Data do laudo médico | Não |
| `infoDep` | array | Array de dependentes | Não |

### infoDep (dentro de infoIRComplem)

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `cpfDep` | string | CPF do dependente | Não |
| `dtNascto` | string | Data nascimento | Não |
| `nome` | string | Nome do dependente | Não |
| `depIRRF` | string | Dependente IRRF | Não |
| `tpDep` | string | Tipo dependente | Não |
| `descrDep` | string | Descrição dependente | Não |

---

## 1️⃣8️⃣ parcelamentos (Controle de Parcelamento)

**Arquivo**: `MainForm.js`
**Tab**: Parcelamento
**Tipo**: Array (campos específicos do sistema)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `parcela` | number | Número da parcela |
| `mesano_pagto` | string | Mês/ano pagamento |
| `cpf` | string | CPF do trabalhador |
| `proceso` | string | Processo |
| `periodo` | string | Período |
| `basecal` | number | Base cálculo |
| `insscal` | number | INSS calculado |
| `gilrat` | number | GILRAT |
| `contribpatronal` | number | Contribuição patronal |
| `saleduc` | number | Salário educação |
| `incra` | number | INCRA |
| `senai/sesi/sebrae/...` | number | Contribuições terceiros |

---

## 📝 RESUMO CAMPOS OBRIGATÓRIOS S-2501

| Campo | Seção |
|-------|-------|
| `tplnsc` | ideEmpregador |
| `nrinsc` | ideEmpregador |
| `codCNAE` | ideEmpregador |
| `natJur` | ideEmpregador |
| `tpProc` | evtContProc |
| `nrProcTrab` | evtContProc |
| `perApurPgto` | evtContProc |
| `cpfTrab` | ideTrab |
| `perRef` | calculoTributos |
| `vrBcCpMensal` | calculoTributos |

---

*Documento gerado automaticamente - Sistema eSocial S-2501*
*RealizandoPrev - Janeiro 2026*
