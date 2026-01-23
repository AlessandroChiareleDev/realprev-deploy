# Análise Completa do XSD S-2500 (evtProcTrab.xsd)

**Versão do Schema:** v_S_01_03_00  
**Evento:** S-2500 - Processo Trabalhista  
**Data da Análise:** 21/01/2026

---

## 📋 ÍNDICE

1. [Estrutura Geral do Evento](#1-estrutura-geral-do-evento)
2. [ideEvento](#2-ideevento)
3. [ideEmpregador](#3-ideempregador)
4. [ideResp](#4-ideresp)
5. [infoProcesso](#5-infoprocesso)
6. [ideTrab](#6-idetrab)
7. [infoContr](#7-infocontr)
8. [infoCompl](#8-infocompl)
9. [infoVinc](#9-infovinc)
10. [infoDeslig](#10-infodeslig)
11. [infoTerm](#11-infoterm)
12. [mudCategAtiv](#12-mudcategativ)
13. [unicContr](#13-uniccontr)
14. [ideEstab](#14-ideestab)
15. [infoVlr](#15-infovlr)
16. [idePeriodo](#16-ideperiodo)
17. [Regras de Negócio Globais](#17-regras-de-negócio-globais)

---

## 1. ESTRUTURA GERAL DO EVENTO

```
eSocial
└── evtProcTrab (Id: obrigatório)
    ├── ideEvento
    ├── ideEmpregador
    │   └── ideResp (condicional)
    ├── infoProcesso
    │   └── dadosCompl
    │       ├── infoProcJud (se origem=1)
    │       └── infoCCP (se origem=2)
    └── ideTrab
        └── infoContr (1-99)
            ├── infoCompl (se indContr=N)
            │   ├── remuneracao (0-99)
            │   ├── infoVinc (se tpContr≠6)
            │   │   ├── duracao
            │   │   ├── observacoes (0-99)
            │   │   ├── sucessaoVinc
            │   │   └── infoDeslig
            │   └── infoTerm (se tpContr=6)
            ├── mudCategAtiv (0-99)
            ├── unicContr (0-99) 
            └── ideEstab
                └── infoVlr
                    ├── abono (0-9)
                    └── idePeriodo (0-999)
                        ├── baseCalculo
                        │   └── infoAgNocivo
                        ├── infoFGTS
                        ├── baseMudCateg
                        └── infoInterm (0-31)
```

---

## 2. IDEEVENTO

**Tipo:** `T_ideEvento_trab`  
**Descrição:** Informações de identificação do evento

| Campo | Tipo | Obrigatório | Valores/Formato | Descrição |
|-------|------|-------------|-----------------|-----------|
| `indRetif` | `TS_indRetif` | **Sim** | `1` = Original, `2` = Retificação | Indicativo de retificação |
| `nrRecibo` | `TS_nrRecibo` | Não | String (23-40 chars) | Número do recibo do arquivo a ser retificado. **Obrigatório se indRetif = 2** |
| `tpAmb` | `TS_tpAmb` | **Sim** | `1` = Produção, `2` = Produção restrita | Tipo de ambiente |
| `procEmi` | `TS_procEmi` | **Sim** | `1` = App empregador, `2` = App governamental, `3` = Web Empregador, `4` = Web Governo, `22` = App dispositivo móvel | Processo de emissão |
| `verProc` | `TS_verProc` | **Sim** | String (1-20 chars) | Versão do processo de emissão |

---

## 3. IDEEMPREGADOR

**Descrição:** Informações de identificação do empregador ou contribuinte  
**Chave Grupo:** `{tpInsc*}, {nrInsc*}`

| Campo | Tipo | Obrigatório | Valores/Formato | Descrição |
|-------|------|-------------|-----------------|-----------|
| `tpInsc` | `TS_tpInsc_1_2` | **Sim** | `1` = CNPJ, `2` = CPF | Tipo de inscrição do empregador |
| `nrInsc` | `TS_nrInsc_8_11_14` | **Sim** | 8, 11 ou 14 dígitos | Número de inscrição conforme S-1000 |

---

## 4. IDERESP ⚠️ CONDICIONAL

**Descrição:** Identificação do contribuinte (responsável direto) em caso de responsabilidade indireta  
**Parent:** `ideEmpregador`

### CONDIÇÃO DE OBRIGATORIEDADE (CRÍTICO):

```
REGRAS DE OBRIGATORIEDADE DO ideResp:

✅ OBRIGATÓRIO (O):
   - Se ALGUM infoContr/tpContr = [8] (Responsabilidade indireta)

⚪ OPCIONAL (OC):
   - Se NENHUM infoContr/tpContr = [8] 
   - E ALGUM infoContr/tpContr = [6] (TSVE sem vínculo)

❌ NÃO INFORMAR (N):
   - Nos demais casos (quando não há tpContr = 6 nem 8)
```

| Campo | Tipo | Obrigatório | Valores/Formato | Descrição |
|-------|------|-------------|-----------------|-----------|
| `tpInsc` | `TS_tpInsc_1_2` | **Sim** | `1` = CNPJ, `2` = CPF | Tipo de inscrição do responsável direto |
| `nrInsc` | `TS_nrInsc_11_14` | **Sim** | 11 ou 14 dígitos | Número de inscrição do responsável direto |
| `dtAdmRespDir` | `xs:date` | Condicional | AAAA-MM-DD | Data de admissão no responsável direto. **NÃO informar se matRespDir preenchido** |
| `matRespDir` | `TS_matricula` | Condicional | String (1-30 chars) | Matrícula no empregador de origem (responsável direto) |

### Validações de nrInsc:
- Se `tpInsc = 1` (CNPJ): 14 dígitos, raiz diferente de ideEmpregador/nrInsc
- Se `tpInsc = 2` (CPF): diferente do CPF do trabalhador e do empregador PF

---

## 5. INFOPROCESSO

**Descrição:** Informações do processo judicial ou demanda CCP/NINTER  
**Chave Grupo:** `{nrProcTrab*}`

| Campo | Tipo | Obrigatório | Valores/Formato | Descrição |
|-------|------|-------------|-----------------|-----------|
| `origem` | `TS_origem` | **Sim** | `1` = Processo judicial, `2` = Demanda CCP/NINTER | Origem do processo |
| `nrProcTrab` | `TS_nrProcTrab` | **Sim** | 15 ou 20 dígitos | Número do processo/ata |
| `obsProcTrab` | `TS_texto_999` | Não | String (1-999 chars) | Observações do processo |

### Validação de nrProcTrab:
- Se `origem = 1`: **20 dígitos** (processo judicial válido)
- Se `origem = 2`: **15 dígitos** (demanda CCP/NINTER)

---

### 5.1 DADOSCOMPL > INFOPROCJUD (se origem = 1)

**Condição:** `O` se `origem = 1`, `N` nos demais casos

| Campo | Tipo | Obrigatório | Valores/Formato | Descrição |
|-------|------|-------------|-----------------|-----------|
| `dtSent` | `xs:date` | **Sim** | AAAA-MM-DD | Data da decisão/homologação (≤ data atual) |
| `ufVara` | `TS_uf` | **Sim** | 2 chars (ex: SP, RJ) | UF da Vara |
| `codMunic` | `TS_codMunic` | **Sim** | 7 dígitos | Código do município (IBGE) |
| `idVara` | integer | **Sim** | 1-4 dígitos | Código da Vara |

---

### 5.2 DADOSCOMPL > INFOCCP (se origem = 2)

**Condição:** `O` se `origem = 2`, `N` nos demais casos

| Campo | Tipo | Obrigatório | Valores/Formato | Descrição |
|-------|------|-------------|-----------------|-----------|
| `dtCCP` | `xs:date` | **Sim** | AAAA-MM-DD | Data do acordo CCP/NINTER (≤ data atual) |
| `tpCCP` | Enum | **Sim** | `1` = CCP empresa, `2` = CCP sindicato, `3` = NINTER | Âmbito do acordo |
| `cnpjCCP` | `TS_cnpj` | Condicional | 14 dígitos | CNPJ do sindicato. **Obrigatório e exclusivo se tpCCP = 2 ou 3** |

---

## 6. IDETRAB

**Descrição:** Informações do trabalhador  
**Chave Grupo:** `{cpfTrab*}, {ideSeqTrab*}`

| Campo | Tipo | Obrigatório | Valores/Formato | Descrição |
|-------|------|-------------|-----------------|-----------|
| `cpfTrab` | `TS_cpfTrab` | **Sim** | 11 dígitos | CPF do trabalhador |
| `nmTrab` | `TS_nmTrab` | Condicional | String (2-70 chars) | Nome do trabalhador |
| `dtNascto` | `TS_dtNascto` | Condicional | AAAA-MM-DD | Data de nascimento |
| `ideSeqTrab` | positive integer | Condicional | 1-3 dígitos (1-999) | Sequencial para múltiplos S-2500 |

### CONDIÇÕES DE OBRIGATORIEDADE:

```
nmTrab e dtNascto:
✅ OBRIGATÓRIO: Se NÃO existir contrato com indContr = [S]
   (ou seja, todos os contratos são novos)

ideSeqTrab:
⚪ Usar quando enviar mesmo processo em múltiplos S-2500 para mesmo CPF
❌ NÃO pode ser informado se TODOS contratos tiverem indContr = [S]
```

---

## 7. INFOCONTR ⚠️ SEÇÃO CRÍTICA

**Descrição:** Informações do contrato de trabalho  
**Chave Grupo:** `{matricula}, {codCateg}, {dtInicio}`  
**Ocorrências:** 1 a 99

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `tpContr` | Enum | **Sim** | 1-9 | Tipo de contrato (ver tabela abaixo) |
| `indContr` | `TS_sim_nao` | **Sim** | S/N | Contrato existe no S-2190/S-2200/S-2300? |
| `dtAdmOrig` | `xs:date` | Cond. | AAAA-MM-DD | Data de admissão original |
| `indReint` | `TS_sim_nao` | Cond. | S/N | Indicativo de reintegração |
| `indCateg` | `TS_sim_nao` | **Sim** | S/N | Houve mudança de categoria? |
| `indNatAtiv` | `TS_sim_nao` | **Sim** | S/N | Houve mudança de natureza da atividade? |
| `indMotDeslig` | `TS_sim_nao` | **Sim** | S/N | Houve mudança de motivo de desligamento? |
| `matricula` | `TS_matricula` | Cond. | String (1-30) | Matrícula do trabalhador |
| `codCateg` | `TS_codCateg` | Cond. | 3 dígitos | Código da categoria (Tabela 01) |
| `dtInicio` | `xs:date` | Cond. | AAAA-MM-DD | Data início TSVE |

### VALORES DE tpContr (Tipo de Contrato):

| Valor | Descrição |
|-------|-----------|
| `1` | Vínculo formalizado no eSocial, sem alteração nas datas de admissão/desligamento |
| `2` | Vínculo formalizado no eSocial, com alteração na data de admissão |
| `3` | Vínculo formalizado no eSocial, com inclusão/alteração de data de desligamento |
| `4` | Vínculo formalizado no eSocial, com alteração na admissão E desligamento |
| `5` | Empregado com reconhecimento de vínculo |
| `6` | TSVE sem reconhecimento de vínculo empregatício |
| `7` | Vínculo formalizado em período anterior ao eSocial |
| `8` | Responsabilidade indireta |
| `9` | Unicidade contratual (vínculos unificados) |

---

### 7.1 CONDIÇÕES DE OBRIGATORIEDADE - CAMPOS CRÍTICOS

#### 📌 dtAdmOrig (Data de Admissão Original)

```
✅ OBRIGATÓRIO: Se tpContr = [2, 4]
   (alteração na data de admissão)

Validação adicional:
- Se tpContr = [2, 4], deve ser DIFERENTE da dtAdm/dtExercicio em S-2200
- Deve ser posterior à data de nascimento
```

#### 📌 indReint (Indicativo de Reintegração)

```
✅ OBRIGATÓRIO e EXCLUSIVO: Se tpContr ≠ [6] E indContr = [S]
   (vínculo existente que não é TSVE)

❌ NÃO INFORMAR: nos demais casos

Se indReint = [S]:
- Deve existir evento S-2298 (reintegração) para a matrícula
- Com nrProcTrab igual ao informado neste evento
```

#### 📌 indContr (Contrato existe no eSocial?)

```
Validações:
- Deve ser [N] se grupo ideResp foi informado
- Deve ser [S] se tpContr = [1, 2, 3, 4]
- Somente pode haver UM contrato com valor [N]
```

#### 📌 matricula ⚠️ CRÍTICO

```
✅ OBRIGATÓRIO se indContr = [S]:
   - Deve corresponder a matrícula existente no RET
   - Exceto TSVE cadastrado antes da versão S-1.0

⚪ CRIAR NOVA se indContr = [N]:
   - Criar nova matrícula para o trabalhador
   - Não pode conter 'eSocial' nas 7 primeiras posições

📍 Se tpContr = [9] (unicidade):
   - Deve ser a matrícula que incorporará as demais
```

#### 📌 codCateg (Código de Categoria)

```
✅ OBRIGATÓRIO e EXCLUSIVO:
   - Se indContr = [N]
   - OU se campo matricula NÃO estiver preenchido

Validações por tipo:
- Se matricula não preenchido: igual à categoria do S-2300
- Se indContr = [N] e tpContr ≠ [6]: categoria compatível com S-2200
- Se indContr = [N] e tpContr = [6]: categoria compatível com S-2300
```

#### 📌 dtInicio (Data de Início TSVE)

```
✅ OBRIGATÓRIO e EXCLUSIVO:
   - Se (tpContr = [6] E indContr = [N])
   - OU se campo matricula NÃO estiver preenchido

Validação:
- Deve ser posterior à data de nascimento
- Se matricula não preenchido: igual à dtInicio do S-2300
```

---

## 8. INFOCOMPL

**Descrição:** Informações complementares do contrato  
**Parent:** `infoContr`

### CONDIÇÃO DE OBRIGATORIEDADE:

```
✅ OBRIGATÓRIO (O): Se indContr = [N]
❌ NÃO INFORMAR (N): Se indContr = [S]
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `codCBO` | `TS_cbo` | Cond. | 6 dígitos | CBO. **Obrigatório se codCateg ≠ [901, 903, 904]** |
| `natAtividade` | `TS_natAtividade` | Cond. | 1 = Urbano, 2 = Rural | Natureza da atividade |

### natAtividade - REGRAS:

```
✅ OBRIGATÓRIO: Se codCateg = [1XX, 2XX, 3XX, 731, 734, 738] ou [401] com categOrig compatível
❌ NÃO INFORMAR: Se codCateg = [721, 722, 771, 901]

Valores fixos:
- Se codCateg = [104] → deve ser [1] (Urbano)
- Se codCateg = [102] → deve ser [2] (Rural)
```

---

### 8.1 REMUNERACAO (0-99)

**Descrição:** Informações de remuneração e periodicidade  
**Chave Grupo:** `{dtRemun}`

#### CONDIÇÃO DE OBRIGATORIEDADE:

```
❌ NÃO INFORMAR (N): Se tpContr ≠ [6] E tpRegTrab = [2] (estatutário)

✅ OBRIGATÓRIO (O): 
   - Se tpContr ≠ [6] E tpRegTrab = [1] (CLT)
   - OU Se codCateg = [721, 722, 771]

⚪ OPCIONAL (OC): nos demais casos
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `dtRemun` | `xs:date` | **Sim** | AAAA-MM-DD | Data de vigência |
| `vrSalFx` | `TS_vrSalFx` | **Sim** | Decimal | Salário fixo (0 se undSalFixo=7) |
| `undSalFixo` | `TS_undSalFixo` | **Sim** | 1-7 | Unidade de salário |
| `dscSalVar` | `TS_texto_999` | Cond. | String | Descrição salário variável. **Obrigatório se undSalFixo = [6, 7]** |

### Valores de undSalFixo:

| Valor | Descrição |
|-------|-----------|
| 1 | Por hora |
| 2 | Por dia |
| 3 | Por semana |
| 4 | Por quinzena |
| 5 | Por mês |
| 6 | Por tarefa |
| 7 | Não aplicável |

---

## 9. INFOVINC

**Descrição:** Informações sobre o vínculo trabalhista  
**Parent:** `infoCompl`

### CONDIÇÃO DE OBRIGATORIEDADE:

```
✅ OBRIGATÓRIO (O): Se tpContr ≠ [6] (não é TSVE)
❌ NÃO INFORMAR (N): Se tpContr = [6]
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `tpRegTrab` | `TS_tpRegTrab` | **Sim** | 1 = CLT, 2 = Estatutário | Regime trabalhista |
| `tpRegPrev` | `TS_tpRegPrev_1_2_3` | **Sim** | 1 = RGPS, 2 = RPPS, 3 = RPPS + RGPS | Regime previdenciário |
| `dtAdm` | `xs:date` | **Sim** | AAAA-MM-DD | Data de admissão |
| `tmpParc` | `TS_tmpParc` | Cond. | 0 = Não, 1 = Limite CLT, 2 = Até 25h, 3 = Até 30h | Contrato tempo parcial |

### tmpParc - CONDIÇÃO:

```
✅ OBRIGATÓRIO e EXCLUSIVO: Se tpRegTrab = [1] (CLT)
❌ NÃO INFORMAR: Se tpRegTrab = [2]

Restrições:
- Valor [1] só é válido se codCateg = [104]
- Valores [2, 3] NÃO são válidos se codCateg = [104]
```

---

### 9.1 DURACAO

**Descrição:** Duração do contrato de trabalho  
**Parent:** `infoVinc`

#### CONDIÇÃO:

```
✅ OBRIGATÓRIO (O): Se tpRegTrab = [1] (CLT)
❌ NÃO INFORMAR (N): Se tpRegTrab = [2]
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `tpContr` | `TS_tpContr` | **Sim** | 1 = Prazo indeterminado, 2 = Prazo determinado (dias), 3 = Prazo determinado (ato/fato) | Tipo do contrato |
| `dtTerm` | `TS_dtTerm` | Cond. | AAAA-MM-DD | Data término. **Obrigatório se tpContr = [2]** |
| `clauAssec` | `TS_sim_nao` | Cond. | S/N | Cláusula assecuratória. **Obrigatório se tpContr = [2, 3]** |
| `objDet` | `TS_objDet` | Cond. | String (1-255) | Objeto determinante. **Obrigatório e exclusivo se tpContr = [3]** |

---

### 9.2 SUCESSAOVINC

**Descrição:** Informações de sucessão de vínculo  
**Parent:** `infoVinc`  
**Condição:** Opcional

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `tpInsc` | Enum | **Sim** | 1 = CNPJ, 2 = CPF, 5 = CGC, 6 = CEI | Tipo inscrição empregador anterior |
| `nrInsc` | String | **Sim** | 8-14 dígitos | Número de inscrição |
| `matricAnt` | `TS_matricula` | Cond. | String (1-30) | Matrícula anterior. **Obrigatória se dtTransf ≥ 2024-04-22** |
| `dtTransf` | `xs:date` | **Sim** | AAAA-MM-DD | Data da transferência |

---

## 10. INFODESLIG

**Descrição:** Informações do desligamento  
**Parent:** `infoVinc`

### CONDIÇÃO DE OBRIGATORIEDADE:

```
✅ OBRIGATÓRIO (O): Se tpContr ≠ [8]
⚪ OPCIONAL (OC): Se tpContr = [8] (responsabilidade indireta)
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `dtDeslig` | `xs:date` | **Sim** | AAAA-MM-DD | Data desligamento (≤ data atual + 10 dias) |
| `mtvDeslig` | String | **Sim** | 2 dígitos | Motivo desligamento (Tabela 19) |
| `dtProjFimAPI` | `xs:date` | Não | AAAA-MM-DD | Data término aviso prévio indenizado |
| `pensAlim` | `TS_pensAlim` | Cond. | 0 = Não há, 1 = %, 2 = Valor, 3 = % e Valor | Pensão alimentícia |
| `percAliment` | `TS_percAliment` | Cond. | Decimal | Percentual pensão |
| `vrAlim` | `TS_vrAlim` | Cond. | Decimal | Valor pensão |

### pensAlim - CONDIÇÃO:

```
✅ OBRIGATÓRIO e EXCLUSIVO: Se tpRegTrab = [1] (CLT)

⚪ OPCIONAL: Se (dtSent ou dtCCP) < 2024-01-22
```

---

## 11. INFOTERM

**Descrição:** Informações de término de TSVE  
**Parent:** `infoCompl`

### CONDIÇÃO DE OBRIGATORIEDADE:

```
⚪ OPCIONAL (OC): Se tpContr = [6] (TSVE)
❌ NÃO INFORMAR (N): Se tpContr ≠ [6]
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `dtTerm` | `xs:date` | **Sim** | AAAA-MM-DD | Data do término |
| `mtvDesligTSV` | Enum | Cond. | 01-06, 99 | Motivo desligamento TSV. **Obrigatório e exclusivo se codCateg = [721]** |

### Valores mtvDesligTSV:

| Valor | Descrição |
|-------|-----------|
| 01 | Exoneração sem justa causa |
| 02 | Término de mandato sem recondução |
| 03 | Exoneração a pedido |
| 04 | Exoneração por culpa recíproca ou força maior |
| 05 | Morte |
| 06 | Exoneração por falência/encerramento |
| 99 | Outros |

---

## 12. MUDCATEGATIV (0-99)

**Descrição:** Mudança de categoria e/ou natureza da atividade reconhecida judicialmente  
**Parent:** `infoContr`  
**Chave Grupo:** `{dtMudCategAtiv}`

### CONDIÇÃO DE OBRIGATORIEDADE:

```
✅ OBRIGATÓRIO (O): Se indCateg = [S] OU indNatAtiv = [S]
❌ NÃO INFORMAR (N): nos demais casos
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `codCateg` | `TS_codCateg` | **Sim** | 3 dígitos | Nova categoria (diferente da original) |
| `natAtividade` | `TS_natAtividade` | Cond. | 1/2 | Nova natureza (diferente da original) |
| `dtMudCategAtiv` | `xs:date` | **Sim** | AAAA-MM-DD | Data da mudança |

---

## 13. UNICCONTR (0-99)

**Descrição:** Informações dos vínculos/contratos incorporados (unicidade contratual)  
**Parent:** `infoContr`  
**Chave Grupo:** `{matUnic}, {codCateg}, {dtInicio}`

### CONDIÇÃO DE OBRIGATORIEDADE:

```
✅ OBRIGATÓRIO (O): Se tpContr = [9] (unicidade contratual)
❌ NÃO INFORMAR (N): Se tpContr ≠ [9]
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `matUnic` | `TS_matricula` | Cond. | String (1-30) | Matrícula incorporada |
| `codCateg` | `TS_codCateg` | Cond. | 3 dígitos | Categoria incorporada |
| `dtInicio` | `xs:date` | Cond. | AAAA-MM-DD | Data início TSVE incorporado |

### REGRAS CONDICIONAIS:

```
📌 codCateg e dtInicio:
   ✅ OBRIGATÓRIO e EXCLUSIVO: Se matUnic NÃO preenchido
   
   Validação:
   - Deve ser igual a contrato S-2300 existente
   - Diferente do contrato principal do infoContr
```

---

## 14. IDEESTAB

**Descrição:** Identificação do estabelecimento responsável pelo pagamento  
**Parent:** `infoContr`

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `tpInsc` | `TS_tpInsc_EstabLot` | **Sim** | 1 = CNPJ, 3 = CAEPF, 4 = CNO | Tipo de inscrição |
| `nrInsc` | `TS_nrInsc_EstabLot` | **Sim** | 12-14 dígitos | Número de inscrição |

### VALIDAÇÕES tpInsc:

```
- Se ideEmpregador/tpInsc = [1] (CNPJ): deve ser [1, 4]
- Se ideEmpregador/tpInsc = [2] (CPF): deve ser [3, 4]
- Empregador doméstico: usar [3] (CAEPF)
```

### Regra especial empregador doméstico:
`nrInsc` = 9 primeiros dígitos do CPF + "00000"

---

## 15. INFOVLR

**Descrição:** Informações dos períodos e valores decorrentes de processo trabalhista  
**Parent:** `ideEstab`

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `compIni` | `TS_periodo_mensal` | **Sim** | AAAA-MM | Competência inicial |
| `compFim` | `TS_periodo_mensal` | **Sim** | AAAA-MM | Competência final |
| `indReperc` | Enum | **Sim** | 1-5 | Indicativo de repercussão |
| `indenSD` | `TS_sim` | Não | S | Indenização substitutiva seguro-desemprego |
| `indenAbono` | `TS_sim` | Não | S | Indenização substitutiva abono salarial |

### Valores de indReperc:

| Valor | Descrição |
|-------|-----------|
| 1 | Decisão com repercussão tributária e/ou FGTS com rendimentos em S-2501 |
| 2 | Decisão sem repercussão tributária ou FGTS |
| 3 | Repercussão exclusiva para IR com rendimentos em S-2501 |
| 4 | Repercussão exclusiva para IR com depósito judicial |
| 5 | Repercussão tributária e/ou FGTS com depósito judicial |

### Validações compIni:

```
- Se tpContr = [1, 3, 7, 8, 9]: ≥ mês/ano da admissão
- Se tpContr = [2, 4, 5]: = mês/ano da admissão (reconhecimento)
- Se tpContr = [6]: ≥ mês/ano do início TSVE
```

---

### 15.1 ABONO (0-9)

**Descrição:** Anos-base para indenização de abono salarial  
**Chave Grupo:** `{anoBase}`

```
✅ OBRIGATÓRIO (O): Se indenAbono = [S]
❌ NÃO INFORMAR (N): nos demais casos
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `anoBase` | integer | **Sim** | 4 dígitos (≥ 1900) | Ano-base |

---

## 16. IDEPERIODO ⚠️ CRÍTICO (0-999)

**Descrição:** Identificação do período das bases de cálculo  
**Parent:** `infoVlr`  
**Chave Grupo:** `{perRef}`

### CONDIÇÃO DE OBRIGATORIEDADE:

```
✅ OBRIGATÓRIO (O): Se indReperc = [1] ou [5]
   (com repercussão tributária/FGTS)
   
❌ NÃO INFORMAR (N): Se indReperc = [2, 3, 4]
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `perRef` | `TS_periodo_mensal` | **Sim** | AAAA-MM | Mês/ano de referência (entre compIni e compFim) |

---

### 16.1 BASECALCULO

**Descrição:** Bases de cálculo de contribuição previdenciária  
**Condição:** Opcional

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `vrBcCpMensal` | `TS_valorMonetario` | **Sim** | Decimal (≥ 0) | Base CP mensal |
| `vrBcCp13` | `TS_valorMonetario` | Não | Decimal (≥ 0) | Base CP 13º salário |

#### 16.1.1 INFOAGNOCIVO

**Descrição:** Grau de exposição a agentes nocivos  

```
✅ OBRIGATÓRIO (O): 
   - Se codCateg = [1XX, 2XX, 3XX, 731, 734, 738]
   - OU Se codCateg = [4XX] com categOrig compatível
❌ NÃO INFORMAR (N): nos demais casos
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `grauExp` | `TS_grauExp` | **Sim** | 1 = Não enseja, 2 = FAE15_12%, 3 = FAE20_09%, 4 = FAE25_06% | Grau de exposição |

---

### 16.2 INFOFGTS

**Descrição:** Bases de cálculo de FGTS (valores históricos)  
**Condição:** Opcional

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `vrBcFGTSProcTrab` | `TS_valorMonetario` | **Sim** | Decimal (≥ 0) | BC FGTS não declarada |
| `vrBcFGTSSefip` | `TS_valorMonetario_positivo` | Não | Decimal (> 0) | BC FGTS declarada só em SEFIP |
| `vrBcFGTSDecAnt` | `TS_valorMonetario_positivo` | Não | Decimal (> 0) | BC FGTS declarada no eSocial não recolhida |

**Validação vrBcFGTSDecAnt:** Só pode ser informado se `perRef` for anterior ao início do FGTS Digital.

---

### 16.3 BASEMUDCATEG

**Descrição:** Bases já declaradas em GFIP para mudança de categoria  
**Parent:** `idePeriodo`

```
⚪ OPCIONAL (OC): Se indCateg = [S]
❌ NÃO INFORMAR (N): Se indCateg = [N]
```

| Campo | Tipo | Obrig. | Valores | Descrição |
|-------|------|--------|---------|-----------|
| `codCateg` | `TS_codCateg` | **Sim** | 3 dígitos | Categoria declarada |
| `vrBcCPrev` | `TS_valorMonetario_positivo` | **Sim** | Decimal (> 0) | Valor da remuneração |

---

### 16.4 INFOINTERM (0-31)

**Descrição:** Informações de trabalho intermitente  
**Chave Grupo:** `{dia}`

```
✅ OBRIGATÓRIO (O):
   - Se (indContr = [N] E codCateg = [111])
   - OU Se (indContr = [S] E categoria no RET = [111])
❌ NÃO INFORMAR (N): nos demais casos
```

---

## 17. REGRAS DE NEGÓCIO GLOBAIS

### Regras do Evento (REGRA:)

| Regra | Descrição |
|-------|-----------|
| `REGRA_BLOQUEIA_USO_CPF_EMPREGADOR` | Bloqueia uso de CPF como empregador em certas condições |
| `REGRA_COMPATIBILIDADE_CATEGORIA_CLASSTRIB` | Categoria deve ser compatível com classificação tributária |
| `REGRA_ENVIO_PROC_FECHAMENTO` | Controla envio em relação ao fechamento |
| `REGRA_EVENTOS_EXTEMP` | Regras para eventos extemporâneos |
| `REGRA_EXISTE_INFO_EMPREGADOR` | Deve existir S-1000 do empregador |
| `REGRA_INFO_IDESEQTRAB` | Regras para ideSeqTrab |
| `REGRA_MESMO_PROCEMI` | Processo de emissão deve ser compatível |
| `REGRA_MUDANCA_CATEG_NAT_ATIV` | Regras para mudança de categoria/natureza |
| `REGRA_RETIFICA_IDENTIFICADOR` | Regras para retificação |
| `REGRA_RETIFICA_MESMO_VINCULO` | Retificação deve manter mesmo vínculo |
| `REGRA_UNICIDADE_CONTRATUAL` | Regras para unicidade |
| `REGRA_VALIDA_EMPREGADOR` | Validação do empregador |
| `REGRA_VALIDA_MATRICULA` | Validação da matrícula |
| `REGRA_VALIDA_PROC_TRAB` | Validação específica do processo trabalhista |
| `REGRA_VALIDA_TRABALHADOR_BASE_CPF` | Validação do trabalhador pelo CPF |

---

## 📊 RESUMO DAS CONDIÇÕES CRÍTICAS

### Quadro Resumo: Campos Condicionais Principais

| Campo | Obrigatório Quando | Não Informar Quando |
|-------|-------------------|---------------------|
| `ideResp` | tpContr = [8] | tpContr ≠ [6, 8] |
| `dtAdmOrig` | tpContr = [2, 4] | tpContr ≠ [2, 4] |
| `indReint` | tpContr ≠ [6] E indContr = [S] | Demais casos |
| `matricula` | indContr = [S] | - |
| `codCateg` | indContr = [N] ou sem matricula | indContr = [S] com matricula |
| `dtInicio` | tpContr = [6] E indContr = [N] | tpContr ≠ [6] |
| `infoCompl` | indContr = [N] | indContr = [S] |
| `infoVinc` | tpContr ≠ [6] | tpContr = [6] |
| `infoDeslig` | tpContr ≠ [8] | - |
| `infoTerm` | tpContr = [6] (opcional) | tpContr ≠ [6] |
| `mudCategAtiv` | indCateg = [S] ou indNatAtiv = [S] | Demais casos |
| `unicContr` | tpContr = [9] | tpContr ≠ [9] |
| `idePeriodo` | indReperc = [1, 5] | indReperc = [2, 3, 4] |

---

## 📝 TIPOS REUTILIZÁVEIS DO tipos.xsd

| Tipo | Formato | Descrição |
|------|---------|-----------|
| `TS_sim_nao` | S/N | Sim ou Não |
| `TS_sim` | S | Apenas Sim |
| `TS_origem` | 1-2 | Origem do processo |
| `TS_nrProcTrab` | 15-20 dígitos | Número do processo |
| `TS_matricula` | String 1-30 | Matrícula |
| `TS_codCateg` | 3 dígitos | Categoria trabalhador |
| `TS_natAtividade` | 1-2 | Natureza atividade |
| `TS_tpRegTrab` | 1-2 | Regime trabalhista |
| `TS_tpRegPrev_1_2_3` | 1-3 | Regime previdenciário |
| `TS_grauExp` | 1-4 | Grau exposição agentes |
| `TS_periodo_mensal` | AAAA-MM | Período mensal |
| `TS_valorMonetario` | Decimal 14,2 | Valor monetário |
| `TS_texto_999` | String 1-999 | Texto longo |

---

*Documento gerado automaticamente a partir da análise do XSD versão S_01_03_00*
