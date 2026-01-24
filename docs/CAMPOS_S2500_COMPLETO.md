# 📋 CAMPOS DO S-2500 - Implementação Atual

> **Mapeamento completo de todos os campos implementados no Wizard S-2500**
> Sistema RealizandoPrev - Janeiro 2026

---

## 📊 VISÃO GERAL

| Step | Seção | Quantidade de Campos |
|------|-------|---------------------|
| 1 | ideEvento | 5 |
| 2 | ideEmpregador | 6 |
| 3 | infoProcesso | 10 |
| 4 | ideTrab | 4 |
| 5 | infoContr | 40+ |
| 6 | infoBaseTrib | variável |
| 7 | validacao | 3 |
| 8 | xmlGerado | 1 |
| **TOTAL** | | **~70+ campos** |

---

## 1️⃣ STEP 1: ideEvento (Informações do Evento)

**Arquivo**: `Step1EventInfo.js`

| Campo | Tipo | Descrição | Valores | Obrigatório |
|-------|------|-----------|---------|-------------|
| `indRetif` | string | Indicador de retificação | 1=Original, 2=Retificação | ✅ Sim |
| `tpAmb` | string | Tipo de ambiente | 1=Produção, 2=Homologação | ✅ Sim |
| `procEmi` | string | Processo de emissão | 1=Aplicativo empregador | ✅ Sim |
| `verProc` | string | Versão do processo | "1.0" (hardcoded) | ✅ Sim |
| `nrRecibo` | string | Número do recibo (retificação) | 23 dígitos | Condicional |

---

## 2️⃣ STEP 2: ideEmpregador (Identificação do Empregador)

**Arquivo**: `Step2EmployerInfo.js`

### Campos Principais

| Campo | Tipo | Descrição | Valores | Obrigatório |
|-------|------|-----------|---------|-------------|
| `tpInsc` | string | Tipo de inscrição | 1=CNPJ, 2=CPF | ✅ Sim |
| `nrInsc` | string | Número de inscrição | 8-14 dígitos | ✅ Sim |

### ideResp (Responsabilidade Indireta) - Condicional quando tpContr=8

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `ideResp.tpInsc` | string | Tipo inscrição responsável | Condicional |
| `ideResp.nrInsc` | string | Número inscrição responsável | Condicional |
| `ideResp.dtAdmRespDir` | string | Data admissão responsável direto | Condicional |
| `ideResp.matRespDir` | string | Matrícula responsável direto | Condicional |

---

## 3️⃣ STEP 3: infoProcesso (Informações do Processo)

**Arquivo**: `Step3ProcessInfo.js`

### Campos Principais

| Campo | Tipo | Descrição | Valores | Obrigatório |
|-------|------|-----------|---------|-------------|
| `origem` | string | Origem do processo | 1=Judicial, 2=CCP/NINTER | ✅ Sim |
| `nrProcTrab` | string | Número processo trabalhista | 20 dígitos | ✅ Sim |
| `obsProcTrab` | string | Observações | até 999 chars | Não |

### dadosCompl.infoProcJud (se origem=1 - Judicial)

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `dtSent` | string | Data da sentença | Condicional |
| `ufVara` | string | UF da Vara | Condicional |
| `codMunic` | string | Código município | Condicional |
| `idVara` | string | ID da Vara | Condicional |

### dadosCompl.infoCCP (se origem=2 - CCP/NINTER)

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `dtCCP` | string | Data CCP/NINTER | Condicional |
| `tpCCP` | string | Tipo CCP | Condicional |
| `cnpjCCP` | string | CNPJ da CCP | Condicional |

---

## 4️⃣ STEP 4: ideTrab (Identificação do Trabalhador)

**Arquivo**: `Step4WorkerInfo.js`

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `cpfTrab` | string | CPF do trabalhador (11 dígitos) | ✅ Sim |
| `nmTrab` | string | Nome do trabalhador | ✅ Sim |
| `dtNascto` | string | Data de nascimento (YYYY-MM-DD) | Condicional |
| `ideSeqTrab` | string | Sequencial do trabalhador (1-999) | Não |

---

## 5️⃣ STEP 5: infoContr (Informações do Contrato)

**Arquivo**: `Step5ContractInfo.js`

### Campos Base (nível infoContr)

| Campo | Tipo | Descrição | Valores | Obrigatório |
|-------|------|-----------|---------|-------------|
| `tpContr` | string | Tipo de contrato | 1-9 | ✅ Sim |
| `indContr` | string | Indicativo do contrato | S/N | ✅ Sim |
| `dtAdmOrig` | string | Data admissão original | YYYY-MM-DD | Condicional |
| `indReint` | string | Indicativo reintegração | S/N | Não |
| `indCateg` | string | Mudança categoria | S/N | Não |
| `indNatAtiv` | string | Mudança natureza atividade | S/N | Não |
| `indMotDeslig` | string | Alteração desligamento | S/N | Não |
| `matricula` | string | Matrícula do empregado | até 30 chars | Condicional |
| `codCateg` | string | Código de categoria | 101-905 (Tab.01) | ✅ Sim |
| `dtInicio` | string | Data início | YYYY-MM-DD | Não |

### infoCompl (obrigatório se indContr=N)

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `codCBO` | string | Código CBO (6 dígitos) | Condicional |
| `natAtividade` | string | Natureza atividade (1=urbano, 2=rural) | Condicional |

### infoCompl.remuneracao (Array)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `dtRemun` | string | Data remuneração |
| `vrSalFx` | string | Valor salário fixo |
| `undSalFixo` | string | Unidade salário fixo |
| `dscSalVar` | string | Descrição salário variável |

### infoCompl.infoVinc (Informações do Vínculo)

| Campo | Tipo | Descrição | Valores |
|-------|------|-----------|---------|
| `tpRegTrab` | string | Tipo regime trabalho | 1=CLT, 2=Estatutário |
| `tpRegPrev` | string | Tipo regime previdenciário | 1=RGPS, 2=RPPS, 3=Exterior |
| `dtAdm` | string | Data admissão | YYYY-MM-DD |
| `tmpParc` | string | Tempo parcial | 0=Não, 1=25h, 2=30h, 3=26h |

### infoCompl.infoVinc.duracao

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `tpContr` | string | Tipo contrato (1=Indeterminado, 2=Determinado dias, 3=Determinado fato) |
| `dtTerm` | string | Data término |
| `clauAssec` | string | Cláusula assecuratória (S/N) |
| `objDet` | string | Objeto determinante |

### infoCompl.infoVinc.infoDeslig (Desligamento)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `dtDeslig` | string | Data desligamento |
| `mtvDeslig` | string | Motivo desligamento (Tabela 19 - CLT) |
| `mtvDesligTSV` | string | Motivo desligamento TSVE (Tabela 25) |
| `dtProjFimAPI` | string | Data projetada fim |
| `pensAlim` | string | Pensão alimentícia (0-3) |
| `percAliment` | string | Percentual alimentos |
| `vrAlim` | string | Valor alimentos |

### infoCompl.infoVinc.sucessaoVinc (Sucessão)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `tpInsc` | string | Tipo inscrição empresa anterior |
| `nrInsc` | string | Número inscrição |
| `matricAnt` | string | Matrícula anterior |
| `dtAdm` | string | Data admissão anterior |

### infoCompl.infoVinc.observacoes (Array)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `observacao` | string | Texto observação (até 99 observações) |

### infoCompl.infoTerm (se TSVE encerrado por termo)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `dtTerm` | string | Data término |
| `mtvDesligTSV` | string | Motivo desligamento TSVE |

### mudCategAtiv (Array - se indCateg=S ou indNatAtiv=S)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `codCateg` | string | Novo código categoria |
| `natAtividade` | string | Nova natureza atividade |
| `dtMudCategAtiv` | string | Data da mudança |

### unicContr (Array - se tpContr=9)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `matUnic` | string | Matrícula unificação |
| `codCateg` | string | Código categoria |
| `dtInicio` | string | Data início |

### ideEstab (Estabelecimento)

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `tpInsc` | string | Tipo inscrição estabelecimento | ✅ Sim |
| `nrInsc` | string | Número inscrição | ✅ Sim |

### ideEstab.infoVlr (Valores)

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `compIni` | string | Competência inicial (YYYY-MM) | ✅ Sim |
| `compFim` | string | Competência final (YYYY-MM) | ✅ Sim |
| `indReperc` | string | Indicativo repercussão (1-5) | ✅ Sim |
| `indenSD` | string | Indenização seguro-desemprego (S) | Não |
| `indenAbono` | string | Indenização abono (S) | Não |

### ideEstab.infoVlr.abono (Array)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `anoBase` | string | Ano base do abono |

### ideEstab.infoVlr.idePeriodo (Array - até 999 períodos)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `perRef` | string | Período referência (YYYY-MM) |

#### idePeriodo.baseCalculo

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `vrBcCpMensal` | string | Base cálculo CP mensal |
| `vrBcCp13` | string | Base cálculo 13º |

#### idePeriodo.baseCalculo.infoAgNocivo

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `grauExp` | string | Grau de exposição (1-4) |

#### idePeriodo.infoFGTS

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `vrBcFGTSProcTrab` | string | Base FGTS processo trabalhista |
| `vrBcFGTSSefip` | string | Base FGTS SEFIP |
| `vrBcFGTSDecAnt` | string | Base FGTS declarações anteriores |

#### idePeriodo.baseMudCateg (se mudança categoria)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `codCateg` | string | Código categoria anterior |
| `vrBcCPrev` | string | Base cálculo previdência |

#### idePeriodo.infoInterm (se codCateg=111)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `dia` | string | Dia trabalhado |
| `hrsTrab` | string | Horas trabalhadas |

---

## 6️⃣ STEP 6: infoBaseTrib (Bases e Tributos) - LEGADO

**Arquivo**: `Step6BaseTributos.js`
**Nota**: Dados agora estão em `infoContr.ideEstab.infoVlr`

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `periodos` | array | Array de períodos (compatibilidade) |

---

## 7️⃣ STEP 7: validacao

**Arquivo**: `Step7Validation.js`

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `errors` | array | Lista de erros de validação |
| `warnings` | array | Lista de avisos |
| `isValid` | boolean | Formulário válido? |

---

## 8️⃣ STEP 8: xmlGerado

**Arquivo**: `Step8XMLGeneration.js`

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `xmlGerado` | string | XML gerado (null se não gerado) |

---

## 📊 TIPOS DE CONTRATO (tpContr)

| Valor | Descrição |
|-------|-----------|
| 1 | Trabalhador com vínculo formalizado, sem alteração nas datas |
| 2 | Trabalhador com vínculo formalizado, com alteração na data de admissão |
| 3 | Trabalhador com vínculo formalizado, com inclusão/alteração de data de desligamento |
| 4 | Trabalhador com vínculo formalizado, com alteração nas datas de admissão e desligamento |
| 5 | Trabalhador com reconhecimento de vínculo |
| 6 | Empregado doméstico com reconhecimento de vínculo |
| 7 | Trabalhador avulso ou TSVE com reconhecimento de trabalho |
| 8 | Responsabilidade indireta |
| 9 | Trabalhador cujo vínculo/contrato de trabalho foi unificado |

---

## 📊 CÓDIGO DE CATEGORIA (codCateg) - PRINCIPAIS

| Código | Descrição |
|--------|-----------|
| 101 | Empregado Geral CLT |
| 102 | Trabalhador Rural Pequeno Prazo |
| 103 | Aprendiz |
| 104 | Doméstico |
| 105 | Contrato Lei 9.601/98 |
| 106 | Trabalho Temporário Lei 6.019/74 |
| 107 | Trabalhador não vinculado RGPS |
| 111 | Contrato Intermitente |
| 201 | Avulso Portuário |
| 202 | Avulso Não Portuário |
| 301-309 | Servidores Públicos |
| 701-771 | Contribuintes Individuais (TSVE) |
| 901-905 | Outros (TSVE) |

---

## 📝 RESUMO CAMPOS OBRIGATÓRIOS S-2500

| Campo | Seção | Step |
|-------|-------|------|
| `indRetif` | ideEvento | 1 |
| `tpAmb` | ideEvento | 1 |
| `procEmi` | ideEvento | 1 |
| `verProc` | ideEvento | 1 |
| `tpInsc` | ideEmpregador | 2 |
| `nrInsc` | ideEmpregador | 2 |
| `origem` | infoProcesso | 3 |
| `nrProcTrab` | infoProcesso | 3 |
| `cpfTrab` | ideTrab | 4 |
| `nmTrab` | ideTrab | 4 |
| `tpContr` | infoContr | 5 |
| `indContr` | infoContr | 5 |
| `codCateg` | infoContr | 5 |
| `ideEstab.tpInsc` | infoContr | 5 |
| `ideEstab.nrInsc` | infoContr | 5 |
| `infoVlr.compIni` | infoContr | 5 |
| `infoVlr.compFim` | infoContr | 5 |
| `infoVlr.indReperc` | infoContr | 5 |

---

*Documento gerado automaticamente - Sistema eSocial S-2500*
*RealizandoPrev - Janeiro 2026*
