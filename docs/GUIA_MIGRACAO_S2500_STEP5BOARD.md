# 🔧 GUIA DE MIGRAÇÃO: Step5Board.jsx → Wizard S-2500

Este documento detalha como migrar a implementação completa do `sistema2500/Step5Board.jsx` (2008 linhas) para o wizard atual do S-2500.

---

## 📂 ARQUIVOS ENVOLVIDOS

### Origem (Sistema2500 - COMPLETO)
```
sistema2500/Step5Board.jsx         # 2008 linhas - REFERÊNCIA PRINCIPAL
sistema2500/Step5ContractInfo11.tsx # Referência TypeScript
sistema2500/Step6ReviewValidation.tsx
sistema2500/Step7ReviewValidation.jsx
sistema2500/Step8XMLGeneration.jsx
```

### Destino (Frontend Atual - A COMPLETAR)
```
frontend/src/components/wizard/
├── WizardContext.js              # State management - EXPANDIR
├── Step5ContractInfo.js          # 287 linhas - REESCREVER
├── Step6BaseTributos.js          # 368 linhas - REESCREVER
├── Step7Validation.js            # COMPLETAR
└── Step8XMLGeneration.js         # 422 linhas - USAR BACKEND
```

---

## 📊 COMPONENTES A EXTRAIR DO Step5Board.jsx

### 1. Arrays de Opções (Linhas 200-400)

```javascript
// COPIAR ESTES ARRAYS PARA WizardContext.js ou utils/s2500Options.js

// Tipo de Contrato - 9 opções (atual tem só 3!)
const tipoContratoOptions = [
  { value: '1', label: 'Trabalhador com vínculo formalizado, sem alteração nas datas de admissão e de desligamento' },
  { value: '2', label: 'Trabalhador com vínculo formalizado, com alteração na data de admissão' },
  { value: '3', label: 'Trabalhador com vínculo formalizado, com inclusão ou alteração de data de desligamento' },
  { value: '4', label: 'Trabalhador com vínculo formalizado, com alteração nas datas de admissão e desligamento' },
  { value: '5', label: 'Empregado com reconhecimento de vínculo' },
  { value: '6', label: 'Trabalhador sem vínculo de emprego/estatutário (TSVE), sem reconhecimento de vínculo empregatício' },
  { value: '7', label: 'Trabalhador com vínculo de emprego formalizado em período anterior ao eSocial' },
  { value: '8', label: 'Responsabilidade indireta' },
  { value: '9', label: 'Unicidade contratual' }
];

// Regime Trabalhista
const regimeTrabalhista = [
  { value: '1', label: 'CLT - Consolidação das Leis do Trabalho' },
  { value: '2', label: 'Estatutário - servidor público' }
];

// Regime Previdenciário
const regimePrevidenciario = [
  { value: '1', label: 'Regime Geral de Previdência Social - RGPS' },
  { value: '2', label: 'Regime Próprio de Previdência Social - RPPS' },
  { value: '3', label: 'Regime de Previdência Social no exterior' }
];

// Tempo Parcial
const tempoParcial = [
  { value: '0', label: 'Não é contrato em tempo parcial' },
  { value: '1', label: 'Limitado a 25 horas semanais' },
  { value: '2', label: 'Limitado a 30 horas semanais' },
  { value: '3', label: 'Limitado a 26 horas semanais' }
];

// Motivo Desligamento (Tabela 19)
const motivoDesligamento = [
  { value: '01', label: '01 - Rescisão com justa causa, por iniciativa do empregador' },
  { value: '02', label: '02 - Rescisão sem justa causa, por iniciativa do empregador' },
  { value: '03', label: '03 - Rescisão antecipada do contrato a termo por iniciativa do empregador' },
  { value: '04', label: '04 - Rescisão antecipada do contrato a termo por iniciativa do empregado' },
  { value: '05', label: '05 - Rescisão por culpa recíproca' },
  { value: '06', label: '06 - Rescisão por término do contrato a termo' },
  { value: '07', label: '07 - Rescisão do contrato por iniciativa do empregado' },
  { value: '09', label: '09 - Rescisão por acordo entre as partes (Art. 484-A CLT)' },
  { value: '10', label: '10 - Rescisão por falecimento do empregador individual' },
  { value: '11', label: '11 - Rescisão por falecimento do empregado' },
  { value: '12', label: '12 - Rescisão por aposentadoria do empregado' },
  { value: '33', label: '33 - Rescisão indireta' },
  { value: '34', label: '34 - Extinção normal do contrato a termo' }
];

// CBO (principais)
const cboOptions = [
  { value: '', label: 'Selecione o CBO' },
  { value: '411005', label: '411005 - Auxiliar de escritório' },
  { value: '422105', label: '422105 - Recepcionista' },
  { value: '514320', label: '514320 - Porteiro' },
  { value: '521110', label: '521110 - Vendedor' },
  { value: '412205', label: '412205 - Auxiliar financeiro' },
  // ... mais opções
];

// Categoria (Tabela 01 - principais)
const categoriaOptions = [
  { value: '101', label: '101 - Empregado - Geral' },
  { value: '102', label: '102 - Empregado - Trabalhador Rural' },
  { value: '103', label: '103 - Empregado - Aprendiz' },
  { value: '104', label: '104 - Empregado - Doméstico' },
  { value: '105', label: '105 - Empregado - Contrato termo Lei 9.601/98' },
  { value: '106', label: '106 - Trabalhador Temporário' },
  { value: '111', label: '111 - Empregado - Contrato intermitente' },
  { value: '201', label: '201 - Trabalhador Avulso Portuário' },
  { value: '202', label: '202 - Trabalhador Avulso Não Portuário' },
  { value: '301', label: '301 - Servidor Público Estatutário' },
  { value: '721', label: '721 - CI - Diretor não empregado com FGTS' },
  { value: '722', label: '722 - CI - Diretor não empregado sem FGTS' },
  { value: '901', label: '901 - Estagiário' },
  // ... mais
];

// Grau de Exposição (infoAgNocivo)
const grauExposicaoOptions = [
  { value: '1', label: '1 - Não ensejador de aposentadoria especial' },
  { value: '2', label: '2 - Ensejador - 15 anos' },
  { value: '3', label: '3 - Ensejador - 20 anos' },
  { value: '4', label: '4 - Ensejador - 25 anos' }
];
```

---

### 2. State do Formulário (Linhas 450-550)

```javascript
// Estado inicial do Step5Board - USAR NO WizardContext.js

const [formData, setFormData] = useState({
  // Informações Básicas do Contrato
  tipoContrato: '',           // tpContr (1-9)
  contratoEsocial: 'S',       // indContr (S/N)
  dataAdmissaoOriginal: '',   // dtAdmOrig
  
  // infoCompl
  cbo: '',                    // codCBO
  naturezaAtividade: 'urbano', // natAtividade (1=urbano, 2=rural)
  
  // infoVinc
  regimeTrabalhista: '1',     // tpRegTrab
  regimePrevidenciario: '1',  // tpRegPrev
  dataAdmissao: '',           // dtAdm
  tempoParcial: '0',          // tmpParc
  
  // infoDeslig
  dataDesligamento: '',       // dtDeslig
  motivoDesligamento: '',     // mtvDeslig
  dataTerminoAPI: '',         // dtProjFimAPI
  pensaoAlimenticia: 'nao',   // pensAlim (0-3)
  
  // ideEstab
  cnpjEstabelecimento: '',    // nrInsc
  
  // infoVlr
  competenciaInicial: '',     // compIni
  competenciaFinal: '',       // compFim
  repercussao: '1',           // indReperc (1-5)
  indenizacaoSD: 'N',         // indenSD (S/N)
  indenizacaoAbono: 'N'       // indenAbono (S/N)
});

// Estado para remunerações (array)
const [salarios, setSalarios] = useState([]);

// Estado para períodos (array com até 999 itens!)
const [periodos, setPeriodos] = useState([]);

// Mapa de FGTS visível por período
const [showFgtsMap, setShowFgtsMap] = useState({});

// Período atual sendo editado
const [currentPeriodIndex, setCurrentPeriodIndex] = useState(0);
```

---

### 3. Grid de Períodos (Linhas 1400-1600) - COMPONENTE CRÍTICO

```jsx
// Este é o grid visual de períodos por ano/mês
// EXTRAIR PARA: components/PeriodosGrid.jsx

const MONTH_NAMES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];

// Cálculo de meses disponíveis entre compIni e compFim
const availableMonths = useMemo(() => {
  if (!formData.competenciaInicial || !formData.competenciaFinal) return [];
  
  const [startYear, startMonth] = formData.competenciaInicial.split('-').map(Number);
  const [endYear, endMonth] = formData.competenciaFinal.split('-').map(Number);
  
  const months = [];
  let year = startYear;
  let month = startMonth;
  
  while (year < endYear || (year === endYear && month <= endMonth)) {
    months.push(`${year}-${String(month).padStart(2, '0')}`);
    month++;
    if (month > 12) {
      month = 1;
      year++;
    }
  }
  
  return months;
}, [formData.competenciaInicial, formData.competenciaFinal]);

// Agrupar por ano para o grid visual
const monthsByYear = useMemo(() => {
  const grouped = {};
  availableMonths.forEach(m => {
    const [year] = m.split('-');
    if (!grouped[year]) grouped[year] = [];
    grouped[year].push(m);
  });
  return grouped;
}, [availableMonths]);

// Funções de utilidade
const fillWithZero = () => {
  updatePeriodField(currentPeriodIndex, 'vrBcCp00', '0,00');
  updatePeriodField(currentPeriodIndex, 'vrBcCp13', '0,00');
};

const copyFromPrevious = () => {
  if (currentPeriodIndex > 0) {
    const prev = periodos[currentPeriodIndex - 1];
    updatePeriodField(currentPeriodIndex, 'vrBcCp00', prev.vrBcCp00);
    updatePeriodField(currentPeriodIndex, 'vrBcCp13', prev.vrBcCp13);
    updatePeriodField(currentPeriodIndex, 'grauExp', prev.grauExp);
  }
};

const replicateToAll = () => {
  const current = periodos[currentPeriodIndex];
  const newPeriodos = periodos.map((p, idx) => {
    if (idx === currentPeriodIndex) return p;
    return {
      ...p,
      vrBcCp00: current.vrBcCp00,
      vrBcCp13: current.vrBcCp13,
      grauExp: current.grauExp
    };
  });
  setPeriodos(newPeriodos);
};
```

---

### 4. Formulário de FGTS (Linhas 1650-1750)

```jsx
// Campos de FGTS por período - TOGGLE VISUAL

{showFgtsMap[currentPeriod.perRef] && (
  <div>
    <div>
      <label>Valor da Base de Cálculo de FGTS (vrBcFGTSProcTrab)</label>
      <input
        value={currentPeriod.infoFGTS?.vrBcFGTSProcTrab || ''}
        onChange={(e) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSProcTrab', e.target.value)}
      />
    </div>
    <div>
      <label>BC FGTS já declarado/depositado em SEFIP (vrBcFGTSSefip)</label>
      <input
        value={currentPeriod.infoFGTS?.vrBcFGTSSefip || ''}
        onChange={(e) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSSefip', e.target.value)}
      />
    </div>
    <div>
      <label>BC FGTS já declarado/depositado em GRF anterior (vrBcFGTSDecAnt)</label>
      <input
        value={currentPeriod.infoFGTS?.vrBcFGTSDecAnt || ''}
        onChange={(e) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSDecAnt', e.target.value)}
      />
    </div>
  </div>
)}

// Função para toggle de FGTS
const toggleFgts = (perRef) => {
  setShowFgtsMap(prev => ({
    ...prev,
    [perRef]: !prev[perRef]
  }));
};

// Função para atualizar campo FGTS
const updatePeriodFgtsField = (idx, field, value) => {
  setPeriodos(prev => prev.map((p, i) => {
    if (i !== idx) return p;
    return {
      ...p,
      infoFGTS: {
        ...p.infoFGTS,
        [field]: value
      }
    };
  }));
};
```

---

### 5. Modal de Remuneração (Linhas 1000-1100)

```jsx
// Modal para adicionar salários/reajustes
// Usado para campo remuneracao[] do XSD

const [showSalarioModal, setShowSalarioModal] = useState(false);
const [salarioForm, setSalarioForm] = useState({
  dtRemun: '',      // Data do salário
  vrSalFx: '',      // Valor fixo
  undSalFixo: '5',  // Unidade (5=Mensal)
  dscSalVar: ''     // Descrição parte variável
});

// Adicionar novo salário
const addSalario = () => {
  setSalarios([...salarios, { ...salarioForm, id: Date.now() }]);
  setSalarioForm({ dtRemun: '', vrSalFx: '', undSalFixo: '5', dscSalVar: '' });
  setShowSalarioModal(false);
};

// Remover salário
const removeSalario = (id) => {
  setSalarios(salarios.filter(s => s.id !== id));
};
```

---

## 📋 ESTRUTURA FINAL DO STATE (WizardContext.js)

```javascript
// EXPANDIR INITIAL_FORM_DATA para:

const INITIAL_FORM_DATA = {
  // Evento
  indRetif: '1',
  nrRecibo: '',
  tpAmb: '2',
  procEmi: '1',
  verProc: '1.0.0',
  
  // Empregador
  empregador: {
    tpInsc: '1',
    nrInsc: '',
    ideResp: null  // NOVO - { tpInsc, nrInsc, dtAdmRespDir, matRespDir }
  },
  
  // Processo
  infoProcesso: {
    origem: '1',
    nrProcTrab: '',
    obsProcTrab: '',  // NOVO
    dadosCompl: {
      infoProcJud: { dtSent: '', ufVara: '', codMunic: '', idVara: '' },
      infoCCP: { dtCCP: '', tpCCP: '', cnpjCCP: '' }
    }
  },
  
  // Trabalhador
  ideTrab: {
    cpfTrab: '',
    nmTrab: '',
    dtNascto: '',
    ideSeqTrab: ''
  },
  
  // Contratos (array - até 99)
  infoContr: [{
    tpContr: '',           // 1-9
    indContr: 'S',         // S/N
    dtAdmOrig: '',
    indReint: 'N',         // NOVO
    indCateg: 'N',         // NOVO
    indNatAtiv: 'N',       // NOVO
    indMotDeslig: 'N',     // NOVO
    matricula: '',
    codCateg: '',
    dtInicio: '',
    
    // infoCompl - NOVO GRUPO
    infoCompl: {
      codCBO: '',
      natAtividade: '1',
      remuneracao: [],     // Array { dtRemun, vrSalFx, undSalFixo, dscSalVar }
      infoVinc: {
        tpRegTrab: '1',
        tpRegPrev: '1',
        dtAdm: '',
        tmpParc: '0',
        duracao: { tpContr: '1', dtTerm: '', clauAssec: '' },
        observacoes: [],   // Array { observacao }
        sucessaoVinc: null, // { tpInsc, nrInsc, matricAnt, dtAdm }
        infoDeslig: {
          dtDeslig: '',
          mtvDeslig: '',
          dtProjFimAPI: '',
          pensAlim: '0',
          percAliment: '',
          vrAlim: ''
        }
      },
      infoTerm: null       // { dtTerm }
    },
    
    // mudCategAtiv - NOVO (se indCateg=S ou indNatAtiv=S)
    mudCategAtiv: [],      // Array { codCateg, natAtividade, dtMudCategAtiv }
    
    // unicContr - NOVO (se tpContr=9)
    unicContr: [],         // Array { matUnic, codCateg, dtInicio }
    
    // ideEstab - NOVO GRUPO
    ideEstab: {
      tpInsc: '1',
      nrInsc: '',
      infoVlr: {
        compIni: '',
        compFim: '',
        indReperc: '1',
        indenSD: 'N',
        indenAbono: 'N',
        abono: [],          // Array { anoBase, nrRecCRPS }
        idePeriodo: []      // Array - ATÉ 999!
      }
    }
  }]
};

// Estrutura de idePeriodo
const ID_PERIODO_TEMPLATE = {
  perRef: '',              // YYYY-MM
  baseCalculo: {
    vrBcCpMensal: '',
    vrBcCp13: '',
    infoAgNocivo: {
      grauExp: '1'
    }
  },
  infoFGTS: null,          // { vrBcFGTSProcTrab, vrBcFGTSSefip, vrBcFGTSDecAnt }
  baseMudCateg: null,      // { codCateg, vrBcCPrm }
  infoInterm: []           // Array { dia } - se codCateg=111
};
```

---

## 🔄 FLUXO DE MIGRAÇÃO

### Fase 1: Preparação
1. [ ] Criar `utils/s2500Options.js` com todos os arrays de opções
2. [ ] Expandir `INITIAL_FORM_DATA` no WizardContext.js
3. [ ] Criar helper functions para manipular arrays aninhados

### Fase 2: Reescrever Step5ContractInfo.js
1. [ ] Adicionar todos os campos de `infoContr`
2. [ ] Adicionar seção `infoCompl` com CBO, natAtividade
3. [ ] Adicionar seção `infoVinc` com regime, duração, desligamento
4. [ ] Adicionar modal de remuneração
5. [ ] Adicionar lógicas condicionais

### Fase 3: Reescrever Step6BaseTributos.js
1. [ ] Adicionar campos `ideEstab` (tpInsc, nrInsc)
2. [ ] Adicionar campos `infoVlr` (compIni, compFim, indReperc)
3. [ ] Migrar grid de períodos do Step5Board.jsx
4. [ ] Adicionar toggle de FGTS por período
5. [ ] Adicionar campos `infoFGTS` (3 valores)
6. [ ] Adicionar botões: Zerar, Copiar, Replicar

### Fase 4: Validações
1. [ ] Implementar validações condicionais
2. [ ] tpContr=5,6: não exige matricula
3. [ ] tpContr=8: exige ideResp
4. [ ] tpContr=9: exige unicContr
5. [ ] indContr=N: exige infoCompl completo
6. [ ] codCateg=111: exige infoInterm

### Fase 5: Geração XML
1. [ ] Conectar com backend
2. [ ] Implementar validação XSD antes de gerar
3. [ ] Mostrar erros de validação formatados

---

## 📁 ARQUIVOS FINAIS

```
frontend/src/
├── components/
│   └── wizard/
│       ├── WizardContext.js       # State completo
│       ├── Step5ContractInfo.js   # REESCRITO
│       ├── Step6BaseTributos.js   # REESCRITO
│       ├── Step7Validation.js     # COMPLETADO
│       └── Step8XMLGeneration.js  # USA BACKEND
├── utils/
│   └── s2500Options.js            # NOVO - Arrays de opções
│   └── s2500Validation.js         # NOVO - Validações
└── services/
    └── s2500Service.js            # NOVO - Chamadas API

python-backend/
├── esocial/
│   ├── s2500_generator.py         # NOVO - Gerador XML
│   └── s2500_validator.py         # NOVO - Validador XSD
├── routers/
│   └── s2500.py                   # NOVO - Rotas API
├── models_s2500.py                # NOVO - SQLAlchemy
└── schemas_s2500.py               # NOVO - Pydantic
```

---

**Complexidade estimada:** ~8-10 dias de desenvolvimento
**Referência principal:** `sistema2500/Step5Board.jsx` (2008 linhas)
**Output:** S-2500 100% compatível com XSD v_S_01_03_00
