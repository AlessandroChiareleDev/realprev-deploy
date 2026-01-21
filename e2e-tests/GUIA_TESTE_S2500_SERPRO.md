# 🗺️ GUIA COMPLETO - Teste E2E S-2500 com SERPRO

## 📋 Dados de Teste

| Campo | Valor |
|-------|-------|
| **CNPJ Empresa** | `72.381.189/0001-10` |
| **CPF Funcionário** | `174.535.967-26` |
| **Usuário** | `Xande` |
| **Senha** | `1234` |

---

## 🔄 FLUXO COMPLETO DO TESTE

```
LOGIN → CRIAR EMPRESA → CRIAR FUNCIONÁRIO → WIZARD S-2500 (8 Steps) → XML
```

---

## 📍 ETAPA 1: LOGIN

### Ações:
1. ✅ Abrir `http://localhost:3000/login`
2. ✅ Digitar `Xande` no campo **Usuário**
3. ✅ Digitar `1234` no campo **Senha**
4. ✅ Clicar no botão **Entrar**

### O que deve acontecer:
- ⏳ Página redireciona para Dashboard/Home
- ⏳ Menu lateral aparece com opções (Empresas, Funcionários, etc)
- ⏳ Nome do usuário aparece no topo

### Screenshot esperado:
![Login](screenshots/01-login.png)

---

## 📍 ETAPA 2: CRIAR EMPRESA VIA SERPRO

### Ações:
1. ✅ Clicar no menu **"Empresas"** (lado esquerdo)
2. ✅ Clicar no botão **"Nova Empresa"** ou **"+"**
3. ⏳ Modal de cadastro abre
4. ✅ Digitar `72381189000110` no campo **CNPJ**
5. ✅ Clicar no botão **"SERPRO"** (ao lado do campo CNPJ)

### O que deve acontecer após clicar em SERPRO:
```
┌─────────────────────────────────────────────────────────────┐
│  🔄 Loading... (1-15 segundos)                              │
│                                                             │
│  Campos que devem PREENCHER AUTOMATICAMENTE:                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Razão Social: [NOME DA EMPRESA LTDA...........]     │   │
│  │ Nome Fantasia: [NOME FANTASIA.................]     │   │
│  │ CEP: [00000-000]                                    │   │
│  │ Endereço: [RUA TAL, 123.....................]       │   │
│  │ Bairro: [CENTRO............................]        │   │
│  │ Cidade: [SÃO PAULO.........................]        │   │
│  │ UF: [SP]                                            │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

6. ✅ Verificar se campos foram preenchidos
7. ✅ Clicar em **"Salvar"** ou **"Cadastrar"**

### O que deve acontecer:
- ⏳ Toast/mensagem de sucesso: "Empresa cadastrada com sucesso"
- ⏳ Modal fecha
- ⏳ Empresa aparece na lista

### Screenshot esperado:
![Empresa SERPRO](screenshots/02-empresa-serpro.png)

---

## 📍 ETAPA 3: CRIAR FUNCIONÁRIO VIA SERPRO

### Ações:
1. ✅ Clicar no menu **"Funcionários"** (lado esquerdo)
2. ⏳ Página mostra cards de empresas
3. ✅ Clicar no card da empresa criada (ou primeira disponível)
4. ⏳ Lista de funcionários da empresa aparece
5. ✅ Clicar no botão **"Novo Funcionário"** ou **"+"**
6. ⏳ Modal de cadastro abre
7. ✅ Digitar `174.535.967-26` no campo **CPF**
8. ✅ Clicar no botão **"SERPRO"** ou **"🔍"**

### O que deve acontecer após clicar em SERPRO:
```
┌─────────────────────────────────────────────────────────────┐
│  🔄 Loading... (1-15 segundos)                              │
│                                                             │
│  Campos que devem PREENCHER AUTOMATICAMENTE:                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Nome: [NOME COMPLETO DO FUNCIONÁRIO........]        │   │
│  │ Data Nascimento: [DD/MM/AAAA]                       │   │
│  │ Sexo: [Masculino/Feminino]                          │   │
│  │ (outros campos conforme retorno SERPRO)             │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

9. ✅ Verificar se campos foram preenchidos
10. ✅ Preencher **Matrícula** (se obrigatório): `MAT123456`
11. ✅ Clicar em **"Salvar"** ou **"Cadastrar"**

### O que deve acontecer:
- ⏳ Toast/mensagem de sucesso
- ⏳ Modal fecha
- ⏳ Funcionário aparece na lista com botão **"S-2500"**

### Screenshot esperado:
![Funcionário SERPRO](screenshots/03-funcionario-serpro.png)

---

## 📍 ETAPA 4: INICIAR WIZARD S-2500

### Ações:
1. ✅ Na lista de funcionários, localizar o funcionário criado
2. ✅ Clicar no botão **"S-2500"** ao lado do funcionário

### O que deve acontecer:
- ⏳ Navegação para `/wizard-s2500`
- ⏳ Wizard abre no **Step 1**
- ⏳ Dados do empregador e trabalhador PRÉ-PREENCHIDOS

---

## 📍 ETAPA 5: WIZARD S-2500 - TODOS OS STEPS

### 🔹 STEP 1: EVENTO

**Localização visual:**
```
┌─────────────────────────────────────────────────────────────┐
│  STEP 1 - EVENTO                              [1] 2 3 4 ... │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Tipo de Arquivo (indRetif):  [▼ 1 - Original          ]   │
│                                                             │
│  Ambiente (tpAmb):            [▼ 2 - Produção Restrita ]   │
│                                                             │
│  Processo de Emissão:         [▼ 1 - Aplicação Própria ]   │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                              [Voltar]  [Próximo →]          │
└─────────────────────────────────────────────────────────────┘
```

**Ações:**
1. ✅ Selecionar **tpAmb** = `2 - Produção Restrita`
2. ✅ Clicar **"Próximo"**

---

### 🔹 STEP 2: EMPREGADOR

**Localização visual:**
```
┌─────────────────────────────────────────────────────────────┐
│  STEP 2 - EMPREGADOR                          1 [2] 3 4 ... │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Tipo Inscrição (tpInsc):     [▼ 1 - CNPJ              ]   │
│                                                             │
│  Nº Inscrição (nrInsc):       [72381189000110__________]   │
│                               ↑ PRÉ-PREENCHIDO!            │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                              [← Voltar]  [Próximo →]        │
└─────────────────────────────────────────────────────────────┘
```

**Verificações:**
- ⏳ CNPJ deve estar **PRÉ-PREENCHIDO** com `72381189000110`
- ⏳ Se vazio, preencher manualmente

**Ações:**
1. ✅ Verificar se CNPJ está preenchido
2. ✅ Clicar **"Próximo"**

---

### 🔹 STEP 3: PROCESSO

**Localização visual:**
```
┌─────────────────────────────────────────────────────────────┐
│  STEP 3 - PROCESSO                            1 2 [3] 4 ... │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Origem (origem):             [▼ 1 - Justiça do Trabalho]  │
│                                                             │
│  ═══════ PROCESSO JUDICIAL ═══════                         │
│                                                             │
│  Nº Processo:    [0001234-56.2024.5.02.0001_____________]  │
│                                                             │
│  Data Sentença:  [2024-12-15]                              │
│                                                             │
│  UF Vara:        [▼ SP                                  ]  │
│                                                             │
│  Cód. Município: [3550308_______] (São Paulo)              │
│                                                             │
│  ID Vara:        [1_____________]                          │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                              [← Voltar]  [Próximo →]        │
└─────────────────────────────────────────────────────────────┘
```

**Ações:**
1. ✅ Selecionar **origem** = `1 - Justiça do Trabalho`
2. ✅ Preencher **Nº Processo** = `0001234-56.2024.5.02.0001`
3. ✅ Preencher **Data Sentença** = `2024-12-15`
4. ✅ Selecionar **UF Vara** = `SP`
5. ✅ Preencher **Cód. Município** = `3550308`
6. ✅ Preencher **ID Vara** = `1`
7. ✅ Clicar **"Próximo"**

---

### 🔹 STEP 4: TRABALHADOR

**Localização visual:**
```
┌─────────────────────────────────────────────────────────────┐
│  STEP 4 - TRABALHADOR                         1 2 3 [4] ... │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  CPF:            [17453596726_____]                        │
│                  ↑ PRÉ-PREENCHIDO!                         │
│                                                             │
│  Nome:           [NOME DO FUNCIONÁRIO_______]              │
│                  ↑ PRÉ-PREENCHIDO!                         │
│                                                             │
│  Data Nascimento: [1990-05-15]                             │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                              [← Voltar]  [Próximo →]        │
└─────────────────────────────────────────────────────────────┘
```

**Verificações:**
- ⏳ CPF deve estar **PRÉ-PREENCHIDO** com `17453596726`
- ⏳ Nome deve estar **PRÉ-PREENCHIDO**

**Ações:**
1. ✅ Verificar se dados estão preenchidos
2. ✅ Clicar **"Próximo"**

---

### 🔹 STEP 5: CONTRATO

**Localização visual:**
```
┌─────────────────────────────────────────────────────────────┐
│  STEP 5 - CONTRATO                            ... 4 [5] 6 ..│
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Tipo Contrato (tpContr):     [▼ 5 - Reconhec. Vínculo  ]  │
│                                                             │
│  Contrato no eSocial (indContr): [▼ N - Não cadastrado  ]  │
│                                                             │
│  ═══════ INFORMAÇÕES COMPLEMENTARES ═══════                │
│  (aparece quando indContr = N)                             │
│                                                             │
│  Categoria:      [▼ 101 - Empregado Geral               ]  │
│                                                             │
│  CBO:            [▼ 411005 - Auxiliar Administrativo    ]  │
│                                                             │
│  Natureza Atividade: [▼ 1 - Urbano                      ]  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                              [← Voltar]  [Próximo →]        │
└─────────────────────────────────────────────────────────────┘
```

**Ações:**
1. ✅ Selecionar **tpContr** = `5 - Reconhecimento de vínculo`
2. ✅ Selecionar **indContr** = `N - Não cadastrado no eSocial`
3. ⏳ Seção **infoCompl** deve aparecer
4. ✅ Selecionar **codCateg** = `101 - Empregado geral`
5. ✅ Selecionar **CBO** (se disponível)
6. ✅ Clicar **"Próximo"**

---

### 🔹 STEP 6: BASES E TRIBUTOS

**Localização visual:**
```
┌─────────────────────────────────────────────────────────────┐
│  STEP 6 - BASES E TRIBUTOS                    ... 5 [6] 7 ..│
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ═══════ IDENTIFICAÇÃO DO ESTABELECIMENTO ═══════          │
│                                                             │
│  Tipo Inscrição:  [▼ 1 - CNPJ                           ]  │
│  Nº Inscrição:    [72381189000110_______]                  │
│                                                             │
│  ═══════ INFORMAÇÕES DE VALOR ═══════                      │
│                                                             │
│  Competência Inicial: [2024-01]                            │
│  Competência Final:   [2024-06]                            │
│                                                             │
│  Indicador Repercussão: [▼ 1 - Com repercussão tributária] │
│                                                             │
│  ═══════ PERÍODOS (quando indReperc=1) ═══════             │
│                                                             │
│  Período: 2024-01  Base INSS: [R$ 3.500,00]                │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                              [← Voltar]  [Próximo →]        │
└─────────────────────────────────────────────────────────────┘
```

**Ações:**
1. ✅ Preencher **compIni** = `2024-01`
2. ✅ Preencher **compFim** = `2024-06`
3. ✅ Selecionar **indReperc** = `1 - Com repercussão tributária`
4. ⏳ Seção de períodos deve aparecer
5. ✅ Clicar **"Próximo"**

---

### 🔹 STEP 7: VALIDAÇÃO

**Localização visual:**
```
┌─────────────────────────────────────────────────────────────┐
│  STEP 7 - VALIDAÇÃO                           ... 6 [7] 8   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ✅ Evento                    OK                            │
│  ✅ Empregador                OK                            │
│  ✅ Processo                  OK                            │
│  ✅ Trabalhador               OK                            │
│  ✅ Contrato                  OK                            │
│  ⚠️ Bases e Tributos          1 aviso                       │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│  ERROS (0):                                                 │
│  (nenhum erro)                                              │
│                                                             │
│  AVISOS (1):                                                │
│  ⚠️ Período 2024-02 sem valores de base                     │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                              [← Voltar]  [Próximo →]        │
└─────────────────────────────────────────────────────────────┘
```

**Verificações:**
- ⏳ Se houver **ERROS** (vermelho): Voltar e corrigir
- ⏳ **AVISOS** (amarelo): Pode continuar
- ⏳ Tudo **OK** (verde): Perfeito!

**Ações:**
1. ✅ Verificar se há erros
2. ✅ Clicar **"Próximo"**

---

### 🔹 STEP 8: GERAÇÃO XML

**Localização visual:**
```
┌─────────────────────────────────────────────────────────────┐
│  STEP 8 - GERAÇÃO XML                         ... 7 [8] ✓   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│        [🔄 GERAR XML]                                       │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ <?xml version="1.0" encoding="UTF-8"?>              │   │
│  │ <eSocial xmlns="http://www.esocial.gov.br/...">     │   │
│  │   <evtProcTrab Id="ID...">                          │   │
│  │     <ideEvento>                                     │   │
│  │       <indRetif>1</indRetif>                        │   │
│  │       <tpAmb>2</tpAmb>                              │   │
│  │       ...                                           │   │
│  │     </ideEvento>                                    │   │
│  │     <ideEmpregador>                                 │   │
│  │       <tpInsc>1</tpInsc>                            │   │
│  │       <nrInsc>72381189</nrInsc>                     │   │
│  │     </ideEmpregador>                                │   │
│  │     ...                                             │   │
│  │   </evtProcTrab>                                    │   │
│  │ </eSocial>                                          │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│        [📋 COPIAR]    [💾 BAIXAR]    [📤 ENVIAR]           │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Ações:**
1. ✅ Clicar em **"Gerar XML"**
2. ⏳ XML deve aparecer na área de texto
3. ✅ Verificar se XML contém:
   - `<?xml version="1.0"`
   - `<eSocial xmlns=`
   - `<evtProcTrab`
   - `<ideEmpregador>`
   - `<ideTrab>`
   - `<infoContr>`
4. ✅ (Opcional) Clicar **"Baixar"** para salvar arquivo
5. ✅ (Opcional) Clicar **"Copiar"** para área de transferência

---

## ✅ CHECKLIST FINAL

### O teste foi bem sucedido se:

| # | Verificação | Status |
|---|-------------|--------|
| 1 | Login funcionou | ⬜ |
| 2 | Empresa foi criada via SERPRO (campos preenchidos automaticamente) | ⬜ |
| 3 | Funcionário foi criado via SERPRO (nome veio automático) | ⬜ |
| 4 | Botão S-2500 apareceu ao lado do funcionário | ⬜ |
| 5 | Wizard abriu no Step 1 | ⬜ |
| 6 | Step 2 - CNPJ estava pré-preenchido | ⬜ |
| 7 | Step 4 - CPF e Nome estavam pré-preenchidos | ⬜ |
| 8 | Conseguiu avançar pelos 8 steps sem erros | ⬜ |
| 9 | Step 7 - Validação passou (sem erros críticos) | ⬜ |
| 10 | Step 8 - XML foi gerado corretamente | ⬜ |

---

## 🐛 POSSÍVEIS PROBLEMAS

### SERPRO não retorna dados
**Causa:** API SERPRO pode estar offline ou credenciais inválidas
**Solução:** Preencher campos manualmente

### Campos não pré-preenchidos no Wizard
**Causa:** Dados do funcionário/empresa não foram salvos corretamente
**Solução:** Verificar se cadastro foi salvo, voltar e refazer

### Erro de validação no Step 7
**Causa:** Campos obrigatórios não preenchidos
**Solução:** Voltar para o step indicado e preencher

### XML não gera
**Causa:** Erro de validação pendente
**Solução:** Verificar Step 7, corrigir erros

---

## 📁 Estrutura de Screenshots Esperados

```
test-results/screenshots/
├── serpro-01-pagina-empresas-*.png
├── serpro-02-modal-nova-empresa-*.png
├── serpro-03-cnpj-preenchido-*.png
├── serpro-04-serpro-preencheu-*.png
├── serpro-05-campos-preenchidos-*.png
├── serpro-06-empresa-salva-*.png
├── serpro-10-pagina-funcionarios-*.png
├── serpro-11-empresa-selecionada-*.png
├── serpro-12-modal-novo-funcionario-*.png
├── serpro-13-cpf-preenchido-*.png
├── serpro-14-serpro-preencheu-*.png
├── serpro-20-funcionarios-da-empresa-*.png
├── serpro-21-wizard-iniciado-*.png
├── serpro-22-step1-evento-*.png
├── serpro-23-step2-empregador-*.png
├── serpro-24-step3-processo-*.png
├── serpro-25-step4-trabalhador-*.png
├── serpro-26-step5-contrato-*.png
├── serpro-27-step6-tributos-*.png
├── serpro-28-step7-validacao-*.png
├── serpro-29-step8-antes-gerar-*.png
└── serpro-30-step8-xml-gerado-*.png
```

---

## 🚀 Como Executar o Teste

```powershell
# 1. Navegar para a pasta de testes
cd c:\Users\NITRO\Documents\GitHub\Projeto\e2e-tests

# 2. Executar teste (modo visual)
npx playwright test s2500-fluxo-completo-serpro.spec.js --headed

# 3. Ver relatório
npx playwright show-report
```

---

**Última atualização:** 21/01/2026
