# 📋 Cenários Completos do S-2500 - Processo Trabalhista

> **Documento de Referência para Implementação e Testes**  
> Baseado em: XSD evtProcTrab.xsd (S-1.3), Videoaulas Gov.br, Manual eSocial

---

## 📑 Índice

1. [Tipos de Contrato (tpContr)](#1-tipos-de-contrato-tpcontr)
2. [Indicador de Repercussão (indReperc)](#2-indicador-de-repercussão-indreperc)
3. [Origem do Processo](#3-origem-do-processo)
4. [Cenários Práticos por tpContr](#4-cenários-práticos-por-tpcontr)
5. [Fluxos de Preenchimento](#5-fluxos-de-preenchimento)
6. [Regras de Validação Importantes](#6-regras-de-validação-importantes)
7. [Checklist de Testes](#7-checklist-de-testes)

---

## 1. Tipos de Contrato (tpContr)

O campo `tpContr` define o tipo de relação trabalhista a que se refere o processo. São **9 tipos**:

| Código | Descrição | Exemplos de Uso |
|--------|-----------|-----------------|
| **1** | Trabalhador com vínculo formalizado no eSocial, **sem alteração** nas datas de admissão e de desligamento | Ação por diferenças salariais, horas extras, adicional noturno - contrato já existente no eSocial |
| **2** | Trabalhador com vínculo formalizado no eSocial, **com alteração na data de admissão** | Reconhecimento que trabalhador entrou antes da data registrada em carteira |
| **3** | Trabalhador com vínculo formalizado no eSocial, **com inclusão ou alteração de data de desligamento** | Reversão de justa causa, alteração de data de demissão |
| **4** | Trabalhador com vínculo formalizado no eSocial, **com alteração na data de admissão E de desligamento** | Combinação de alterações nas duas pontas do contrato |
| **5** | **Empregado com reconhecimento de vínculo** | Trabalhador sem carteira que teve vínculo reconhecido judicialmente |
| **6** | Trabalhador sem vínculo de emprego/estatutário (TSVE), **sem reconhecimento de vínculo** | Autônomo, MEI que teve ação mas continuou sem vínculo |
| **7** | Trabalhador com vínculo de emprego **formalizado em período anterior ao eSocial** | Contrato antigo (antes de 2018) nunca cadastrado no eSocial |
| **8** | **Responsabilidade indireta** | Empresa subsidiária ou solidária sendo condenada por outra |
| **9** | Trabalhador cujos contratos foram **unificados (unicidade contratual)** | Dois ou mais contratos que a Justiça mandou considerar como um só |

### 📝 Regras por tpContr:

```
tpContr = 1, 2, 3, 4: indContr DEVE ser [S] (existe no eSocial)
tpContr = 5, 6, 7, 9: indContr pode ser [S] ou [N]
tpContr = 8: indContr DEVE ser [N] (responsabilidade indireta)
tpContr = 6, 8: Exige grupo ideResp (responsável direto)
```

---

## 2. Indicador de Repercussão (indReperc)

O campo `indReperc` define se a decisão tem impacto tributário:

| Código | Descrição | Obriga idePeriodo? | Obriga S-2501? |
|--------|-----------|-------------------|----------------|
| **1** | Decisão com repercussão tributária e/ou FGTS com rendimentos informados em S-2501 | ✅ SIM | ✅ SIM |
| **2** | Decisão **sem repercussão** tributária ou FGTS | ❌ NÃO | ❌ NÃO |
| **3** | Decisão com repercussão exclusiva para IR com rendimentos em S-2501 | ❌ NÃO | ✅ SIM |
| **4** | Decisão com repercussão exclusiva para IR via depósito judicial | ❌ NÃO | ❌ NÃO |
| **5** | Decisão com repercussão tributária e/ou FGTS via depósito judicial | ✅ SIM | ❌ NÃO |

### Quando usar cada indReperc:

```
indReperc = 1: Pagamento direto com tributos (situação mais comum)
indReperc = 2: Indenização pura, sem impacto tributário (multas, dano moral)
indReperc = 3: Apenas IR a declarar, sem INSS/FGTS
indReperc = 4: IR via depósito judicial (juiz retém)
indReperc = 5: Tributos via depósito judicial (valores bloqueados)
```

---

## 3. Origem do Processo

| Código | Descrição | Campos Obrigatórios |
|--------|-----------|---------------------|
| **1** | Justiça do Trabalho | dtSent, ufVara, codMunic, idVara |
| **2** | CCP ou NINTER | dtCCP, tpCCP, cnpjCCP (se tpCCP=2 ou 3) |

### Tipos de CCP:
- **1**: CCP no âmbito de empresa
- **2**: CCP no âmbito de sindicato (exige CNPJ)
- **3**: NINTER (exige CNPJ)

---

## 4. Cenários Práticos por tpContr

### 📌 Cenário 1: Diferenças Salariais (tpContr = 1)

**Situação**: Empregado registrado desde 2020, ganhou ação por horas extras de 2022 a 2024.

```yaml
tpContr: 1
indContr: S
matricula: "MAT001"
indReperc: 1
compIni: "2022-01"
compFim: "2024-06"
# Preencher idePeriodo para cada mês com bases de cálculo
```

**Fluxo**:
1. S-2500 com bases mês a mês
2. S-2501 no pagamento com tributos calculados

---

### 📌 Cenário 2: Alteração de Data de Admissão (tpContr = 2)

**Situação**: Empregado estava registrado desde 01/03/2020, mas Justiça reconheceu que trabalhou desde 01/01/2020.

```yaml
tpContr: 2
indContr: S
matricula: "MAT001"
dtAdmOrig: "2020-03-01"  # Data que estava no sistema
# Nova data será 2020-01-01 após retificação do S-2200
indReperc: 1
compIni: "2020-01"
compFim: "2020-02"  # Período das diferenças
```

**Fluxo**:
1. **Retificar S-2200** com nova data de admissão
2. S-2500 com o processo
3. S-2501 no pagamento

---

### 📌 Cenário 3: Reversão de Justa Causa (tpContr = 3)

**Situação**: Empregado foi demitido por justa causa em 15/06/2024. Justiça reverteu para dispensa sem justa causa e determinou data correta 30/06/2024.

```yaml
tpContr: 3
indContr: S
matricula: "MAT001"
indReperc: 1
compIni: "2024-06"
compFim: "2024-06"
# Pagar verbas rescisórias corretas, aviso prévio, etc.
```

**Fluxo**:
1. **Retificar S-2299** (desligamento) com nova data e motivo
2. S-2500 com o processo
3. S-2501 no pagamento

---

### 📌 Cenário 4: Reconhecimento de Vínculo (tpContr = 5)

**Situação**: Trabalhador prestava serviço como "PJ" mas Justiça reconheceu vínculo empregatício de 2021 a 2023.

```yaml
tpContr: 5
indContr: N  # Não tinha registro no eSocial
codCateg: "101"  # Empregado CLT
dtInicio: "2021-01-15"
indReperc: 1
compIni: "2021-01"
compFim: "2023-12"
# Todas as verbas do período
```

**Fluxo**:
1. **Criar S-2200** (admissão retroativa)
2. **Criar S-2299** (desligamento)
3. S-2500 com o processo
4. S-2501 no pagamento
5. Alimenta a **CTPS Digital** do trabalhador

---

### 📌 Cenário 5: TSVE sem Reconhecimento de Vínculo (tpContr = 6)

**Situação**: Autônomo (MEI) ganhou ação por diferenças de pagamento, mas continua sem vínculo.

```yaml
tpContr: 6
indContr: S  # Tinha S-2300 cadastrado
codCateg: "201"  # Autônomo
indReperc: 1
compIni: "2023-01"
compFim: "2023-06"
# Exige grupo ideResp se responsável diferente do empregador
```

---

### 📌 Cenário 6: Vínculo Anterior ao eSocial (tpContr = 7)

**Situação**: Trabalhador demitido em 2010 (antes do eSocial) ganhou ação trabalhista em 2024.

```yaml
tpContr: 7
indContr: N  # Nunca foi no eSocial
codCateg: "101"
dtInicio: "2005-03-01"
dtFim: "2010-08-15"
indReperc: 1
compIni: "2008-01"
compFim: "2010-08"
```

**Fluxo**:
1. S-2500 com todas as informações
2. S-2501 no pagamento
3. **NÃO precisa criar S-2200** (período anterior ao eSocial)

---

### 📌 Cenário 7: Responsabilidade Indireta (tpContr = 8)

**Situação**: Empresa B é condenada subsidiariamente por dívida trabalhista da Empresa A (tomador de serviço).

```yaml
# S-2500 enviado pela Empresa B
tpContr: 8
indContr: N
# Grupo ideResp obrigatório
ideResp:
  tpInsc: 1
  nrInsc: "12345678000199"  # CNPJ da Empresa A
  dtAdmRespDir: "2020-01-15"
indReperc: 1
```

---

### 📌 Cenário 8: Unicidade Contratual (tpContr = 9)

**Situação**: Trabalhador tinha 2 contratos diferentes na mesma empresa. Justiça mandou unificar como um contrato só.

```yaml
tpContr: 9
indContr: S
# Informar todos os contratos unificados
matricula: "MAT001"  # Contrato principal
indUnic: S
# Listar outras matrículas unificadas
```

---

## 5. Fluxos de Preenchimento

### 🔄 Fluxo Geral S-2500:

```
1. Identificar trabalhador (CPF)
2. Identificar tipo de contrato (tpContr)
3. Preencher dados do processo (origem, nrProcTrab, dtSent/dtCCP)
4. Se tpContr = 1-5,7,9: informar dados contratuais
5. Se tpContr = 6,8: informar ideResp (responsável direto)
6. Definir indReperc
7. Se indReperc = 1 ou 5: preencher idePeriodo mês a mês
8. Enviar S-2500
9. Aguardar processamento
10. Se indReperc = 1 ou 3: enviar S-2501 no pagamento
```

### 📅 Prazos:

- **S-2500**: Até dia 15 do mês seguinte à sentença/acordo
- **S-2501**: Até dia 15 do mês seguinte ao pagamento
- **Prazo postergado** se dia 15 cair em feriado/fim de semana

---

## 6. Regras de Validação Importantes

### ⚠️ Validações do XSD:

```python
# tpContr e indContr
if tpContr in [1, 2, 3, 4]:
    assert indContr == 'S', "Deve existir no eSocial"
    
if tpContr == 8:
    assert indContr == 'N', "Responsabilidade indireta"
    assert ideResp is not None, "Exige ideResp"

if tpContr in [6, 8]:
    # Pode exigir ideResp
    pass

# indReperc e idePeriodo
if indReperc in [1, 5]:
    # Quantidade de idePeriodo deve bater com meses entre compIni e compFim
    assert len(idePeriodo) == meses_entre(compIni, compFim)
    
if indReperc in [2, 3, 4]:
    # Não preencher idePeriodo
    pass

# dtAdmOrig obrigatório para tpContr 2 e 4
if tpContr in [2, 4]:
    assert dtAdmOrig is not None, "Data admissão original obrigatória"
```

### 🔗 Dependências entre Eventos:

| Situação | Antes do S-2500 | Depois do S-2500 |
|----------|-----------------|------------------|
| tpContr = 5 (reconhec. vínculo) | S-2200 + S-2299 | S-2501 |
| tpContr = 2 (alter. admissão) | Retificar S-2200 | S-2501 |
| tpContr = 3 (alter. deslig.) | Retificar S-2299 | S-2501 |
| tpContr = 7 (pré-eSocial) | Nada | S-2501 |

---

## 7. Checklist de Testes

### ✅ Testes por tpContr:

- [ ] **tpContr = 1**: Diferenças salariais sem alteração de datas
- [ ] **tpContr = 2**: Alteração apenas da data de admissão
- [ ] **tpContr = 3**: Alteração/inclusão de data de desligamento
- [ ] **tpContr = 4**: Alteração de ambas as datas
- [ ] **tpContr = 5**: Reconhecimento de vínculo (criar admissão)
- [ ] **tpContr = 6**: TSVE sem vínculo (ex: autônomo)
- [ ] **tpContr = 7**: Vínculo pré-eSocial
- [ ] **tpContr = 8**: Responsabilidade subsidiária/solidária
- [ ] **tpContr = 9**: Unicidade contratual

### ✅ Testes por indReperc:

- [ ] **indReperc = 1**: Com tributos e S-2501 (mais comum)
- [ ] **indReperc = 2**: Sem repercussão (indenização pura)
- [ ] **indReperc = 3**: Apenas IR
- [ ] **indReperc = 4**: IR via depósito judicial
- [ ] **indReperc = 5**: Tributos via depósito judicial

### ✅ Testes de Origem:

- [ ] **origem = 1**: Justiça do Trabalho
- [ ] **origem = 2**: CCP âmbito empresa
- [ ] **origem = 2**: CCP âmbito sindicato
- [ ] **origem = 2**: NINTER

### ✅ Testes de Períodos:

- [ ] Período de 1 mês
- [ ] Período de 6 meses
- [ ] Período de 24 meses
- [ ] Período cruzando anos (ex: 2023-11 a 2024-03)

### ✅ Testes de Campos Especiais:

- [ ] Trabalhador **intermitente** (categoria 111) - infoInterm
- [ ] **Mudança de categoria** durante contrato - baseMudCateg
- [ ] **FGTS** com valores declarados em SEFIP - infoFGTS
- [ ] **Indenização SD** (seguro desemprego)
- [ ] **Indenização Abono** salarial

---

## 📚 Referências

1. **XSD Oficial**: `evtProcTrab.xsd` (versão S-1.3)
2. **Manual eSocial**: https://www.gov.br/esocial/pt-br/documentacao-tecnica
3. **Videoaulas Gov.br**: https://www.gov.br/esocial/pt-br/empresas/videoaulas-processos-trabalhistas
4. **Curso ENIT**: https://ead.sit.trabalho.gov.br

---

> **Última atualização**: Janeiro/2026  
> **Autor**: Sistema de Documentação Automática
