# CAMPOS S-2501 - REVISADO COMPLETO

## Visão Geral
Este documento lista **TODOS** os campos do evento S-2501 (Informações dos Tributos Decorrentes de Processo Trabalhista) implementados no sistema.

**Arquivo fonte**: `frontend/src/MainForm.js` (4931 linhas)

---

## 📋 Estrutura de Abas

O formulário S-2501 está organizado em **13 abas**:

| # | Key | Label | Descrição |
|---|-----|-------|-----------|
| 1 | empregador | Empregador | Identificação do Empregador |
| 2 | processo | Processo | Informações do Processo |
| 3 | trabalhador | Trabalhador | Identificação do Trabalhador |
| 4 | calculos | Cálculos de Tributos | Cálculos e parcelamentos |
| 5 | ir | Imposto de Renda / Moléstia Grave | IRRF e deduções |
| 6 | rra | RRA | Rendimentos Recebidos Acumuladamente |
| 7 | isentos | Rendimentos Isentos | Isenção 0561 |
| 8 | deducoes | Deduções | Deduções de dependentes |
| 9 | pensao | Pensão Alimentícia | Pensões |
| 10 | naoRetencao | Proc. Não Retenção | Processos não retenção |
| 11 | dependentes | Dependentes | Dependentes não cadastrados |
| 12 | certificado | 🔐 Certificado Digital | Gestão de certificados |
| 13 | repos | Repositório WebService | Consultas SERPRO |

---

## 🏢 ABA 1: EMPREGADOR (ideEmpregador)

| Campo | Name | Tipo | MaxLength | Descrição | Obrigatório |
|-------|------|------|-----------|-----------|-------------|
| Tipo de Inscrição | tplnsc | Select | - | 1=CNPJ, 2=CPF | ✅ |
| Número de Inscrição | nrinsc | Input | dinâmico | CNPJ/CPF do empregador | ✅ |
| Código CNAE | codCNAE | Input | 9 | Código CNAE | ✅ |
| Natureza Jurídica | natJur | Input | 5 | Natureza Jurídica | ✅ |
| Alíquota FAE | fae_id | Select | - | Lista de FAEs do banco | ✅ |
| Ajuste GILRAT {ano} | {ano} | Input | - | Ajuste GILRAT por ano (dinâmico) | ❌ |

---

## 📄 ABA 2: PROCESSO (evtContProc)

| Campo | Name | Tipo | MaxLength | Descrição | Obrigatório |
|-------|------|------|-----------|-----------|-------------|
| Tipo de Processo | tpProc | Select | - | 1=Judicial, 2=CCP/NINTER | ✅ |
| Número do Processo | nrProcTrab | Input | 25 | Número do processo trabalhista | ✅ |
| Mês e Ano de Pagamento | perApurPgto | Input | 22 | Período de apuração | ✅ |
| Início | perprocini | Input | 7 | Período inicial (mm/aaaa) | ✅ |
| Fim | perprocfim | Input | 7 | Período final (mm/aaaa) | ✅ |
| Sequencial | ideSeqProc | Input | 3 | Sequencial do processo | ✅ |
| Observação | obs | TextArea | 999 | Observações do processo | ❌ |

---

## 👤 ABA 3: TRABALHADOR (ideTrab)

| Campo | Name | Tipo | MaxLength | Descrição | Obrigatório |
|-------|------|------|-----------|-----------|-------------|
| CPF do Trabalhador | cpfTrab | Input | 14 | CPF formatado | ✅ |

**Campos de controle (hidden):**
| Campo | Descrição |
|-------|-----------|
| has_installment | Habilitar parcelamento |
| installment_type | Tipo: cpc916, judicial |
| num_installments | Número de parcelas |
| manual_entry_mode | Modo manual: sim/nao |

---

## 💰 ABA 4: CÁLCULOS DE TRIBUTOS (calculoTributos)

### Opção por Lançamentos Manuais
| Campo | Tipo | Valores |
|-------|------|---------|
| manualEntryMode | Button | 'sim' ou 'nao' |

### Opções de Parcelamento
| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Habilitar Parcelamento | hasInstallment | Checkbox | Ativar parcelamento |
| Tipo de Parcelamento | installmentType | Select | cpc916, judicial |
| Número de Parcelas | numInstallments | Input (number) | Só para judicial |

### Ajustes GILRAT por Ano
| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Ajuste GILRAT {ano} | gilratAdjustments[ano] | Input | Percentual por ano |

### Campos por Período (calculoTributos[index])
| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| Período | perRef | Input | - | Readonly - mm/aaaa |
| BC CP Mensal | vrBcCpMensal | Input | 14 | Base cálculo CP mensal |
| INSS SAL | vrinss | Input | 14 | INSS salário |
| BC CP 13° | vrBcCp13 | Input | 14 | Base cálculo CP 13º |
| INSS 13° | vrinss13 | Input | 14 | INSS 13º |

### infoCRContrib (Contribuições - Modo Manual)
| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| Receita | tpCR | Input | 6 | Código receita (datalist) |
| Descrição da Receita | descrRec | TextArea | 150 | Descrição (readonly) |
| Valor | vrCR | Input | 17 | Valor da contribuição |

---

## 💵 ABA 5: IMPOSTO DE RENDA / MOLÉSTIA GRAVE

### infoCRIRRF (array - múltiplos)
| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Código da Receita | tpCR | Select | 593656, 056152, 188951 |
| Valor do Imposto de Renda | vrCR | Input | Valor IRRF |
| Valor do IR 13º | vrCR13 | Input | Valor IRRF 13º |

**Opções tpCR:**
- `593656` - IRRF - Decisão da Justiça do Trabalho
- `056152` - IRRF - CCP/NINTER  
- `188951` - IRRF - RRA

### infoIR (array - múltiplos)
| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| Rendimento Tributável | vrRendTrib | Input | 17 | Rendimento tributável |
| Rendimento Tributável 13° | vrRendTrib13 | Input | 17 | Rendimento tributável 13º |
| Moléstia Grave | vrRendMoleGrave | Input | 17 | Valor moléstia grave |
| Moléstia Grave 13° | vrRendMoleGrave13 | Input | 17 | Valor moléstia grave 13º |
| Isenção 65 anos | vrRendIsen65 | Input | 17 | Isenção idoso |
| Isenção 65 anos 13° | vrRendIsen65Dec | Input | 17 | Isenção idoso 13º |
| Juros de Mora | vrJurosMora | Input | 17 | Juros de mora |
| Juros de Mora 13° | vrJurosMora13 | Input | 17 | Juros de mora 13º |
| Previdência Oficial | vrPrevOficial | Input | 17 | Previdência oficial |
| Previdência Oficial 13° | vrPrevOficial13 | Input | 17 | Previdência oficial 13º |
| Outros Rendimentos Isentos | vlrRendIsenNTrib | Input | 17 | Outros isentos |
| Descrição Outros Rendimentos | descRedimentolsenNTrib | TextArea | - | Descrição |

### infoIRComplem (Moléstia Grave)
| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| Data do Laudo | dtLaudo | Input | 10 | Data laudo médico |

---

## 📈 ABA 6: RRA (infoRRA)

| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Descrição | descRRA | Input | Descrição RRA |
| Número de Meses | qtdMesesRRA | Input | Quantidade meses |

### despProcJud (Despesas Processuais)
| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Custas Judiciais | vlrDespCustas | Input | Valor custas |
| Honorários Advocatícios | vlrDespAdvogados | Input | Valor honorários |

### ideAdv (Identificação do Advogado)
| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| Tipo de Inscrição | tplnsc | Select | - | 1=CNPJ, 2=CPF |
| Número de Inscrição | nrlnsc | Input | dinâmico | CNPJ/CPF advogado |
| Valor | vlrAdv | Input | - | Valor honorários |

---

## 🔓 ABA 7: RENDIMENTOS ISENTOS (rendIsen0561)

| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Diárias | vlrDiarias | Input | Valor diárias |
| Ajuda de Custo | vlrAjudaCusto | Input | Valor ajuda custo |
| Ind. Rescisão Contrato | vlrindResContrato | Input | Indenização rescisão |
| Abono Pecuniário | vlrAbonoPec | Input | Valor abono pecuniário |
| Auxílio Moradia | vlrAuxMoradia | Input | Valor auxílio moradia |

---

## 📉 ABA 8: DEDUÇÕES (dedDepen - array)

| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| Tipo de Rendimento | tpRend | Select | - | 11=Mensal, 12=13º |
| CPF do Dependente | cpfDep | Input | 14 | CPF formatado |
| Valor da Dedução | vlrDeducao | Input | - | Valor dedução |

---

## 💍 ABA 9: PENSÃO ALIMENTÍCIA (penAlim - array)

| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| Tipo de Rendimento | tpRend | Select | - | 11, 12, 18, 79 |
| CPF do Dependente | cpfDep | Input | 14 | CPF beneficiário |
| Valor da Pensão | vlrPensao | Input | - | Valor pensão |

**Opções tpRend:**
- `11` - Remuneração Mensal
- `12` - 13º Salário
- `18` - RRA
- `79` - Rendimento Isento ou Não Tributável

---

## 🚫 ABA 10: PROC. NÃO RETENÇÃO

### infoProcRet
| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| Tipo de Processo | tpProcRet | Select | - | 1=Admin, 2=Judicial |
| Número do Processo | nrProcRet | Input | 20/25 | Número processo |
| Código de Suspensão | codSusp | Input | 14 | Código suspensão |

### infoValores
| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Indicador de Apuração | indApuracao | Select | 1=Mensal, 2=Anual |
| Valor Não Retido | vlrNRetido | Input | Valor não retido |
| Depósito Judicial | vlrDepJud | Input | Valor depósito judicial |
| Valor Comp. Ano Calendário | vlrCmpAnoCal | Input | Compensação ano atual |
| Valor Comp. Ano Anterior | vlrCmpAnoAnt | Input | Compensação ano anterior |
| Valor Rendimento Suspenso | vlrRendSusp | Input | Rendimento suspenso |

### dedSusp (array - Deduções Suspensas)
| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Tipo de Dedução | indTpDeducao | Select | 1, 5, 7 |
| Valor da Dedução Suspensa | vlrDedSusp | Input | Valor dedução |

**Opções indTpDeducao:**
- `1` - Previdência Oficial
- `5` - Pensão Alimentícia
- `7` - Dependentes

### benefPen (array - Beneficiários da Pensão)
| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| CPF do Dependente | cpfDep | Input | 14 | CPF beneficiário |
| Valor da Dependência Suspensa | vlrDepenSusp | Input | - | Valor suspensa |

---

## 👶 ABA 11: DEPENDENTES (infoDep - array em infoIRComplem)

| Campo | Name | Tipo | MaxLength | Descrição |
|-------|------|------|-----------|-----------|
| CPF do Dependente | cpfDep | Input | 14 | CPF dependente |
| Data de Nascimento | dtNascto | Input | 10 | Data nascimento |
| Nome | nome | Input | - | Nome completo |
| Dependente IRRF | depIRRF | Select | - | S=Sim |
| Tipo de Dependente | tpDep | Select | - | Lista tipoDepenData |
| Descrição | descrDep | TextArea | - | Descrição (readonly) |

---

## 🔐 ABA 12: CERTIFICADO DIGITAL

**Componente**: `<CertificadoManager />`

| Funcionalidade | Descrição |
|----------------|-----------|
| Upload A1 | Upload certificado .pfx |
| Visualização | Ver certificados cadastrados |
| Validação | Verificar validade |
| Exclusão | Remover certificado |

---

## 🔄 ABA 13: REPOSITÓRIO WEBSERVICE

**Componente**: `<ReposWebService />`

| Funcionalidade | Descrição |
|----------------|-----------|
| Consultas SERPRO | Histórico de envios |
| Protocolos | Números de protocolo |
| Respostas | XMLs de retorno |

---

## 🎛️ MODAL: OPÇÕES FPAS (fpasOptions)

| Campo | Name | Tipo | Descrição |
|-------|------|------|-----------|
| Cooperativa | coop | Button S/N | É cooperativa? |
| Rural (Folha de Pagamento) | ccp | Button S/N | Folha rural? |
| Agroindústria (Dec. 1.146) | agro | Button S/N | É agroindústria? |
| Setor de Atividade | setor | Button | industria, comercio |

---

## 📊 RESUMO QUANTITATIVO POR SEÇÃO

| Seção | Campos | Tipo |
|-------|--------|------|
| ideEmpregador | 5 + dinâmicos | Objeto |
| evtContProc | 7 | Objeto |
| ideTrab | 1 + 4 controle | Objeto |
| calculoTributos | 5 por período | Array |
| infoCRContrib | 3 por item | Array (manual) |
| infoCRIRRF | 3 por item | Array |
| infoIR | 12 por item | Array |
| infoIRComplem | 1 + array | Objeto |
| infoRRA | 2 | Objeto |
| despProcJud | 2 | Objeto |
| ideAdv | 3 | Objeto |
| rendIsen0561 | 5 | Objeto |
| dedDepen | 3 por item | Array |
| penAlim | 3 por item | Array |
| infoProcRet | 3 | Objeto |
| infoValores | 6 | Objeto |
| dedSusp | 2 por item | Array |
| benefPen | 2 por item | Array |
| infoDep | 6 por item | Array |
| fpasOptions | 4 | Modal |
| parcelamentos | N/A | Array (calculado) |
| **TOTAL BASE** | **~75 campos** | - |

---

## 🔢 CAMPOS CALCULADOS (handleInputChange)

Campos com formatação automática de moeda:
- vrBcCpMensal, vrinss, vrBcCp13, vrinss13
- vrCR, vrCR13
- vrRendTrib, vrRendTrib13
- vrRendMoleGrave, vrRendMoleGrave13
- vrRendIsen65, vrRendIsen65Dec
- vrPrevOficial, vrPrevOficial13
- vrJurosMora, vrJurosMora13
- vlrRendIsenNTrib
- vlrDespCustas, vlrDespAdvogados, vlrAdv
- vlrDiarias, vlrAjudaCusto, vlrindResContrato, vlrAbonoPec, vlrAuxMoradia
- vlrDeducao, vlrPensao
- vlrNRetido, vlrDepJud, vlrCmpAnoCal, vlrCmpAnoAnt, vlrRendSusp
- vlrDedSusp, vlrDepenSusp

---

## 📋 formData - ESTRUTURA COMPLETA

```javascript
{
    // Empregador
    ideEmpregador: { 
        tplnsc,         // Tipo Inscrição
        nrinsc,         // Número Inscrição
        codCNAE,        // CNAE
        natJur,         // Natureza Jurídica
        fae_id          // FAE
    },
    
    // Processo
    evtContProc: { 
        tpProc,         // Tipo Processo
        nrProcTrab,     // Número Processo
        perApurPgto,    // Período Apuração
        ideSeqProc,     // Sequencial
        obs,            // Observação
        perprocini,     // Início
        perprocfim      // Fim
    },
    
    // Trabalhador
    ideTrab: { 
        cpfTrab,        // CPF
        observacao 
    },
    
    // Cálculos (array de períodos)
    calculoTributos: [{
        perRef,         // Período
        vrBcCpMensal,   // BC CP Mensal
        vrinss,         // INSS Sal
        vrBcCp13,       // BC CP 13
        vrinss13,       // INSS 13
        infoCRContrib: [{  // Contribuições manuais
            tpCR,
            descrRec,
            vrCR
        }]
    }],
    
    // IRRF - Código Receita (array)
    infoCRIRRF: [{ 
        tpCR,           // 593656, 056152, 188951
        vrCR,           // Valor IR
        vrCR13          // Valor IR 13
    }],
    
    // Imposto de Renda (array)
    infoIR: [{ 
        vrRendTrib,           // Rend Tributável
        vrRendTrib13,         // Rend Tributável 13
        vrRendMoleGrave,      // Moléstia Grave
        vrRendMoleGrave13,    // Moléstia Grave 13
        vrRendIsen65,         // Isenção 65
        vrRendIsen65Dec,      // Isenção 65 13
        vrPrevOficial,        // Prev Oficial
        vrPrevOficial13,      // Prev Oficial 13
        vrJurosMora,          // Juros Mora
        vrJurosMora13,        // Juros Mora 13
        vlrRendIsenNTrib,     // Outros Isentos
        descRedimentolsenNTrib // Descrição
    }],
    
    // RRA
    infoRRA: { 
        descRRA,        // Descrição
        qtdMesesRRA     // Qtd Meses
    },
    
    // Despesas Processo
    despProcJud: { 
        vlrDespCustas,      // Custas
        vlrDespAdvogados    // Honorários
    },
    
    // Advogado
    ideAdv: { 
        tplnsc,         // Tipo Inscrição
        nrlnsc,         // Número
        vlrAdv          // Valor
    },
    
    // Rendimentos Isentos 0561
    rendIsen0561: { 
        vlrDiarias,         // Diárias
        vlrAjudaCusto,      // Ajuda Custo
        vlrindResContrato,  // Ind Rescisão
        vlrAbonoPec,        // Abono Pecuniário
        vlrAuxMoradia       // Auxílio Moradia
    },
    
    // Deduções Dependentes (array)
    dedDepen: [{ 
        tpRend,         // 11=Mensal, 12=13
        cpfDep,         // CPF
        vlrDeducao      // Valor
    }],
    
    // Pensão Alimentícia (array)
    penAlim: [{ 
        tpRend,         // 11, 12, 18, 79
        cpfDep,         // CPF
        vlrPensao       // Valor
    }],
    
    // Processo Não Retenção
    infoProcRet: { 
        tpProcRet,      // 1=Admin, 2=Judicial
        nrProcRet,      // Número
        codSusp         // Código Suspensão
    },
    
    // Valores Não Retidos
    infoValores: { 
        indApuracao,    // 1=Mensal, 2=Anual
        vlrNRetido,     // Não Retido
        vlrDepJud,      // Depósito Judicial
        vlrCmpAnoCal,   // Comp Ano Atual
        vlrCmpAnoAnt,   // Comp Ano Anterior
        vlrRendSusp     // Rend Suspenso
    },
    
    // Deduções Suspensas (array)
    dedSusp: [{
        indTpDeducao,   // 1, 5, 7
        vlrDedSusp      // Valor
    }],
    
    // Beneficiários Pensão (array)
    benefPen: [{
        cpfDep,         // CPF
        vlrDepenSusp    // Valor
    }],
    
    // Complemento IR / Moléstia
    infoIRComplem: { 
        dtLaudo,        // Data Laudo
        infoDep: [{     // Dependentes (array)
            cpfDep,
            dtNascto,
            nome,
            depIRRF,
            tpDep,
            descrDep
        }] 
    },
    
    // Parcelamentos (calculado)
    parcelamentos: []
}
```

---

*Documento REVISADO - Todos os campos verificados em MainForm.js (4931 linhas)*
*Sistema eSocial S-2500/S-2501*
*Última atualização: 2025*
