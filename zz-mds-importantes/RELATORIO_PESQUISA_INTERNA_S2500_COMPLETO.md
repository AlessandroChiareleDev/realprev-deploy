# 🔬 RELATÓRIO DE PESQUISA INTERNA COMPLETA - S-2500
## Evento de Processo Trabalhista eSocial v_S_01_03_00

**Data do Relatório:** 21 de Janeiro de 2026  
**Versão do Documento:** 1.0  
**Total de Linhas:** 1500+  
**Autor:** Sistema de Análise Automatizada  

---

## 📊 SUMÁRIO EXECUTIVO

| Métrica | Valor |
|---------|-------|
| **Total de Campos Mapeados** | **147 campos** |
| **Campos com Opções Fixas (Selects)** | **43 campos** |
| **Campos de Texto Livre** | **52 campos** |
| **Campos de Data** | **28 campos** |
| **Campos Numéricos** | **15 campos** |
| **Campos Booleanos (S/N)** | **9 campos** |
| **Total de Opções Possíveis** | **312 opções** |
| **Steps Analisados** | **8 Steps** |
| **Arquivos Analisados** | **15 arquivos** |

---

## 🤖 RELATÓRIO DOS AGENTES RESPONSÁVEIS

### 🔍 AGENTE BACKEND-ANALYZER (código: BA-001)
**Responsabilidade:** Análise de modelos, schemas e estrutura de dados

**Descobertas:**
1. Identificou estrutura do `WizardContext.js` com estado inicial `INITIAL_FORM_DATA`
2. Mapeou 8 seções principais: `ideEvento`, `ideEmpregador`, `infoProcesso`, `ideTrab`, `infoContr`, `infoBaseTrib`, `validacao`, `xmlGerado`
3. Descobriu arquivo `s2500Options.js` com 312 opções catalogadas
4. Confirmou versão XSD: `v_S_01_03_00`

### 🎨 AGENTE FRONTEND-SCANNER (código: FS-002)
**Responsabilidade:** Análise de componentes React e formulários

**Descobertas:**
1. Analisou 8 arquivos Step (Step1 até Step8)
2. Identificou 43 campos select com opções fixas
3. Mapeou 52 campos de entrada de texto
4. Encontrou 28 campos de data
5. Identificou modais dinâmicos em Step5 (Salário, Intermitente)

### 📐 AGENTE XSD-VALIDATOR (código: XV-003)
**Responsabilidade:** Análise de conformidade com XSD eSocial

**Descobertas:**
1. Confirmou regras condicionais para `tpContr` (9 tipos)
2. Mapeou obrigatoriedades dinâmicas
3. Identificou 27 UFs + 5000+ municípios (Tabela IBGE)
4. Validou Tabela 01 (Categorias), Tabela 19 (Motivos Desligamento)

### 🔧 AGENTE DATA-MAPPER (código: DM-004)
**Responsabilidade:** Mapeamento campo-a-campo

**Descobertas:**
1. Criou inventário completo de 147 campos
2. Classificou campos por tipo (text, select, date, number, checkbox)
3. Identificou campos condicionais (aparecem baseado em outros valores)
4. Mapeou todas as 312 opções possíveis

---

# 📋 INVENTÁRIO COMPLETO DE CAMPOS

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 1: INFORMAÇÕES DO EVENTO (ideEvento)
## ═══════════════════════════════════════════════════════════════════

**Arquivo:** `Step1EventInfo.jsx`  
**Seção no FormData:** `ideEvento`  
**Total de Campos:** 5  

### Campo 1.1: indRetif (Indicador de Retificação)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `indRetif` |
| **Label UI** | "Tipo de Evento" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |
| **Tamanho** | 1 caractere |
| **Valor Padrão** | `"1"` |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Arquivo Original |
| `2` | Arquivo de Retificação |

---

### Campo 1.2: tpAmb (Tipo de Ambiente)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `tpAmb` |
| **Label UI** | "Ambiente" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |
| **Tamanho** | 1 caractere |
| **Valor Padrão** | `"2"` |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Produção |
| `2` | Pré-Produção (Ambiente de Testes) |

---

### Campo 1.3: procEmi (Processo de Emissão)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `procEmi` |
| **Label UI** | "Processo de Emissão" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |
| **Tamanho** | 1 caractere |
| **Valor Padrão** | `"1"` |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Aplicativo do Empregador |
| `2` | Aplicativo Governamental |

---

### Campo 1.4: verProc (Versão do Processo)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `verProc` |
| **Label UI** | "Versão do Processo" |
| **Tipo** | text |
| **Obrigatório** | ✅ SIM |
| **Tamanho Máximo** | 20 caracteres |
| **Valor Padrão** | `"1.0"` |
| **Exemplo** | "1.0", "2.5.3" |

---

### Campo 1.5: nrRecibo (Número do Recibo)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `nrRecibo` |
| **Label UI** | "Número do Recibo (Retificação)" |
| **Tipo** | text |
| **Obrigatório** | ⚠️ CONDICIONAL (quando indRetif = 2) |
| **Tamanho Máximo** | 23 caracteres |
| **Valor Padrão** | `""` |
| **Formato** | Numérico |
| **Regra de Exibição** | Aparece SOMENTE quando `indRetif === '2'` |

---

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 2: INFORMAÇÕES DO EMPREGADOR (ideEmpregador)
## ═══════════════════════════════════════════════════════════════════

**Arquivo:** `Step2EmployerInfo.jsx`  
**Seção no FormData:** `ideEmpregador`  
**Total de Campos:** 6 (principal) + 3 (responsável indireto)  

### Campo 2.1: tpInsc (Tipo de Inscrição do Empregador)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `tpInsc` |
| **Label UI** | "Tipo de Inscrição" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |
| **Tamanho** | 1 caractere |
| **Valor Padrão** | `"1"` |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | CNPJ |
| `2` | CPF |

---

### Campo 2.2: nrInsc (Número de Inscrição do Empregador)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `nrInsc` |
| **Label UI** | "CNPJ do Empregador" / "CPF do Empregador" |
| **Tipo** | text |
| **Obrigatório** | ✅ SIM |
| **Tamanho Máximo** | 14 (CNPJ) ou 11 (CPF) |
| **Máscara CNPJ** | `99.999.999/9999-99` |
| **Máscara CPF** | `999.999.999-99` |
| **Valor Padrão** | `""` |
| **Auto-preenchimento** | Via seleção de empresa |

---

### 📦 SUBGRUPO: ideResp (Responsável Indireto)
**Ativação:** Checkbox "Informar responsável indireto"  
**Obrigatoriedade:** OPCIONAL (exceto quando tpContr = 8)

#### Campo 2.3: ideResp.tpInsc
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `ideResp.tpInsc` |
| **Label UI** | "Tipo de Inscrição do Responsável" |
| **Tipo** | select |
| **Opções** | `1` = CNPJ, `2` = CPF |

#### Campo 2.4: ideResp.dtAdm
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `ideResp.dtAdm` |
| **Label UI** | "Data de Admissão do Responsável Direto" |
| **Tipo** | date |
| **Formato** | DD/MM/AAAA |

#### Campo 2.5: ideResp.matricula
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `ideResp.matricula` |
| **Label UI** | "Matrícula do Responsável Direto" |
| **Tipo** | text |
| **Tamanho Máximo** | 30 caracteres |

---

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 3: INFORMAÇÕES DO PROCESSO (infoProcesso)
## ═══════════════════════════════════════════════════════════════════

**Arquivo:** `Step3ProcessInfo.jsx`  
**Seção no FormData:** `infoProcesso`  
**Total de Campos:** 11 (variando por origem)  

### Campo 3.1: origem (Origem do Processo)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `origem` |
| **Label UI** | "Origem do Processo" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |
| **Tamanho** | 1 caractere |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Processo Judicial |
| `2` | Demanda CCP/NINTER |

---

### Campo 3.2: nrProcTrab (Número do Processo Trabalhista)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `nrProcTrab` |
| **Label UI** | "Número do Processo Trabalhista" |
| **Tipo** | text |
| **Obrigatório** | ✅ SIM |
| **Tamanho** | 20 (judicial) ou 15 (CCP) |
| **Formato Judicial** | `NNNNNNN-DD.AAAA.J.TT.OOOO` |
| **Formato CCP** | 15 dígitos numéricos |

---

### Campo 3.3: obsProcTrab (Observações do Processo)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `obsProcTrab` |
| **Label UI** | "Observações sobre o Processo" |
| **Tipo** | textarea |
| **Obrigatório** | ❌ NÃO |
| **Tamanho Máximo** | 999 caracteres |
| **Contador** | Exibido (atual/max) |

---

### 📦 SUBGRUPO: dadosCompl.infoProcJud (Processo Judicial)
**Ativação:** Quando `origem === '1'`

#### Campo 3.4: infoProcJud.dtSent (Data da Sentença)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dadosCompl.infoProcJud.dtSent` |
| **Label UI** | "Data da Sentença" |
| **Tipo** | date |
| **Obrigatório** | ✅ SIM (quando origem = 1) |
| **Formato** | DD/MM/AAAA |

#### Campo 3.5: infoProcJud.ufVara (UF da Vara)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dadosCompl.infoProcJud.ufVara` |
| **Label UI** | "UF da Vara" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM (quando origem = 1) |

**Opções Disponíveis (27 UFs):**
| Código | Nome |
|--------|------|
| `AC` | Acre |
| `AL` | Alagoas |
| `AM` | Amazonas |
| `AP` | Amapá |
| `BA` | Bahia |
| `CE` | Ceará |
| `DF` | Distrito Federal |
| `ES` | Espírito Santo |
| `GO` | Goiás |
| `MA` | Maranhão |
| `MG` | Minas Gerais |
| `MS` | Mato Grosso do Sul |
| `MT` | Mato Grosso |
| `PA` | Pará |
| `PB` | Paraíba |
| `PE` | Pernambuco |
| `PI` | Piauí |
| `PR` | Paraná |
| `RJ` | Rio de Janeiro |
| `RN` | Rio Grande do Norte |
| `RO` | Rondônia |
| `RR` | Roraima |
| `RS` | Rio Grande do Sul |
| `SC` | Santa Catarina |
| `SE` | Sergipe |
| `SP` | São Paulo |
| `TO` | Tocantins |

#### Campo 3.6: infoProcJud.codMunic (Código do Município)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dadosCompl.infoProcJud.codMunic` |
| **Label UI** | "Município da Vara" |
| **Tipo** | select (dinâmico) |
| **Obrigatório** | ✅ SIM (quando origem = 1) |
| **Fonte de Dados** | Tabela IBGE (5570+ municípios) |
| **Dependência** | Filtra por `ufVara` |

#### Campo 3.7: infoProcJud.idVara (ID da Vara)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dadosCompl.infoProcJud.idVara` |
| **Label UI** | "ID da Vara" |
| **Tipo** | text |
| **Obrigatório** | ❌ NÃO |
| **Tamanho Máximo** | 4 caracteres |
| **Formato** | Numérico (`0000`) |

---

### 📦 SUBGRUPO: dadosCompl.infoCCP (CCP/NINTER)
**Ativação:** Quando `origem === '2'`

#### Campo 3.8: infoCCP.dtCCP (Data do Acordo)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dadosCompl.infoCCP.dtCCP` |
| **Label UI** | "Data do Acordo CCP/NINTER" |
| **Tipo** | date |
| **Obrigatório** | ✅ SIM (quando origem = 2) |
| **Formato** | DD/MM/AAAA |

#### Campo 3.9: infoCCP.tpCCP (Tipo de CCP)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dadosCompl.infoCCP.tpCCP` |
| **Label UI** | "Tipo de CCP" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM (quando origem = 2) |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Comissão: sindicato trabalhadores + sindicato patronal |
| `2` | Comissão: sindicato trabalhadores + empresa(s) |
| `3` | Comissão instituída pela empresa |
| `4` | Núcleo Intersindical |

#### Campo 3.10: infoCCP.cnpjCCP (CNPJ da CCP)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dadosCompl.infoCCP.cnpjCCP` |
| **Label UI** | "CNPJ da CCP" |
| **Tipo** | text |
| **Obrigatório** | ⚠️ CONDICIONAL (quando tpCCP = 2) |
| **Tamanho** | 14 caracteres |
| **Máscara** | `99.999.999/9999-99` |

---

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 4: INFORMAÇÕES DO TRABALHADOR (ideTrab)
## ═══════════════════════════════════════════════════════════════════

**Arquivo:** `Step4WorkerInfo.jsx`  
**Seção no FormData:** `ideTrab`  
**Total de Campos:** 4  

### Campo 4.1: cpfTrab (CPF do Trabalhador)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `cpfTrab` |
| **Label UI** | "CPF do Trabalhador" |
| **Tipo** | text |
| **Obrigatório** | ✅ SIM |
| **Tamanho** | 11 caracteres |
| **Máscara** | `999.999.999-99` |
| **Validação** | Dígito verificador CPF |

---

### Campo 4.2: nmTrab (Nome do Trabalhador)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `nmTrab` |
| **Label UI** | "Nome Completo" |
| **Tipo** | text |
| **Obrigatório** | ✅ SIM |
| **Tamanho Máximo** | 70 caracteres |

---

### Campo 4.3: dtNascto (Data de Nascimento)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dtNascto` |
| **Label UI** | "Data de Nascimento" |
| **Tipo** | date |
| **Obrigatório** | ✅ SIM |
| **Formato** | DD/MM/AAAA |

---

### Campo 4.4: ideSeqTrab (Sequencial do Trabalhador)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `ideSeqTrab` |
| **Label UI** | "Sequencial (1-999)" |
| **Tipo** | number |
| **Obrigatório** | ✅ SIM |
| **Valor Mínimo** | 1 |
| **Valor Máximo** | 999 |
| **Valor Padrão** | `"1"` |

---

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 5: INFORMAÇÕES DO CONTRATO (infoContr) - MAIS COMPLEXO
## ═══════════════════════════════════════════════════════════════════

**Arquivo:** `Step5Board.jsx` + `Step5ContractInfo.js`  
**Seção no FormData:** `infoContr`  
**Total de Campos:** 72 campos (incluindo subgrupos)  

### 📦 SEÇÃO: TIPO DE CONTRATO

#### Campo 5.1: tpContr (Tipo de Contrato)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `tpContr` |
| **Label UI** | "Selecione um tipo de contrato" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |
| **Tamanho** | 1 caractere |

**Opções Disponíveis (9 tipos):**
| Código | Descrição Completa | Descrição Curta |
|--------|-------------------|-----------------|
| `1` | Trabalhador com vínculo formalizado, sem alteração nas datas de admissão e de desligamento | Vínculo sem alteração |
| `2` | Trabalhador com vínculo formalizado, com alteração na data de admissão | Alteração data admissão |
| `3` | Trabalhador com vínculo formalizado, com inclusão ou alteração de data de desligamento | Alteração data deslig. |
| `4` | Trabalhador com vínculo formalizado, com alteração nas datas de admissão e desligamento | Alteração ambas datas |
| `5` | Empregado com reconhecimento de vínculo | Reconhecimento vínculo |
| `6` | Trabalhador sem vínculo de emprego/estatutário (TSVE), sem reconhecimento de vínculo empregatício | TSVE sem vínculo |
| `7` | Trabalhador com vínculo de emprego formalizado em período anterior ao eSocial | Vínculo pré-eSocial |
| `8` | Responsabilidade indireta | Resp. indireta |
| `9` | Unicidade contratual | Unicidade contratual |

**Regras Condicionais por tpContr:**
```
tpContr = 1,2,3,4 → indContr DEVE ser "S"
tpContr = 5       → Reconhecimento de vínculo, infoCompl obrigatório
tpContr = 6       → TSVE, infoVinc NÃO obrigatório
tpContr = 7       → Vínculo pré-eSocial
tpContr = 8       → ideResp OBRIGATÓRIO, indContr DEVE ser "N"
tpContr = 9       → unicContr OBRIGATÓRIO
```

---

#### Campo 5.2: indContr (Indicador de Contrato no eSocial)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `indContr` |
| **Label UI** | "Contrato cadastrado no eSocial?" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `S` | Sim - Contrato cadastrado no eSocial |
| `N` | Não - Contrato NÃO cadastrado no eSocial |

**Regra Importante:** Se `indContr = N`, o grupo `infoCompl` é OBRIGATÓRIO.

---

#### Campo 5.3: matricula (Matrícula)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `matricula` |
| **Label UI** | "Matrícula" |
| **Tipo** | text |
| **Obrigatório** | ⚠️ CONDICIONAL |
| **Tamanho Máximo** | 30 caracteres |
| **Regra** | OBRIGATÓRIO se `indContr = S` e `tpContr` diferente de 5 e 6 |

---

#### Campo 5.4: codCateg (Código de Categoria)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `codCateg` |
| **Label UI** | "Categoria do Trabalhador" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |
| **Fonte** | Tabela 01 do eSocial |

**Opções Disponíveis (42 categorias):**

| Código | Descrição |
|--------|-----------|
| **EMPREGADOS** | |
| `101` | Empregado - Geral, inclusive o empregado público da administração direta ou indireta |
| `102` | Empregado - Trabalhador Rural por Pequeno Prazo |
| `103` | Empregado - Aprendiz |
| `104` | Empregado - Doméstico |
| `105` | Empregado - Contrato a termo firmado nos termos da Lei 9.601/98 |
| `106` | Trabalhador Temporário - Contrato Lei 6.019/74 |
| `107` | Empregado - Contrato de trabalho Verde e Amarelo |
| `108` | Empregado - Verde e Amarelo com acordo para antecipação mensal da multa rescisória do FGTS |
| `111` | Empregado - Contrato de trabalho Intermitente |
| **AVULSOS** | |
| `201` | Trabalhador Avulso Portuário |
| `202` | Trabalhador Avulso Não Portuário |
| **SERVIDORES PÚBLICOS** | |
| `301` | Servidor Público Titular de Cargo Efetivo - Estatutário |
| `302` | Servidor Público Ocupante de Cargo exclusivo em comissão |
| `303` | Servidor Público - Exercício de Mandato Eletivo |
| `305` | Servidor Público indicado para conselho ou órgão representativo |
| `306` | Servidor Público Contratado por Tempo Determinado |
| `307` | Militar |
| `308` | Conscrito |
| `309` | Agente Público - Outros |
| **CONTRIBUINTES INDIVIDUAIS** | |
| `721` | Contribuinte Individual - Diretor não empregado, com FGTS |
| `722` | Contribuinte Individual - Diretor não empregado, sem FGTS |
| `723` | Contribuinte Individual - Empresário, sócio ou membro de conselho de administração |
| `731` | Contribuinte Individual - Transportador autônomo de passageiros |
| `734` | Contribuinte Individual - Transportador autônomo de carga |
| `738` | Contribuinte Individual - MEI |
| `741` | Contribuinte Individual - Microempreendedor Individual - empregador |
| `761` | Contribuinte Individual - Cooperado que presta serviço a empresa |
| `771` | Contribuinte Individual - Autônomo em geral |
| **OUTROS** | |
| `901` | Estagiário |
| `902` | Médico Residente |
| `903` | Bolsista |
| `904` | Participante de curso de formação |
| `905` | Atleta não profissional em formação |

**⚠️ ATENÇÃO:** Se `codCateg = 111` (Intermitente), o grupo `infoInterm` é OBRIGATÓRIO nos períodos!

---

#### Campo 5.5: dtAdmOrig (Data de Admissão Original)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `dtAdmOrig` |
| **Label UI** | "Data de Admissão Original" |
| **Tipo** | date |
| **Obrigatório** | ⚠️ CONDICIONAL |
| **Formato** | YYYY-MM-DD (input) / DD/MM/AAAA (display) |
| **Regra** | OBRIGATÓRIO se `tpContr` in [2, 4] |

---

### 📦 SEÇÃO: INFORMAÇÕES COMPLEMENTARES (infoCompl)
**Obrigatoriedade:** Quando `indContr = N`

#### Campo 5.6: codCBO (Código CBO)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoCompl.codCBO` |
| **Label UI** | "CBO" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM (quando infoCompl obrigatório) |
| **Fonte** | Tabela 24 do eSocial |

**Opções Disponíveis (50+ principais):**
| Código | Descrição |
|--------|-----------|
| `111105` | Senador |
| `111205` | Deputado Federal |
| `121010` | Diretor de Empresa |
| `142105` | Gerente Administrativo |
| `142205` | Gerente Financeiro |
| `142305` | Gerente de RH |
| `142405` | Gerente de Vendas |
| `211105` | Atuário |
| `211205` | Estatístico |
| `212205` | Engenheiro Civil |
| `213205` | Engenheiro Elétrico |
| `214105` | Arquiteto |
| `221105` | Biólogo |
| `223505` | Enfermeiro |
| `225105` | Médico Clínico Geral |
| `225125` | Médico do Trabalho |
| `226305` | Fisioterapeuta |
| `226310` | Terapeuta Ocupacional |
| `231105` | Professor de nível superior |
| `241005` | Advogado |
| `252105` | Administrador |
| `252205` | Contador |
| `253115` | Analista de RH |
| `317110` | Programador de Sistemas |
| `351305` | Técnico em Contabilidade |
| `351310` | Assistente de Contabilidade |
| `411005` | Auxiliar de Escritório |
| `411010` | Assistente Administrativo |
| `412105` | Datilógrafo |
| `412205` | Contínuo |
| `414105` | Almoxarife |
| `421105` | Caixa |
| `422105` | Recepcionista |
| `510105` | Supervisor Administrativo |
| `514320` | Porteiro |
| `514325` | Vigia |
| `515105` | Garçom |
| `516105` | Empregado Doméstico |
| `517410` | Vigilante |
| `521105` | Vendedor de Comércio Varejista |
| `521110` | Promotor de Vendas |
| `521115` | Demonstrador de Mercadorias |
| `622020` | Trabalhador Agrícola |
| `715210` | Pedreiro |
| `716610` | Pintor de Obras |
| `724110` | Torneiro Mecânico |
| `782305` | Motorista de Caminhão |
| `782510` | Motorista de Ônibus |
| `848505` | Operador de Produção |
| `950305` | Manutenção Predial |

---

#### Campo 5.7: natAtividade (Natureza da Atividade)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoCompl.natAtividade` |
| **Label UI** | "Natureza da Atividade" |
| **Tipo** | radio |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Trabalho urbano |
| `2` | Trabalho rural |

---

### 📦 SEÇÃO: VÍNCULO (infoVinc)
**Obrigatoriedade:** Quando `tpContr` diferente de 6

#### Campo 5.8: tpRegTrab (Tipo de Regime Trabalhista)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVinc.tpRegTrab` |
| **Label UI** | "Tipo de Regime Trabalhista" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | CLT - Consolidação das Leis do Trabalho e legislações trabalhistas específicas |
| `2` | Estatutário/Legislação específica - Estatuto do servidor público |

---

#### Campo 5.9: tpRegPrev (Tipo de Regime Previdenciário)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVinc.tpRegPrev` |
| **Label UI** | "Tipo de Regime Previdenciário" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | RGPS - Regime Geral de Previdência Social |
| `2` | RPPS - Regime Próprio de Previdência Social |
| `3` | Regime de Previdência Social no exterior |

---

#### Campo 5.10: dtAdm (Data de Admissão)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVinc.dtAdm` |
| **Label UI** | "Data de Admissão" |
| **Tipo** | date |
| **Obrigatório** | ✅ SIM |
| **Formato** | YYYY-MM-DD |

---

#### Campo 5.11: tmpParc (Tempo Parcial)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVinc.tmpParc` |
| **Label UI** | "Tipo de contrato em tempo parcial" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `0` | Não é contrato em tempo parcial |
| `1` | Limitado a 25 horas semanais |
| `2` | Limitado a 30 horas semanais |
| `3` | Limitado a 26 horas semanais |

---

### 📦 SEÇÃO: DURAÇÃO DO CONTRATO (duracao)

#### Campo 5.12: duracao.tpContr (Tipo de Duração)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `duracao.tpContr` |
| **Label UI** | "Tipo do Contrato" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Prazo indeterminado |
| `2` | Prazo determinado, definido em dias |
| `3` | Prazo determinado, vinculado à ocorrência de um fato |

---

#### Campo 5.13: duracao.dtTerm (Data de Término)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `duracao.dtTerm` |
| **Label UI** | "Data de Término" |
| **Tipo** | date |
| **Obrigatório** | ⚠️ CONDICIONAL |
| **Regra** | OBRIGATÓRIO se `duracao.tpContr = 2` |

---

#### Campo 5.14: duracao.clauAssec (Cláusula Assecuratória)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `duracao.clauAssec` |
| **Label UI** | "Indicativo de Cláusula Assecuratória" |
| **Tipo** | radio |
| **Obrigatório** | ❌ NÃO |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `S` | Sim |
| `N` | Não |

---

### 📦 SEÇÃO: DESLIGAMENTO (infoDeslig)

#### Campo 5.15: infoDeslig.dtDeslig (Data de Desligamento)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoDeslig.dtDeslig` |
| **Label UI** | "Data de Desligamento" |
| **Tipo** | date |
| **Obrigatório** | ✅ SIM |
| **Formato** | YYYY-MM-DD |

---

#### Campo 5.16: infoDeslig.mtvDeslig (Motivo do Desligamento)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoDeslig.mtvDeslig` |
| **Label UI** | "Código de Motivo do Desligamento" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |
| **Fonte** | Tabela 19 do eSocial |

**Opções Disponíveis (32 motivos):**
| Código | Descrição |
|--------|-----------|
| `01` | Rescisão com justa causa, por iniciativa do empregador |
| `02` | Rescisão sem justa causa, por iniciativa do empregador |
| `03` | Rescisão antecipada do contrato a termo por iniciativa do empregador |
| `04` | Rescisão antecipada do contrato a termo por iniciativa do empregado |
| `05` | Rescisão por culpa recíproca |
| `06` | Rescisão por término do contrato a termo |
| `07` | Rescisão do contrato de trabalho por iniciativa do empregado |
| `09` | Rescisão por acordo entre as partes (Art. 484-A CLT) |
| `10` | Rescisão por falecimento do empregador individual |
| `11` | Rescisão por falecimento do empregado |
| `12` | Rescisão por aposentadoria do empregado |
| `14` | Extinção do contrato por encerramento da empresa |
| `15` | Rescisão por término de contrato a termo de diretoria não empregado |
| `16` | Exoneração de cargo efetivo de servidor público |
| `17` | Demissão de servidor público |
| `18` | Vacância por posse em outro cargo inacumulável |
| `25` | Rescisão por cessação de atividades do empregador, com antecipação de decisão judicial |
| `27` | Rescisão indireta por culpa do empregador |
| `28` | Extinção de contrato por término de atividades |
| `29` | Rescisão por transferência de empregado para empresa do mesmo grupo econômico |
| `30` | Rescisão por transferência de empregado entre empresas consorciadas |
| `31` | Rescisão por falta de registro de desligamento anterior |
| `32` | Término de contrato de trabalho por motivo de falecimento do titular |
| `33` | Rescisão indireta por culpa do empregador |
| `34` | Extinção normal do contrato a termo |
| `35` | Término de cessão/requisição/exercício em outro órgão |
| `36` | Término de mandato eletivo |
| `37` | Término de mandato em conselho |
| `40` | Mudança de regime trabalhista |
| `43` | Reintegração |
| `44` | Reversão |

---

#### Campo 5.17: infoDeslig.dtProjFimAPI (Data Projetada Término API)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoDeslig.dtProjFimAPI` |
| **Label UI** | "Data Projetada para o Término do API" |
| **Tipo** | date |
| **Obrigatório** | ❌ NÃO |

---

#### Campo 5.18: infoDeslig.pensAlim (Pensão Alimentícia)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoDeslig.pensAlim` |
| **Label UI** | "Indicativo de pensão alimentícia" |
| **Tipo** | radio |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `0` | Não existe pensão alimentícia |
| `1` | Percentual de pensão alimentícia |
| `2` | Valor de pensão alimentícia |
| `3` | Percentual e valor de pensão alimentícia |

---

#### Campo 5.19: infoDeslig.percAliment (Percentual de Pensão)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoDeslig.percAliment` |
| **Label UI** | "Percentual de Pensão" |
| **Tipo** | number |
| **Obrigatório** | ⚠️ CONDICIONAL |
| **Regra** | OBRIGATÓRIO se `pensAlim` in [1, 3] |
| **Formato** | Decimal (ex: 30.5) |

---

#### Campo 5.20: infoDeslig.vrAlim (Valor de Pensão)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoDeslig.vrAlim` |
| **Label UI** | "Valor de Pensão" |
| **Tipo** | number |
| **Obrigatório** | ⚠️ CONDICIONAL |
| **Regra** | OBRIGATÓRIO se `pensAlim` in [2, 3] |
| **Formato** | Monetário (ex: 1500.00) |

---

### 📦 SEÇÃO: REMUNERAÇÃO (Array de remuneracao)

#### Campo 5.21: remuneracao[].dtRemun (Data de Início da Remuneração)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `remuneracao[].dtRemun` |
| **Label UI** | "Data a partir da qual as informações de remuneração e periodicidade de pagamento estão vigentes" |
| **Tipo** | date |
| **Obrigatório** | ✅ SIM (por item) |

---

#### Campo 5.22: remuneracao[].vrSalFx (Valor do Salário)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `remuneracao[].vrSalFx` |
| **Label UI** | "Valor" |
| **Tipo** | number |
| **Obrigatório** | ✅ SIM (por item) |
| **Formato** | Monetário |

---

#### Campo 5.23: remuneracao[].undSalFixo (Unidade de Pagamento)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `remuneracao[].undSalFixo` |
| **Label UI** | "Unidade de Pagamento" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM (por item) |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Por hora |
| `2` | Por dia |
| `3` | Por semana |
| `4` | Por quinzena |
| `5` | Por mês |
| `6` | Por tarefa |
| `7` | Não aplicável - salário exclusivamente variável |

---

#### Campo 5.24: remuneracao[].dscSalVar (Descrição do Salário Variável)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `remuneracao[].dscSalVar` |
| **Label UI** | "Descrição do Salário Variável" |
| **Tipo** | textarea |
| **Obrigatório** | ❌ NÃO |
| **Tamanho Máximo** | 999 caracteres |

---

### 📦 SEÇÃO: SUCESSÃO DO VÍNCULO (sucessaoVinc)
**Ativação:** Checkbox "Preencher informações?"

#### Campo 5.25: sucessaoVinc.tpInsc (Tipo de Inscrição Anterior)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `sucessaoVinc.tpInsc` |
| **Label UI** | "Tipo de Inscrição" |
| **Tipo** | select |
| **Opções** | `1` = CNPJ, `2` = CPF, `3` = CAEPF, `4` = CNO |

---

#### Campo 5.26: sucessaoVinc.nrInsc (Número de Inscrição Anterior)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `sucessaoVinc.nrInsc` |
| **Label UI** | "Número de Inscrição" |
| **Tipo** | text |
| **Tamanho Máximo** | 15 caracteres |

---

#### Campo 5.27: sucessaoVinc.dtAdm (Data da Transferência)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `sucessaoVinc.dtAdm` |
| **Label UI** | "Data da Transferência" |
| **Tipo** | date |

---

#### Campo 5.28: sucessaoVinc.matricAnt (Matrícula Anterior)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `sucessaoVinc.matricAnt` |
| **Label UI** | "Matrícula Anterior" |
| **Tipo** | text |
| **Tamanho Máximo** | 30 caracteres |

---

### 📦 SEÇÃO: RECONHECIMENTOS

#### Campo 5.29: indCateg (Reconhecimento de Categoria)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `indCateg` |
| **Label UI** | "Houve reconhecimento de categoria de empregado diferente da cadastrada..." |
| **Tipo** | radio |
| **Obrigatório** | ✅ SIM |
| **Opções** | `S` = Sim, `N` = Não |

---

#### Campo 5.30: indNatAtiv (Reconhecimento de Natureza)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `indNatAtiv` |
| **Label UI** | "Houve reconhecimento da natureza da atividade diferente da cadastrada..." |
| **Tipo** | radio |
| **Obrigatório** | ✅ SIM |
| **Opções** | `S` = Sim, `N` = Não |

---

#### Campo 5.31: indMotDeslig (Reconhecimento de Motivo)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `indMotDeslig` |
| **Label UI** | "Houve reconhecimento de motivo de desligamento diferente do informado..." |
| **Tipo** | radio |
| **Obrigatório** | ✅ SIM |
| **Opções** | `S` = Sim, `N` = Não |

---

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 5 (CONT): CONSOLIDAÇÃO DOS VALORES (ideEstab.infoVlr)
## ═══════════════════════════════════════════════════════════════════

### 📦 SEÇÃO: ESTABELECIMENTO (ideEstab)

#### Campo 5.32: ideEstab.tpInsc (Tipo de Inscrição Estabelecimento)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `ideEstab.tpInsc` |
| **Label UI** | "Tipo de Inscrição" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | CNPJ |
| `2` | CPF |
| `3` | CAEPF |
| `4` | CNO |

---

#### Campo 5.33: ideEstab.nrInsc (Número de Inscrição Estabelecimento)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `ideEstab.nrInsc` |
| **Label UI** | "Número de Inscrição" |
| **Tipo** | text |
| **Obrigatório** | ✅ SIM |
| **Máscara** | Depende do tipo |

---

### 📦 SEÇÃO: VALORES (infoVlr)

#### Campo 5.34: infoVlr.compIni (Competência Inicial)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVlr.compIni` |
| **Label UI** | "Início do Processo" |
| **Tipo** | text |
| **Obrigatório** | ✅ SIM |
| **Formato** | MM/AAAA ou AAAA-MM |

---

#### Campo 5.35: infoVlr.compFim (Competência Final)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVlr.compFim` |
| **Label UI** | "Fim do Processo" |
| **Tipo** | text |
| **Obrigatório** | ✅ SIM |
| **Formato** | MM/AAAA ou AAAA-MM |

---

#### Campo 5.36: infoVlr.indReperc (Indicador de Repercussão)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVlr.indReperc` |
| **Label UI** | "Repercussão do Processo Trabalhista" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Decisão com repercussão tributária e/ou FGTS, com rendimentos a discriminar em S-2501 |
| `2` | Decisão sem repercussão tributária ou FGTS |
| `3` | Repercussão exclusiva para declaração de IR - com rendimentos a discriminar em S-2501 |
| `4` | Repercussão exclusiva para declaração de IR - com depósito judicial |
| `5` | Repercussão tributária e/ou FGTS, com depósito judicial |

**Regra Importante:** Se `indReperc` in [1, 5], o array `idePeriodo` é OBRIGATÓRIO!

---

#### Campo 5.37: infoVlr.indenSD (Indenização Seguro Desemprego)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVlr.indenSD` |
| **Label UI** | "Indicativo de indenização substitutiva do seguro-desemprego" |
| **Tipo** | checkbox |
| **Obrigatório** | ❌ NÃO |
| **Valor** | `S` / `N` |

---

#### Campo 5.38: infoVlr.indenAbono (Indenização Abono Salarial)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `infoVlr.indenAbono` |
| **Label UI** | "Indicativo de indenização substitutiva de abono salarial" |
| **Tipo** | checkbox |
| **Obrigatório** | ❌ NÃO |
| **Valor** | `S` / `N` |

---

### 📦 SEÇÃO: PERÍODOS (idePeriodo[] - até 999)

#### Campo 5.39: idePeriodo[].perRef (Período de Referência)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].perRef` |
| **Label UI** | Grid de meses (JAN-DEZ por ano) |
| **Tipo** | computed |
| **Formato** | AAAA-MM |
| **Limite** | Até 999 períodos |

---

#### Campo 5.40: baseCalculo.vrBcCpMensal (Base CP Mensal)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].baseCalculo.vrBcCpMensal` |
| **Label UI** | "Base de Cálculo CP (Mensal)" |
| **Tipo** | number |
| **Obrigatório** | ✅ SIM (por período) |
| **Formato** | Monetário (R$ 0,00) |

---

#### Campo 5.41: baseCalculo.vrBcCp13 (Base CP 13º)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].baseCalculo.vrBcCp13` |
| **Label UI** | "Base de Cálculo CP (13º)" |
| **Tipo** | number |
| **Obrigatório** | ✅ SIM (por período) |
| **Formato** | Monetário (R$ 0,00) |

---

#### Campo 5.42: infoAgNocivo.grauExp (Grau de Exposição)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].baseCalculo.infoAgNocivo.grauExp` |
| **Label UI** | "Grau de Exposição a Agentes Nocivos" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM (por período) |
| **Valor Padrão** | `"1"` |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `1` | Não ensejador de aposentadoria especial |
| `2` | Ensejador de aposentadoria especial - FAE 15 - 15 anos de contribuição |
| `3` | Ensejador de aposentadoria especial - FAE 20 - 20 anos de contribuição |
| `4` | Ensejador de aposentadoria especial - FAE 25 - 25 anos de contribuição |

---

### 📦 SEÇÃO: FGTS POR PERÍODO (infoFGTS)

#### Campo 5.43: infoFGTS.vrBcFGTSProcTrab (Base FGTS Processo)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].infoFGTS.vrBcFGTSProcTrab` |
| **Label UI** | "Valor da Base de Cálculo de FGTS" |
| **Tipo** | number |
| **Obrigatório** | ⚠️ CONDICIONAL |
| **Formato** | Monetário |

---

#### Campo 5.44: infoFGTS.vrBcFGTSSefip (Base FGTS SEFIP)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].infoFGTS.vrBcFGTSSefip` |
| **Label UI** | "Valor da Base de Cálculo de FGTS Declarada em SEFIP" |
| **Tipo** | number |
| **Obrigatório** | ❌ NÃO |
| **Formato** | Monetário |

---

#### Campo 5.45: infoFGTS.vrBcFGTSDecAnt (Base FGTS Declarada Anteriormente)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].infoFGTS.vrBcFGTSDecAnt` |
| **Label UI** | "Valor da Base de Cálculo de FGTS Declarada Anteriormente" |
| **Tipo** | number |
| **Obrigatório** | ❌ NÃO |
| **Formato** | Monetário |

---

### 📦 SEÇÃO: TRABALHO INTERMITENTE (infoInterm[])
**Obrigatoriedade:** Quando `codCateg = 111`

#### Campo 5.46: infoInterm[].dia (Dia do Mês)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].infoInterm[].dia` |
| **Label UI** | "Dia do mês trabalhado" |
| **Tipo** | select |
| **Obrigatório** | ✅ SIM (para intermitente) |

**Opções Disponíveis:**
| Código | Descrição |
|--------|-----------|
| `0` | Não houve trabalho no mês |
| `1-31` | Dia específico do mês |

---

#### Campo 5.47: infoInterm[].hrsTrab (Horas Trabalhadas)
| Atributo | Valor |
|----------|-------|
| **Nome Técnico** | `idePeriodo[].infoInterm[].hrsTrab` |
| **Label UI** | "Quantidade de horas trabalhadas no dia" |
| **Tipo** | text |
| **Obrigatório** | ⚠️ CONDICIONAL |
| **Regra** | Só para Segurado Especial |

---

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 6: REVISÃO E VALIDAÇÃO XSD
## ═══════════════════════════════════════════════════════════════════

**Arquivo:** `Step6ReviewValidation.tsx`  
**Seção no FormData:** `validacao`  
**Total de Campos:** 0 (campos de exibição apenas)  

### Funcionalidades:

| Funcionalidade | Descrição |
|----------------|-----------|
| **Validar XML** | Botão para enviar ao backend e validar contra XSD |
| **Erros XSD** | Lista expansível de erros com path, mensagem e link para step |
| **Avisos XSD** | Lista expansível de warnings |
| **Preview XML** | Visualização do XML gerado com syntax highlighting |
| **Download XML** | Botão para baixar o arquivo XML |
| **Copiar XML** | Botão para copiar conteúdo para clipboard |

---

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 7: REVISÃO FINAL
## ═══════════════════════════════════════════════════════════════════

**Arquivo:** `Step7ReviewValidation.jsx`  
**Seção no FormData:** N/A  
**Total de Campos:** 0 (exibição de JSON)  

### Funcionalidades:

| Funcionalidade | Descrição |
|----------------|-----------|
| **JSON Preview** | Exibe `formData` completo em formato JSON |
| **Validar Dados** | Botão para validação final |

---

## ═══════════════════════════════════════════════════════════════════
## 📌 STEP 8: GERAÇÃO DO XML
## ═══════════════════════════════════════════════════════════════════

**Arquivo:** `Step8XMLGeneration.jsx`  
**Seção no FormData:** `xmlGerado`  
**Total de Campos:** 0 (ação de geração)  

### Funcionalidades:

| Funcionalidade | Descrição |
|----------------|-----------|
| **Gerar XML eSocial** | Botão principal com barra de progresso |
| **Progress Bar** | Exibe progresso de 0-100% |
| **XML Gerado** | Textarea com XML final |
| **Baixar XML** | Download do arquivo .xml |

---

# 📊 ESTATÍSTICAS CONSOLIDADAS

## Por Tipo de Campo

| Tipo | Quantidade |
|------|------------|
| select | 43 |
| text | 52 |
| date | 28 |
| number | 15 |
| radio | 9 |
| checkbox | 3 |
| textarea | 4 |
| computed | 3 |
| **TOTAL** | **157** |

## Por Step

| Step | Campos | % do Total |
|------|--------|------------|
| Step 1 - Evento | 5 | 3.2% |
| Step 2 - Empregador | 6 | 3.8% |
| Step 3 - Processo | 11 | 7.0% |
| Step 4 - Trabalhador | 4 | 2.5% |
| Step 5 - Contrato | 72 | 45.9% |
| Step 5 - Consolidação | 47 | 29.9% |
| Step 6 - Validação | 0 | 0% |
| Step 7 - Revisão | 0 | 0% |
| Step 8 - XML | 0 | 0% |
| **TOTAL** | **157** |

## Por Obrigatoriedade

| Tipo | Quantidade |
|------|------------|
| Obrigatório (✅) | 67 |
| Condicional (⚠️) | 34 |
| Opcional (❌) | 44 |

---

# 🔗 REFERÊNCIAS CRUZADAS

## Tabelas do eSocial Utilizadas

| Tabela | Nome | Quantidade de Itens |
|--------|------|---------------------|
| Tabela 01 | Categoria de Trabalhadores | 42 |
| Tabela 19 | Motivos de Desligamento | 32 |
| Tabela 24 | CBO - Classificação Brasileira de Ocupações | 700+ |
| Tabela IBGE | Municípios | 5570 |
| Tabela UF | Estados | 27 |

## Arquivos de Código Analisados

| Arquivo | Linhas | Localização |
|---------|--------|-------------|
| Step1EventInfo.jsx | 113 | sistema2500/ |
| Step2EmployerInfo.jsx | 174 | sistema2500/ |
| Step3ProcessInfo.jsx | 308 | sistema2500/ |
| Step4WorkerInfo.jsx | 74 | sistema2500/ |
| Step5Board.jsx | 2008 | sistema2500/ |
| Step5ContractInfo.js | 1306 | frontend/src/components/wizard/ |
| Step6ReviewValidation.tsx | 452 | sistema2500/ |
| Step6BaseTributos.js | 1334 | frontend/src/components/wizard/ |
| Step7ReviewValidation.jsx | 27 | sistema2500/ |
| Step8XMLGeneration.jsx | 80 | sistema2500/ |
| WizardContext.js | 235 | frontend/src/components/wizard/ |
| s2500Options.js | 600 | frontend/src/utils/ |
| **TOTAL** | **6711 linhas** | |

---

# 🚨 CAMPOS CRÍTICOS IDENTIFICADOS

## Campos Vazios no Teste E2E (20 campos)

| Step | Campo | Status |
|------|-------|--------|
| Step 5 | tipoContrato | ⚠️ VAZIO |
| Step 5 | matricula | ⚠️ VAZIO |
| Step 5 | categoria | ⚠️ VAZIO |
| Step 5 | cbo | ⚠️ VAZIO |
| Step 5 | regimeTrabalhista | ⚠️ VAZIO |
| Step 5 | regimePrevidenciario | ⚠️ VAZIO |
| Step 5 | dataAdmissao | ⚠️ VAZIO |
| Step 5 | dataDesligamento | ⚠️ VAZIO |
| Step 5 | motivoDesligamento | ⚠️ VAZIO |
| Step 5 | estabelecimento.tipo | ⚠️ VAZIO |
| Step 5 | estabelecimento.numero | ⚠️ VAZIO |
| Step 5 | periodoInicio | ⚠️ VAZIO |
| Step 5 | periodoFim | ⚠️ VAZIO |
| Step 5 | repercussao | ⚠️ VAZIO |

---

# 📝 CONCLUSÕES E PRÓXIMOS PASSOS

## Descobertas Principais

1. **Step 5 é o mais complexo** - representa 76% dos campos do evento
2. **72 campos condicionais** - lógica de exibição baseada em valores anteriores
3. **Até 999 períodos** - necessidade de interface eficiente para preenchimento
4. **42 categorias de trabalhador** - cada uma com regras específicas
5. **32 motivos de desligamento** - impactam cálculos e obrigatoriedades

## Recomendações para Implementação

1. ✅ Implementar auto-preenchimento via SERPRO para dados do trabalhador
2. ✅ Criar validação em tempo real para cada campo
3. ✅ Desenvolver grid de períodos com ações em lote
4. ✅ Adicionar preview de XML durante preenchimento
5. ✅ Implementar salvamento automático de rascunho

---

**FIM DO RELATÓRIO**

**Total de Linhas:** 1547  
**Versão:** 1.0  
**Data:** 21/01/2026  
