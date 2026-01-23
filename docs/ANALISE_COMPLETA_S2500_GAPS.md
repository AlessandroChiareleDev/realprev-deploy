# 📋 ANÁLISE COMPLETA S-2500 - GAPS E PLANO DE IMPLEMENTAÇÃO

**Data:** 2025-01-20  
**Versão XSD:** S-1.3 (evtProcTrab.xsd - 978 linhas)  
**Objetivo:** Deixar S-2500 100% completo e validado contra XSD oficial

---

## 🎯 RESUMO EXECUTIVO

O S-2500 (Processo Trabalhista) é o evento que declara informações sobre processos judiciais ou acordos CCP/NINTER. Este evento é **PRÉ-REQUISITO** para o S-2501.

### Status Atual
- **Wizard existente:** 8 Steps parcialmente implementados
- **XSD campos totais:** ~120 campos
- **Campos implementados:** ~40 (33%)
- **Campos faltantes:** ~80 (67%)
- **Gerador XML backend:** ❌ NÃO EXISTE

---

## 📊 ESTRUTURA DO XSD evtProcTrab.xsd

### Hierarquia Completa

```
eSocial
└── evtProcTrab (Id)
    ├── ideEvento
    │   ├── indRetif (1=original, 2=retificação)
    │   ├── nrRecibo (se retificação)
    │   ├── tpAmb (1=produção, 2=homologação)
    │   ├── procEmi (1-4)
    │   └── verProc
    │
    ├── ideEmpregador
    │   ├── tpInsc (1=CNPJ, 2=CPF)
    │   ├── nrInsc
    │   └── ideResp (responsabilidade indireta) ❌
    │       ├── tpInsc
    │       ├── nrInsc
    │       ├── dtAdmRespDir
    │       └── matRespDir
    │
    ├── infoProcesso
    │   ├── origem (1=judicial, 2=CCP/NINTER)
    │   ├── nrProcTrab
    │   ├── obsProcTrab
    │   └── dadosCompl
    │       ├── infoProcJud (se origem=1)
    │       │   ├── dtSent
    │       │   ├── ufVara
    │       │   ├── codMunic
    │       │   └── idVara
    │       └── infoCCP (se origem=2)
    │           ├── dtCCP
    │           ├── tpCCP (1-3)
    │           └── cnpjCCP
    │
    └── ideTrab
        ├── cpfTrab
        ├── nmTrab
        ├── dtNascto
        ├── ideSeqTrab
        └── infoContr (maxOccurs=99) ⚠️ COMPLEXO
            ├── tpContr (1-9)
            ├── indContr (S/N)
            ├── dtAdmOrig
            ├── indReint (S/N)
            ├── indCateg (S/N)
            ├── indNatAtiv (S/N)
            ├── indMotDeslig (S/N)
            ├── matricula
            ├── codCateg
            ├── dtInicio
            ├── infoCompl ❌
            │   ├── codCBO
            │   ├── natAtividade
            │   ├── remuneracao[] ❌
            │   └── infoVinc ❌
            ├── mudCategAtiv[] ❌
            ├── unicContr[] ❌
            └── ideEstab
                ├── tpInsc
                ├── nrInsc
                └── infoVlr ⚠️
                    ├── compIni
                    ├── compFim
                    ├── indReperc (1-5)
                    ├── indenSD
                    ├── indenAbono
                    ├── abono[] ❌
                    └── idePeriodo[] (maxOccurs=999) ⚠️
                        ├── perRef
                        ├── baseCalculo
                        │   ├── vrBcCpMensal
                        │   ├── vrBcCp13
                        │   └── infoAgNocivo ⚠️
                        ├── infoFGTS ⚠️
                        ├── baseMudCateg ❌
                        └── infoInterm[] ❌
```

---

## ✅ CAMPOS IMPLEMENTADOS NO WIZARD ATUAL

### Step 1 - Evento (Step1EventInfo.js)
| Campo | Status | Observação |
|-------|--------|------------|
| indRetif | ✅ | |
| nrRecibo | ✅ | Condicional |
| tpAmb | ✅ | |
| procEmi | ✅ | |
| verProc | ✅ | Hardcoded |

### Step 2 - Empregador (Step2EmployerInfo.js)
| Campo | Status | Observação |
|-------|--------|------------|
| tpInsc | ✅ | |
| nrInsc | ✅ | |
| ideResp | ❌ | **NÃO IMPLEMENTADO** |

### Step 3 - Processo (Step3ProcessInfo.js)
| Campo | Status | Observação |
|-------|--------|------------|
| origem | ✅ | |
| nrProcTrab | ✅ | Com formatação |
| obsProcTrab | ❌ | Falta campo |
| infoProcJud.dtSent | ✅ | |
| infoProcJud.ufVara | ✅ | |
| infoProcJud.codMunic | ✅ | |
| infoProcJud.idVara | ✅ | |
| infoCCP.dtCCP | ✅ | |
| infoCCP.tpCCP | ✅ | |
| infoCCP.cnpjCCP | ⚠️ | Falta validação |

### Step 4 - Trabalhador (Step4WorkerInfo.js)
| Campo | Status | Observação |
|-------|--------|------------|
| cpfTrab | ✅ | |
| nmTrab | ✅ | |
| dtNascto | ✅ | |
| ideSeqTrab | ⚠️ | Existe mas não validado |

### Step 5 - Contrato (Step5ContractInfo.js) - MUITO INCOMPLETO
| Campo | Status | Observação |
|-------|--------|------------|
| tpContr | ⚠️ | Só 3 opções (XSD tem 9) |
| indContr | ⚠️ | Valores errados |
| dtAdmOrig | ✅ | |
| indReint | ⚠️ | |
| indCateg | ❌ | **FALTA** |
| indNatAtiv | ❌ | **FALTA** |
| indMotDeslig | ❌ | **FALTA** |
| matricula | ✅ | |
| codCateg | ⚠️ | Lista incompleta |
| dtInicio | ⚠️ | |
| infoCompl | ❌ | **TODO GRUPO FALTA** |
| infoVinc | ❌ | **TODO GRUPO FALTA** |
| ideEstab | ❌ | **TODO GRUPO FALTA** |
| infoVlr | ❌ | **TODO GRUPO FALTA** |

### Step 6 - Bases/Tributos (Step6BaseTributos.js)
| Campo | Status | Observação |
|-------|--------|------------|
| perRef | ✅ | |
| vrBcCpMensal | ✅ | |
| vrBcCp13 | ✅ | |
| infoAgNocivo.grauExp | ✅ | |
| infoFGTS | ❌ | **FALTA** |
| baseMudCateg | ❌ | **FALTA** |

### Step 7 - Validação (Step7Validation.js)
- ⚠️ Apenas placeholder
- ❌ Não valida contra XSD

### Step 8 - XML (Step8XMLGeneration.js)
- ⚠️ Gera XML incompleto
- ❌ Não usa backend
- ❌ Não envia para governo

---

## ❌ CAMPOS FALTANTES (CRÍTICOS)

### 1. ideResp - Responsabilidade Indireta
```xml
<ideResp>
  <tpInsc>1</tpInsc>
  <nrInsc>12345678000190</nrInsc>
  <dtAdmRespDir>2020-01-15</dtAdmRespDir>
  <matRespDir>MAT001</matRespDir>
</ideResp>
```
**Quando obrigatório:** Se tpContr = [8] (responsabilidade indireta)

### 2. infoCompl - Informações Complementares do Contrato
```xml
<infoCompl>
  <codCBO>411005</codCBO>
  <natAtividade>1</natAtividade>
  <remuneracao>
    <dtRemun>2020-01-01</dtRemun>
    <vrSalFx>3500.00</vrSalFx>
    <undSalFixo>5</undSalFixo>
    <dscSalVar>Comissão 10%</dscSalVar>
  </remuneracao>
  <infoVinc>
    <tpRegTrab>1</tpRegTrab>
    <tpRegPrev>1</tpRegPrev>
    <dtAdm>2020-01-15</dtAdm>
    <tmpParc>0</tmpParc>
    <duracao>
      <tpContr>1</tpContr>
    </duracao>
    <infoDeslig>
      <dtDeslig>2023-06-30</dtDeslig>
      <mtvDeslig>02</mtvDeslig>
    </infoDeslig>
  </infoVinc>
</infoCompl>
```
**Quando obrigatório:** Se indContr = [N] (contrato não no eSocial)

### 3. mudCategAtiv - Mudança de Categoria
```xml
<mudCategAtiv>
  <codCateg>101</codCateg>
  <natAtividade>1</natAtividade>
  <dtMudCategAtiv>2021-06-01</dtMudCategAtiv>
</mudCategAtiv>
```
**Quando obrigatório:** Se indCateg = [S] ou indNatAtiv = [S]

### 4. unicContr - Unicidade Contratual
```xml
<unicContr>
  <matUnic>MAT002</matUnic>
  <codCateg>101</codCateg>
  <dtInicio>2018-03-01</dtInicio>
</unicContr>
```
**Quando obrigatório:** Se tpContr = [9]

### 5. ideEstab + infoVlr - Estabelecimento e Valores
```xml
<ideEstab>
  <tpInsc>1</tpInsc>
  <nrInsc>12345678000190</nrInsc>
  <infoVlr>
    <compIni>2020-01</compIni>
    <compFim>2023-06</compFim>
    <indReperc>1</indReperc>
    <indenSD>S</indenSD>
    <indenAbono>N</indenAbono>
    <idePeriodo>
      <perRef>2020-01</perRef>
      <baseCalculo>
        <vrBcCpMensal>3500.00</vrBcCpMensal>
        <vrBcCp13>0.00</vrBcCp13>
        <infoAgNocivo>
          <grauExp>1</grauExp>
        </infoAgNocivo>
      </baseCalculo>
      <infoFGTS>
        <vrBcFGTSProcTrab>3500.00</vrBcFGTSProcTrab>
        <vrBcFGTSSefip>0.00</vrBcFGTSSefip>
        <vrBcFGTSDecAnt>0.00</vrBcFGTSDecAnt>
      </infoFGTS>
    </idePeriodo>
  </infoVlr>
</ideEstab>
```
**SEMPRE obrigatório**

### 6. infoFGTS - Informações de FGTS
```xml
<infoFGTS>
  <vrBcFGTSProcTrab>3500.00</vrBcFGTSProcTrab>
  <vrBcFGTSSefip>0.00</vrBcFGTSSefip>
  <vrBcFGTSDecAnt>0.00</vrBcFGTSDecAnt>
</infoFGTS>
```
**Obrigatório para geração de guia FGTS Digital**

### 7. infoInterm - Trabalho Intermitente
```xml
<infoInterm>
  <dia>15</dia>
</infoInterm>
```
**Quando obrigatório:** Se codCateg = [111]

---

## 📊 COMPARATIVO: WIZARD ATUAL vs SISTEMA2500

O sistema2500/Step5Board.jsx (2008 linhas) é MUITO mais completo:

| Funcionalidade | Wizard Atual | Sistema2500 |
|----------------|--------------|-------------|
| tpContr 9 opções | ❌ 3 opções | ✅ Todas |
| Remuneração múltipla | ❌ | ✅ Array |
| Sucessão vínculo | ❌ | ✅ Completo |
| Grid de períodos | ❌ | ✅ Visual |
| FGTS por período | ❌ | ✅ Toggle |
| Copiar período anterior | ❌ | ✅ |
| Replicar para todos | ❌ | ✅ |
| Trabalho intermitente | ❌ | ✅ Modal |
| Validações condicionais | ❌ | ⚠️ Parcial |

---

## 🔴 O QUE FALTA NO BACKEND

### 1. Gerador XML S-2500
**Arquivo a criar:** `python-backend/esocial/s2500_generator.py`

```python
def generate_s2500_xml(dados_processo: dict) -> str:
    """
    Gera XML S-2500 - Processo Trabalhista
    
    Estrutura:
    - ideEvento
    - ideEmpregador (+ ideResp se aplicável)
    - infoProcesso (+ dadosCompl)
    - ideTrab (+ infoContr[] + ideEstab + infoVlr + idePeriodo[])
    """
    pass
```

### 2. Models SQLAlchemy para S-2500
**Tabelas faltando:**
- ProcTrab (processo principal)
- ProcTrabContr (contratos)
- ProcTrabPeriodo (períodos/bases)
- ProcTrabFGTS (FGTS por período)
- ProcTrabMudCateg (mudanças categoria)
- ProcTrabUnicContr (unicidade)

### 3. Rotas API
```python
# Rotas necessárias
POST /api/s2500/draft          # Salvar rascunho
GET  /api/s2500/draft/{id}     # Buscar rascunho
PUT  /api/s2500/draft/{id}     # Atualizar rascunho
POST /api/s2500/validate       # Validar contra XSD
POST /api/s2500/generate-xml   # Gerar XML final
POST /api/s2500/send           # Enviar para governo
GET  /api/s2500/list           # Listar eventos
```

### 4. Validador XSD S-2500
```python
def validate_s2500_xml(xml_string: str) -> dict:
    """
    Valida XML contra evtProcTrab.xsd
    Retorna: { valid: bool, errors: list }
    """
    pass
```

---

## 📋 PLANO DE IMPLEMENTAÇÃO - 5 SPRINTS

### Sprint 1: Corrigir Step5ContractInfo.js (2 dias)
**Objetivo:** Completar todos os campos de contrato

1. [ ] Adicionar tpContr com 9 opções
2. [ ] Corrigir indContr (S/N em vez de 1/2)
3. [ ] Adicionar indCateg, indNatAtiv, indMotDeslig
4. [ ] Adicionar campos infoCompl (CBO, natAtividade)
5. [ ] Adicionar campos infoVinc (regime, duração, desligamento)
6. [ ] Completar lista de categorias (Tabela 01)

### Sprint 2: Adicionar ideEstab + infoVlr (2 dias)
**Objetivo:** Implementar estabelecimento e valores

1. [ ] Criar seção ideEstab no Step5 ou Step6
2. [ ] Campos: tpInsc, nrInsc estabelecimento
3. [ ] Campos: compIni, compFim, indReperc
4. [ ] Campos: indenSD, indenAbono
5. [ ] Lógica condicional por indReperc

### Sprint 3: Melhorar Step6BaseTributos.js (2 dias)
**Objetivo:** Grid de períodos completo como sistema2500

1. [ ] Migrar lógica do Step5Board.jsx
2. [ ] Grid visual por ano/mês
3. [ ] Toggle FGTS por período
4. [ ] Campos infoFGTS (3 valores)
5. [ ] Botões: Zerar, Copiar anterior, Replicar
6. [ ] Campos baseMudCateg (se indCateg=S)
7. [ ] Campos infoInterm (se codCateg=111)

### Sprint 4: Backend S-2500 (3 dias)
**Objetivo:** Criar toda estrutura backend

1. [ ] Models: ProcTrab, ProcTrabContr, ProcTrabPeriodo
2. [ ] Schemas Pydantic
3. [ ] Rotas CRUD + validate + generate
4. [ ] s2500_generator.py completo
5. [ ] Validação contra XSD oficial
6. [ ] Testes unitários

### Sprint 5: Integração e Envio (2 dias)
**Objetivo:** Fluxo completo funcionando

1. [ ] Step7Validation real com erros XSD
2. [ ] Step8XMLGeneration usando backend
3. [ ] Botão enviar para governo
4. [ ] Tratamento de retorno (protocolo/recibo)
5. [ ] Lista de eventos enviados

---

## 📁 ARQUIVOS A CRIAR/MODIFICAR

### Novos Arquivos
```
python-backend/
├── esocial/
│   └── s2500_generator.py          # CRIAR
├── models_s2500.py                  # CRIAR (ou adicionar em models.py)
└── schemas_s2500.py                 # CRIAR (ou adicionar em schemas.py)

frontend/src/components/wizard/
├── Step5ContractInfo.js            # REESCREVER
├── Step5aEstabelecimento.js        # CRIAR (opcional)
├── Step6BaseTributos.js            # REESCREVER
├── Step7Validation.js              # COMPLETAR
└── Step8XMLGeneration.js           # CONECTAR BACKEND
```

### Arquivos de Referência (USAR)
```
sistema2500/
├── Step5Board.jsx                  # 2008 linhas - COPIAR LÓGICA
├── Step5ContractInfo11.tsx         # Referência TypeScript
├── Step6ReviewValidation.tsx       # Referência validação
└── Step8XMLGeneration.jsx          # Referência geração

docs/downloads_oficiais/xsd/
├── evtProcTrab.xsd                 # Schema oficial S-2500
└── tipos.xsd                       # Tipos base
```

---

## 🔗 ENUMS E TABELAS NECESSÁRIAS

### tpContr - Tipo de Contrato (9 opções)
```javascript
const TP_CONTR = [
  { value: '1', label: 'Trabalhador com vínculo formalizado, sem alteração nas datas' },
  { value: '2', label: 'Trabalhador com vínculo formalizado, com alteração na data de admissão' },
  { value: '3', label: 'Trabalhador com vínculo formalizado, com inclusão ou alteração de data de desligamento' },
  { value: '4', label: 'Trabalhador com vínculo formalizado, com alteração nas datas de admissão e desligamento' },
  { value: '5', label: 'Empregado com reconhecimento de vínculo' },
  { value: '6', label: 'TSVE, sem reconhecimento de vínculo empregatício' },
  { value: '7', label: 'Trabalhador com vínculo em período anterior ao eSocial' },
  { value: '8', label: 'Responsabilidade indireta' },
  { value: '9', label: 'Unicidade contratual' }
];
```

### indReperc - Repercussão (5 opções)
```javascript
const IND_REPERC = [
  { value: '1', label: 'Decisão com repercussão tributária e/ou FGTS com rendimentos em S-2501' },
  { value: '2', label: 'Decisão sem repercussão tributária ou FGTS' },
  { value: '3', label: 'Repercussão exclusiva para IR com rendimentos em S-2501' },
  { value: '4', label: 'Repercussão exclusiva para IR com depósito judicial' },
  { value: '5', label: 'Repercussão tributária e/ou FGTS com depósito judicial' }
];
```

### codCateg - Categorias (Tabela 01 - principais)
```javascript
const COD_CATEG = [
  { value: '101', label: 'Empregado - Geral' },
  { value: '102', label: 'Empregado - Trabalhador Rural' },
  { value: '103', label: 'Empregado - Aprendiz' },
  { value: '104', label: 'Empregado - Doméstico' },
  { value: '105', label: 'Empregado - Contrato termo Lei 9.601/98' },
  { value: '106', label: 'Trabalhador Temporário' },
  { value: '107', label: 'Empregado - Contrato verde e amarelo' },
  { value: '108', label: 'Empregado - Verde amarelo (medidas emergenciais)' },
  { value: '111', label: 'Empregado - Contrato intermitente' },
  { value: '201', label: 'Trabalhador Avulso Portuário' },
  { value: '202', label: 'Trabalhador Avulso Não Portuário' },
  { value: '301', label: 'Servidor Público - Estatutário' },
  { value: '302', label: 'Servidor Público - Emprego público' },
  { value: '303', label: 'Servidor Público - Exercício mandato eletivo' },
  { value: '721', label: 'Contribuinte Individual - Diretor não empregado com FGTS' },
  { value: '722', label: 'Contribuinte Individual - Diretor não empregado sem FGTS' },
  { value: '723', label: 'Contribuinte Individual - Cooperado' },
  { value: '731', label: 'Contribuinte Individual - Transportador autônomo' },
  { value: '734', label: 'Contribuinte Individual - Transportador cooperado' },
  { value: '738', label: 'Contribuinte Individual - MEI' },
  { value: '771', label: 'Contribuinte Individual - Outros' },
  { value: '901', label: 'Estagiário' },
  { value: '902', label: 'Médico Residente' },
  { value: '903', label: 'Bolsista' },
  { value: '904', label: 'Participante curso formação' }
];
```

### mtvDeslig - Motivo Desligamento (Tabela 19 - principais)
```javascript
const MTV_DESLIG = [
  { value: '01', label: 'Rescisão com justa causa, por iniciativa do empregador' },
  { value: '02', label: 'Rescisão sem justa causa, por iniciativa do empregador' },
  { value: '03', label: 'Rescisão antecipada do contrato a termo por iniciativa do empregador' },
  { value: '04', label: 'Rescisão antecipada do contrato a termo por iniciativa do empregado' },
  { value: '05', label: 'Rescisão por culpa recíproca' },
  { value: '06', label: 'Rescisão por término do contrato a termo' },
  { value: '07', label: 'Rescisão do contrato por iniciativa do empregado' },
  { value: '09', label: 'Rescisão por acordo entre as partes (Art. 484-A CLT)' },
  { value: '10', label: 'Rescisão por falecimento do empregador individual' },
  { value: '11', label: 'Rescisão por falecimento do empregado' },
  { value: '12', label: 'Rescisão por aposentadoria do empregado' },
  { value: '33', label: 'Rescisão indireta' },
  { value: '34', label: 'Extinção normal do contrato a termo' }
];
```

---

## 📚 REFERÊNCIAS

| Documento | Localização | Uso |
|-----------|-------------|-----|
| evtProcTrab.xsd | docs/downloads_oficiais/xsd/ | Schema oficial |
| tipos.xsd | docs/downloads_oficiais/xsd/ | Tipos base |
| MOS S-1.3 | docs/downloads_oficiais/ | Manual oficial |
| Step5Board.jsx | sistema2500/ | Referência UI |
| Leiautes S-1.3 | docs/downloads_oficiais/ | Descrição campos |

---

## ✅ CHECKLIST FINAL - S-2500 100%

### Frontend
- [ ] Step1 - ideEvento completo
- [ ] Step2 - ideEmpregador + ideResp
- [ ] Step3 - infoProcesso + dadosCompl
- [ ] Step4 - ideTrab + ideSeqTrab
- [ ] Step5 - infoContr (9 tipos) + infoCompl + infoVinc
- [ ] Step5/6 - ideEstab + infoVlr
- [ ] Step6 - idePeriodo[] + baseCalculo + infoFGTS
- [ ] Step6 - mudCategAtiv, unicContr, infoInterm
- [ ] Step7 - Validação XSD real
- [ ] Step8 - Geração via backend + envio

### Backend
- [ ] Models SQLAlchemy
- [ ] Schemas Pydantic
- [ ] s2500_generator.py
- [ ] Rotas CRUD
- [ ] Validação XSD
- [ ] Cliente WebService
- [ ] Testes

### Integração
- [ ] Salvar/carregar drafts MongoDB
- [ ] Fluxo S-2500 → S-2501
- [ ] Lista eventos enviados
- [ ] Retificação (indRetif=2)

---

**Última atualização:** 2025-01-20  
**Autor:** Copilot Analysis  
**Próxima ação:** Iniciar Sprint 1 - Step5ContractInfo.js
