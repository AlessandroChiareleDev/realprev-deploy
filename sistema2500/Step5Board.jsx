import React, { useState } from 'react';
import { Check } from 'lucide-react';

// Estilos seguindo o eSocial oficial
const styles = {
  container: {
    background: '#fff',
    minHeight: '100vh',
    fontFamily: "'Segoe UI', Roboto, sans-serif"
  },
  header: {
    background: '#f5f5f5',
    borderBottom: '1px solid #ddd',
    padding: '16px 24px'
  },
  breadcrumb: {
    fontSize: '13px',
    color: '#666',
    marginBottom: '8px'
  },
  breadcrumbLink: {
    color: '#1976d2',
    textDecoration: 'none',
    cursor: 'pointer'
  },
  pageTitle: {
    fontSize: '20px',
    fontWeight: '400',
    color: '#333',
    margin: 0
  },
  tabs: {
    display: 'flex',
    borderBottom: '2px solid #e0e0e0',
    background: '#fff',
    padding: '0 24px'
  },
  tab: {
    padding: '16px 24px',
    fontSize: '13px',
    fontWeight: '500',
    color: '#666',
    cursor: 'pointer',
    borderBottom: '2px solid transparent',
    marginBottom: '-2px',
    textTransform: 'uppercase',
    letterSpacing: '0.5px'
  },
  tabActive: {
    color: '#1976d2',
    borderBottomColor: '#1976d2'
  },
  content: {
    padding: '32px 24px',
    maxWidth: '900px',
    margin: '0 auto'
  },
  stepper: {
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: '40px',
    padding: '0 40px'
  },
  stepItem: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    position: 'relative',
    flex: 1
  },
  stepCircle: {
    width: '32px',
    height: '32px',
    borderRadius: '50%',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontSize: '14px',
    fontWeight: '500',
    marginBottom: '8px',
    zIndex: 1
  },
  stepCircleActive: {
    background: '#1976d2',
    color: '#fff'
  },
  stepCircleCompleted: {
    background: '#1976d2',
    color: '#fff'
  },
  stepCircleInactive: {
    background: '#e0e0e0',
    color: '#999'
  },
  stepLabel: {
    fontSize: '12px',
    color: '#666',
    textAlign: 'center',
    maxWidth: '150px'
  },
  stepLine: {
    position: 'absolute',
    top: '16px',
    left: '50%',
    width: '100%',
    height: '2px',
    background: '#e0e0e0',
    zIndex: 0
  },
  stepLineCompleted: {
    background: '#1976d2'
  },
  formSection: {
    marginBottom: '32px'
  },
  sectionTitle: {
    fontSize: '16px',
    fontWeight: '400',
    color: '#1976d2',
    marginBottom: '20px',
    paddingBottom: '8px',
    borderBottom: '1px solid #e0e0e0'
  },
  formRow: {
    display: 'flex',
    gap: '16px',
    marginBottom: '20px',
    flexWrap: 'wrap'
  },
  formGroup: {
    flex: 1,
    minWidth: '200px'
  },
  formGroupFull: {
    width: '100%'
  },
  label: {
    display: 'block',
    fontSize: '12px',
    color: '#666',
    marginBottom: '6px'
  },
  labelRequired: {
    color: '#d32f2f'
  },
  input: {
    width: '100%',
    padding: '12px 14px',
    fontSize: '14px',
    border: '1px solid #ccc',
    borderRadius: '4px',
    background: '#fff',
    outline: 'none',
    boxSizing: 'border-box'
  },
  inputFocus: {
    borderColor: '#1976d2',
    boxShadow: '0 0 0 1px #1976d2'
  },
  inputError: {
    borderColor: '#d32f2f'
  },
  select: {
    width: '100%',
    padding: '12px 14px',
    fontSize: '14px',
    border: '1px solid #ccc',
    borderRadius: '4px',
    background: '#fff',
    outline: 'none',
    cursor: 'pointer',
    boxSizing: 'border-box'
  },
  radioGroup: {
    display: 'flex',
    gap: '24px',
    alignItems: 'center',
    padding: '8px 0'
  },
  radioLabel: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    fontSize: '14px',
    color: '#333',
    cursor: 'pointer'
  },
  radio: {
    width: '18px',
    height: '18px',
    cursor: 'pointer'
  },
  checkbox: {
    width: '18px',
    height: '18px',
    cursor: 'pointer'
  },
  checkboxLabel: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    fontSize: '14px',
    color: '#333',
    cursor: 'pointer'
  },
  textarea: {
    width: '100%',
    padding: '12px 14px',
    fontSize: '14px',
    border: '1px solid #ccc',
    borderRadius: '4px',
    background: '#fff',
    outline: 'none',
    resize: 'vertical',
    minHeight: '100px',
    boxSizing: 'border-box'
  },
  charCount: {
    fontSize: '11px',
    color: '#999',
    marginTop: '4px'
  },
  addButton: {
    display: 'inline-flex',
    alignItems: 'center',
    gap: '8px',
    color: '#1976d2',
    fontSize: '13px',
    fontWeight: '500',
    background: 'none',
    border: 'none',
    cursor: 'pointer',
    padding: '8px 0',
    textTransform: 'uppercase'
  },
  emptyMessage: {
    fontSize: '14px',
    color: '#666',
    padding: '16px 0'
  },
  footer: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '24px 0',
    borderTop: '1px solid #e0e0e0',
    marginTop: '32px'
  },
  footerLeft: {
    display: 'flex',
    gap: '24px'
  },
  footerRight: {
    display: 'flex',
    gap: '12px'
  },
  btnText: {
    background: 'none',
    border: 'none',
    color: '#1976d2',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer',
    padding: '8px 16px',
    textTransform: 'uppercase'
  },
  btnOutline: {
    background: '#fff',
    border: '1px solid #ccc',
    color: '#333',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer',
    padding: '10px 24px',
    borderRadius: '4px',
    textTransform: 'uppercase'
  },
  btnPrimary: {
    background: '#fff',
    border: '1px solid #1976d2',
    color: '#1976d2',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer',
    padding: '10px 24px',
    borderRadius: '4px',
    textTransform: 'uppercase'
  },
  errorText: {
    color: '#d32f2f',
    fontSize: '11px',
    marginTop: '4px'
  },
  conditionalFields: {
    marginTop: '16px',
    padding: '16px',
    background: '#fafafa',
    borderRadius: '4px',
    border: '1px solid #e0e0e0'
  },
  conditionalHeader: {
    display: 'inline-block',
    background: '#616161',
    color: '#fff',
    fontSize: '11px',
    padding: '4px 8px',
    borderRadius: '2px',
    marginBottom: '16px'
  }
};

// Opções dos selects
const tipoContratoOptions = [
  { value: '', label: 'Selecione um tipo de contrato' },
  { value: '1', label: '1 - Trabalhador com vínculo formalizado, sem alteração nas datas' },
  { value: '2', label: '2 - Trabalhador com vínculo formalizado, com alteração na data de admissão' },
  { value: '3', label: '3 - Trabalhador com vínculo formalizado, com inclusão ou alteração de data de desligamento' },
  { value: '4', label: '4 - Trabalhador com vínculo formalizado, com alteração nas datas de admissão e desligamento' },
  { value: '5', label: '5 - Empregado com reconhecimento de vínculo' },
  { value: '6', label: '6 - Trabalhador sem vínculo de emprego/estatutário, sem reconhecimento de vínculo empregatício' }
];

const categoriaOptions = [
  { value: '', label: 'Selecione a categoria' },
  { value: '101', label: '101 - Empregado - Geral, inclusive o empregado público da administração direta ou indireta contratado pela CLT' },
  { value: '102', label: '102 - Empregado - Trabalhador Rural por Pequeno Prazo da Lei 11.718/2008' },
  { value: '103', label: '103 - Empregado - Aprendiz' },
  { value: '104', label: '104 - Empregado - Doméstico' },
  { value: '105', label: '105 - Empregado - Contrato a termo firmado nos termos da Lei 9.601/98' }
];

const cboOptions = [
  { value: '', label: 'Selecione o CBO' },
  { value: '213415', label: '213415 - Geofísico' },
  { value: '252105', label: '252105 - Administrador' },
  { value: '411005', label: '411005 - Auxiliar de escritório' }
];

const regimeTrabalhista = [
  { value: '', label: 'Selecione o regime' },
  { value: '1', label: '1 - CLT - Consolidação das Leis de Trabalho e legislações trabalhistas específicas' },
  { value: '2', label: '2 - Estatutário/Regime Jurídico Único' }
];

const regimePrevidenciario = [
  { value: '', label: 'Selecione o regime' },
  { value: '1', label: '1 - Regime Geral de Previdência Social - RGPS' },
  { value: '2', label: '2 - Regime Próprio de Previdência Social - RPPS' },
  { value: '3', label: '3 - Regime de Previdência Social no Exterior' }
];

const tempoParcial = [
  { value: '0', label: '0 - Não é contrato em tempo parcial' },
  { value: '1', label: '1 - Limitado a 25 horas semanais' },
  { value: '2', label: '2 - Limitado a 30 horas semanais' },
  { value: '3', label: '3 - Limitado a 26 horas semanais' }
];

const motivoDesligamento = [
  { value: '', label: 'Selecione o motivo' },
  { value: '01', label: '01 - Rescisão com justa causa, por iniciativa do empregador' },
  { value: '02', label: '02 - Rescisão sem justa causa, por iniciativa do empregador' },
  { value: '03', label: '03 - Rescisão antecipada do contrato a termo por iniciativa do empregador' },
  { value: '04', label: '04 - Rescisão antecipada do contrato a termo por iniciativa do empregado' },
  { value: '05', label: '05 - Rescisão por culpa recíproca' },
  { value: '06', label: '06 - Rescisão por término do contrato a termo' },
  { value: '07', label: '07 - Rescisão do contrato de trabalho por iniciativa do empregado' }
];

const tipoContratoDuracao = [
  { value: '1', label: '1 - Prazo indeterminado' },
  { value: '2', label: '2 - Prazo determinado' }
];

const unidadePagamento = [
  { value: '', label: 'Selecione a unidade' },
  { value: '1', label: '1 - Por hora' },
  { value: '2', label: '2 - Por dia' },
  { value: '3', label: '3 - Por semana' },
  { value: '4', label: '4 - Por quinzena' },
  { value: '5', label: '5 - Por mês' },
  { value: '6', label: '6 - Por tarefa' },
  { value: '7', label: '7 - Não aplicável' }
];

const tipoInscricao = [
  { value: '', label: 'Selecione o tipo' },
  { value: '1', label: '1 - CNPJ' },
  { value: '2', label: '2 - CPF' },
  { value: '3', label: '3 - CAEPF' },
  { value: '4', label: '4 - CNO' }
];

const repercussaoOptions = [
  { value: '', label: 'Selecione a repercussão' },
  { value: '1', label: '1 - Decisão com repercussão tributária e/ou FGTS com rendimentos informados em GFIP ou eSocial' },
  { value: '2', label: '2 - Decisão sem repercussão tributária e sem FGTS' },
  { value: '3', label: '3 - Decisão com repercussão exclusiva para Declaração de FGTS' }
];

const diasMesOptions = Array.from({ length: 32 }, (_, i) => ({
  value: String(i),
  label: String(i)
}));

// Constantes de meses (fora do componente para evitar recriação)
const MONTH_NAMES = ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ'];
const MONTH_FULL_NAMES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'];

const Step5Board = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const [activeTab, setActiveTab] = useState('informacoes');
  
  // Estado do formulário Step 1
  const [formData, setFormData] = useState({
    tipoContrato: '5',
    matricula: '',
    categoria: '101',
    dataAdmissaoOriginal: '',
    cbo: '',
    naturezaAtividade: 'urbano',
    regimeTrabalhista: '1',
    regimePrevidenciario: '1',
    dataAdmissao: '',
    tempoParcial: '0',
    dataDesligamento: '',
    motivoDesligamento: '',
    dataTerminoAPI: '',
    pensaoAlimenticia: 'nao',
    // Remuneração
    salarios: [],
    // Duração do contrato
    tipoContratoDuracao: '1',
    dataTermino: '',
    clausulaAssecuratoria: 'nao',
    objetoDeterminante: '',
    observacoes: '',
    // Sucessão do Vínculo
    preencherSucessao: false,
    tipoInscricaoAnterior: '',
    numeroInscricaoAnterior: '',
    dataTransferencia: '',
    matriculaAnterior: '',
    // Reconhecimentos
    reconhecimentoCategoria: 'nao',
    reconhecimentoNatureza: 'nao',
    reconhecimentoMotivo: 'nao',
    // Step 2 - Consolidação dos Valores
    tipoInscricaoEstabelecimento: '1',
    numeroInscricaoEstabelecimento: '',
    inicioProcesso: '',
    fimProcesso: '',
    repercussaoProcesso: '1',
    indenizacaoSeguroDesemprego: false,
    indenizacaoAbonoSalarial: false,
    incluirTrabalhoIntermitente: false,
    trabalhosIntermitentes: []
  });

  const [showSalarioModal, setShowSalarioModal] = useState(false);
  const [showIntermitenteModal, setShowIntermitenteModal] = useState(false);
  const [salarioForm, setSalarioForm] = useState({
    dataInicio: '',
    valor: '',
    unidadePagamento: '',
    descricaoVariavel: ''
  });
  const [intermitenteForm, setIntermitenteForm] = useState({
    diaMesTrabalhado: '0',
    qtdHorasDia: ''
  });

  // Step 3 - Estados para Bases de Cálculo
  const [currentPeriodIndex, setCurrentPeriodIndex] = useState(0);
  const [periodos, setPeriodos] = useState([]);
  const [showFgtsMap, setShowFgtsMap] = useState({});

  // Calcula todos os meses entre inicioProcesso e fimProcesso
  const availableMonths = React.useMemo(() => {
    if (!formData.inicioProcesso || !formData.fimProcesso) return [];
    
    const parseMonthYear = (str) => {
      const parts = str.split('/');
      if (parts.length !== 2) return null;
      const month = parseInt(parts[0]);
      const year = parseInt(parts[1]);
      // Validação: mês entre 1-12, ano com 4 dígitos
      if (isNaN(month) || isNaN(year) || month < 1 || month > 12 || year < 1900 || year > 2100) {
        return null;
      }
      return { month, year };
    };

    const ini = parseMonthYear(formData.inicioProcesso);
    const fim = parseMonthYear(formData.fimProcesso);
    
    if (!ini || !fim) return [];

    // Proteção contra loop infinito: início deve ser <= fim
    if (ini.year > fim.year || (ini.year === fim.year && ini.month > fim.month)) {
      return [];
    }

    // Limite máximo de 120 meses (10 anos) para evitar travamento
    const MAX_MONTHS = 120;
    const months = [];
    let currentYear = ini.year;
    let currentMonth = ini.month;

    while ((currentYear < fim.year || (currentYear === fim.year && currentMonth <= fim.month)) && months.length < MAX_MONTHS) {
      const perRef = `${currentYear}-${String(currentMonth).padStart(2, '0')}`;
      months.push({ year: currentYear, month: currentMonth, perRef });

      currentMonth++;
      if (currentMonth > 12) {
        currentMonth = 1;
        currentYear++;
      }
    }

    return months;
  }, [formData.inicioProcesso, formData.fimProcesso]);

  // Anos únicos para o grid
  const uniqueYears = React.useMemo(() => {
    const yearsSet = new Set(availableMonths.map(m => m.year));
    const years = Array.from(yearsSet);
    return years.sort((a, b) => a - b);
  }, [availableMonths]);

  // Auto-criar/ajustar períodos quando repercussão é 1 e os meses disponíveis mudam
  React.useEffect(() => {
    if (formData.repercussaoProcesso === '1' && availableMonths.length > 0) {
      // Mapear períodos existentes por perRef para preservar dados
      const existingPeriodsMap = new Map();
      periodos.forEach(p => {
        existingPeriodsMap.set(p.perRef, p);
      });

      // Criar lista de períodos atualizada preservando dados existentes
      const updatedPeriods = availableMonths.map(m => {
        const existing = existingPeriodsMap.get(m.perRef);
        if (existing) {
          // Período já existe, preserva os dados
          return existing;
        } else {
          // Novo período, cria vazio
          return {
            perRef: m.perRef,
            vrBcCp00: '',
            vrBcCp13: '',
            grauExp: '1',
            infoFGTS: null
          };
        }
      });

      setPeriodos(updatedPeriods);
      
      // Ajustar currentPeriodIndex se necessário
      if (currentPeriodIndex >= updatedPeriods.length && updatedPeriods.length > 0) {
        setCurrentPeriodIndex(updatedPeriods.length - 1);
      }
    }
  }, [availableMonths, formData.repercussaoProcesso]);

  // Sincronizar showFgtsMap com períodos que têm infoFGTS preenchido
  React.useEffect(() => {
    setShowFgtsMap(prevMap => {
      const newMap = { ...prevMap };
      let hasChanges = false;
      
      periodos.forEach(periodo => {
        // Se o período tem infoFGTS mas não está marcado no map, marcar
        if (periodo.infoFGTS && !newMap[periodo.perRef]) {
          newMap[periodo.perRef] = true;
          hasChanges = true;
        }
      });
      
      return hasChanges ? newMap : prevMap;
    });
  }, [periodos]);

  // Helpers para períodos
  const isMonthAvailable = (year, month) => {
    const perRef = `${year}-${String(month).padStart(2, '0')}`;
    return availableMonths.some(m => m.perRef === perRef);
  };

  const isMonthSelected = (perRef) => {
    return periodos.some(p => p.perRef === perRef);
  };

  const isMonthFilled = (perRef) => {
    const period = periodos.find(p => p.perRef === perRef);
    if (!period) return false;
    return period.vrBcCp00 !== '' && period.vrBcCp13 !== '';
  };

  const isCurrentMonth = (perRef) => {
    return periodos[currentPeriodIndex]?.perRef === perRef;
  };

  const selectMonth = (perRef) => {
    const idx = periodos.findIndex(p => p.perRef === perRef);
    if (idx >= 0) {
      setCurrentPeriodIndex(idx);
    }
  };

  const updatePeriodField = (index, field, value) => {
    setPeriodos(prev => prev.map((p, i) => 
      i === index ? { ...p, [field]: value } : p
    ));
  };

  const updatePeriodFgtsField = (index, field, value) => {
    setPeriodos(prev => prev.map((p, i) => {
      if (i === index) {
        return {
          ...p,
          infoFGTS: { ...(p.infoFGTS || {}), [field]: value }
        };
      }
      return p;
    }));
  };

  const fillWithZero = () => {
    if (currentPeriodIndex < 0 || currentPeriodIndex >= periodos.length) return;
    const currentPerRef = periodos[currentPeriodIndex].perRef;
    const fgtsIsActive = showFgtsMap[currentPerRef] || periodos[currentPeriodIndex].infoFGTS;
    
    setPeriodos(prev => prev.map((p, i) => 
      i === currentPeriodIndex ? {
        ...p,
        vrBcCp00: '0,00',
        vrBcCp13: '0,00',
        infoFGTS: fgtsIsActive ? { vrBcFGTSProcTrab: '0,00', vrBcFGTSSefip: '0,00', vrBcFGTSDecAnt: '0,00' } : null
      } : p
    ));
  };

  const copyFromPrevious = () => {
    if (currentPeriodIndex <= 0 || currentPeriodIndex >= periodos.length) return;
    const previousPeriod = periodos[currentPeriodIndex - 1];
    const currentPerRef = periodos[currentPeriodIndex].perRef;
    
    setPeriodos(prevPeriodos => prevPeriodos.map((p, i) => 
      i === currentPeriodIndex ? {
        ...p,
        vrBcCp00: previousPeriod.vrBcCp00 || '',
        vrBcCp13: previousPeriod.vrBcCp13 || '',
        grauExp: previousPeriod.grauExp || '1',
        infoFGTS: previousPeriod.infoFGTS ? { ...previousPeriod.infoFGTS } : p.infoFGTS
      } : p
    ));
    
    if (previousPeriod.infoFGTS) {
      setShowFgtsMap(prevMap => ({ ...prevMap, [currentPerRef]: true }));
    }
  };

  const replicateToAll = () => {
    if (currentPeriodIndex < 0 || periodos.length === 0) return;
    const current = periodos[currentPeriodIndex];
    setPeriodos(prevPeriodos => prevPeriodos.map(p => ({
      ...p,
      vrBcCp00: current.vrBcCp00,
      vrBcCp13: current.vrBcCp13,
      grauExp: current.grauExp,
      infoFGTS: current.infoFGTS ? { ...current.infoFGTS } : p.infoFGTS
    })));
  };

  const toggleFgts = (perRef) => {
    const isCurrentlyShowing = showFgtsMap[perRef] || false;
    setShowFgtsMap(prev => ({ ...prev, [perRef]: !isCurrentlyShowing }));
    
    const periodIndex = periodos.findIndex(p => p.perRef === perRef);
    if (periodIndex >= 0) {
      if (!isCurrentlyShowing) {
        // Está ativando o FGTS - inicializa se não existe
        if (!periodos[periodIndex].infoFGTS) {
          setPeriodos(prev => prev.map((p, i) => 
            i === periodIndex ? {
              ...p,
              infoFGTS: { vrBcFGTSProcTrab: '', vrBcFGTSSefip: '', vrBcFGTSDecAnt: '' }
            } : p
          ));
        }
      } else {
        // Está desativando o FGTS - remove o infoFGTS
        setPeriodos(prev => prev.map((p, i) => 
          i === periodIndex ? {
            ...p,
            infoFGTS: null
          } : p
        ));
      }
    }
  };

  const formatPerRef = (perRef) => {
    if (!perRef) return '';
    const [year, month] = perRef.split('-');
    return `${MONTH_FULL_NAMES[parseInt(month) - 1]}/${year}`;
  };

  const currentPeriod = periodos[currentPeriodIndex] || null;

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleAddSalario = () => {
    if (salarioForm.dataInicio && salarioForm.valor) {
      setFormData(prev => ({
        ...prev,
        salarios: [...prev.salarios, { ...salarioForm, id: Date.now() }]
      }));
      setSalarioForm({ dataInicio: '', valor: '', unidadePagamento: '', descricaoVariavel: '' });
      setShowSalarioModal(false);
    }
  };

  const handleRemoveSalario = (id) => {
    setFormData(prev => ({
      ...prev,
      salarios: prev.salarios.filter(s => s.id !== id)
    }));
  };

  const handleRemoveIntermitente = (id) => {
    setFormData(prev => ({
      ...prev,
      trabalhosIntermitentes: prev.trabalhosIntermitentes.filter(t => t.id !== id)
    }));
  };

  const steps = [
    { number: 1, label: 'Informações do Contrato' },
    { number: 2, label: 'Consolidação dos Valores do Contrato' },
    { number: 3, label: 'Bases de Cálculo' }
  ];

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <div style={styles.breadcrumb}>
          <span style={styles.breadcrumbLink}>Início</span>
          <span> › </span>
          <span style={styles.breadcrumbLink}>Processo Trabalhista</span>
          <span> › </span>
          <span style={{ color: '#1976d2' }}>Registrar</span>
        </div>
        <h1 style={styles.pageTitle}>Processo Trabalhista</h1>
      </div>

      {/* Tabs */}
      <div style={styles.tabs}>
        <div 
          style={{ ...styles.tab, ...(activeTab === 'dados' ? styles.tabActive : {}) }}
          onClick={() => setActiveTab('dados')}
        >
          Dados do Processo
        </div>
        <div 
          style={{ ...styles.tab, ...(activeTab === 'informacoes' ? styles.tabActive : {}) }}
          onClick={() => setActiveTab('informacoes')}
        >
          Informações da Decisão ou Acordo
        </div>
      </div>

      {/* Content */}
      <div style={styles.content}>
        {/* Stepper */}
        <div style={styles.stepper}>
          {steps.map((step, index) => (
            <div key={step.number} style={styles.stepItem}>
              {index < steps.length - 1 && (
                <div style={{
                  ...styles.stepLine,
                  ...(currentStep > step.number ? styles.stepLineCompleted : {})
                }} />
              )}
              <div style={{
                ...styles.stepCircle,
                ...(currentStep === step.number ? styles.stepCircleActive : 
                   currentStep > step.number ? styles.stepCircleCompleted : 
                   styles.stepCircleInactive)
              }}>
                {currentStep > step.number ? <Check size={16} /> : step.number}
              </div>
              <span style={styles.stepLabel}>{step.label}</span>
            </div>
          ))}
        </div>

        {/* Step 1 - Informações do Contrato */}
        {currentStep === 1 && (
          <>
            {/* Tipo de Contrato */}
            <div style={styles.formSection}>
              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, flex: 2 }}>
                  <label style={styles.label}>
                    Selecione um tipo de contrato <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.tipoContrato}
                    onChange={(e) => handleChange('tipoContrato', e.target.value)}
                  >
                    {tipoContratoOptions.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, maxWidth: '200px' }}>
                  <label style={styles.label}>Matrícula</label>
                  <input
                    type="text"
                    style={styles.input}
                    value={formData.matricula}
                    onChange={(e) => handleChange('matricula', e.target.value)}
                    placeholder="Matrícula"
                  />
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, flex: 2 }}>
                  <label style={styles.label}>Categoria do Trabalhador</label>
                  <select
                    style={styles.select}
                    value={formData.categoria}
                    onChange={(e) => handleChange('categoria', e.target.value)}
                  >
                    {categoriaOptions.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, maxWidth: '250px' }}>
                  <label style={styles.label}>Data de Admissão Original</label>
                  <input
                    type="date"
                    style={styles.input}
                    value={formData.dataAdmissaoOriginal}
                    onChange={(e) => handleChange('dataAdmissaoOriginal', e.target.value)}
                  />
                </div>
              </div>
            </div>

            {/* CBO e Natureza */}
            <div style={styles.formSection}>
              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    CBO <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.cbo}
                    onChange={(e) => handleChange('cbo', e.target.value)}
                  >
                    {cboOptions.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Natureza da Atividade <span style={styles.labelRequired}>*</span>
                  </label>
                  <div style={styles.radioGroup}>
                    <label style={styles.radioLabel}>
                      <input
                        type="radio"
                        name="naturezaAtividade"
                        style={styles.radio}
                        checked={formData.naturezaAtividade === 'urbano'}
                        onChange={() => handleChange('naturezaAtividade', 'urbano')}
                      />
                      Trabalho urbano
                    </label>
                    <label style={styles.radioLabel}>
                      <input
                        type="radio"
                        name="naturezaAtividade"
                        style={styles.radio}
                        checked={formData.naturezaAtividade === 'rural'}
                        onChange={() => handleChange('naturezaAtividade', 'rural')}
                      />
                      Trabalho rural
                    </label>
                  </div>
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Tipo de Regime Trabalhista <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.regimeTrabalhista}
                    onChange={(e) => handleChange('regimeTrabalhista', e.target.value)}
                  >
                    {regimeTrabalhista.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Tipo de Regime Previdenciário <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.regimePrevidenciario}
                    onChange={(e) => handleChange('regimePrevidenciario', e.target.value)}
                  >
                    {regimePrevidenciario.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, maxWidth: '200px' }}>
                  <label style={styles.label}>
                    Data de Admissão <span style={styles.labelRequired}>*</span>
                  </label>
                  <input
                    type="date"
                    style={styles.input}
                    value={formData.dataAdmissao}
                    onChange={(e) => handleChange('dataAdmissao', e.target.value)}
                  />
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Tipo de contrato em tempo parcial <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.tempoParcial}
                    onChange={(e) => handleChange('tempoParcial', e.target.value)}
                  >
                    {tempoParcial.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>
            </div>

            {/* Informações do Desligamento */}
            <div style={styles.formSection}>
              <h3 style={styles.sectionTitle}>Informações do Desligamento</h3>
              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, maxWidth: '200px' }}>
                  <label style={styles.label}>
                    Data de Desligamento <span style={styles.labelRequired}>*</span>
                  </label>
                  <input
                    type="date"
                    style={styles.input}
                    value={formData.dataDesligamento}
                    onChange={(e) => handleChange('dataDesligamento', e.target.value)}
                  />
                </div>
                <div style={{ ...styles.formGroup, flex: 2 }}>
                  <label style={styles.label}>
                    Código de Motivo do Desligamento <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.motivoDesligamento}
                    onChange={(e) => handleChange('motivoDesligamento', e.target.value)}
                  >
                    {motivoDesligamento.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, maxWidth: '280px' }}>
                  <label style={styles.label}>Data Projetada para o Término do API</label>
                  <input
                    type="date"
                    style={styles.input}
                    value={formData.dataTerminoAPI}
                    onChange={(e) => handleChange('dataTerminoAPI', e.target.value)}
                  />
                </div>
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Indicativo de pensão alimentícia <span style={styles.labelRequired}>*</span>
                </label>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '8px' }}>
                  {[
                    { value: 'nao', label: 'Não existe pensão alimentícia' },
                    { value: 'percentual', label: 'Percentual de pensão alimentícia' },
                    { value: 'valor', label: 'Valor de pensão alimentícia' },
                    { value: 'ambos', label: 'Percentual e valor de pensão alimentícia' }
                  ].map(opt => (
                    <label key={opt.value} style={styles.radioLabel}>
                      <input
                        type="radio"
                        name="pensaoAlimenticia"
                        style={styles.radio}
                        checked={formData.pensaoAlimenticia === opt.value}
                        onChange={() => handleChange('pensaoAlimenticia', opt.value)}
                      />
                      {opt.label}
                    </label>
                  ))}
                </div>
              </div>
            </div>

            {/* Remuneração e Reajustes */}
            <div style={styles.formSection}>
              <h3 style={styles.sectionTitle}>Remuneração e Reajustes</h3>
              <button
                type="button"
                style={styles.addButton}
                onClick={() => setShowSalarioModal(true)}
              >
                + INFORMAR SALÁRIO CONTRATUAL OU REAJUSTE SALARIAL AO LONGO DO CONTRATO
              </button>
              {formData.salarios.length === 0 ? (
                <p style={styles.emptyMessage}>
                  Nenhum salário contratual / reajuste salarial ao longo do contrato informado
                </p>
              ) : (
                <div style={{ marginTop: '16px' }}>
                  {formData.salarios.map((sal) => (
                    <div key={sal.id} style={{ padding: '8px 12px', background: '#f5f5f5', marginBottom: '8px', borderRadius: '4px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span>{sal.dataInicio} - R$ {sal.valor} - {unidadePagamento.find(u => u.value === sal.unidadePagamento)?.label || ''}</span>
                      <button
                        type="button"
                        onClick={() => handleRemoveSalario(sal.id)}
                        style={{ background: 'none', border: 'none', color: '#d32f2f', cursor: 'pointer', fontSize: '14px', padding: '4px 8px' }}
                      >
                        ✕
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Duração do Contrato de Trabalho */}
            <div style={styles.formSection}>
              <h3 style={styles.sectionTitle}>Duração do Contrato de Trabalho</h3>
              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Tipo do Contrato <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.tipoContratoDuracao}
                    onChange={(e) => handleChange('tipoContratoDuracao', e.target.value)}
                  >
                    {tipoContratoDuracao.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
                <div style={{ ...styles.formGroup, maxWidth: '200px' }}>
                  <label style={styles.label}>Data de Término</label>
                  <input
                    type="date"
                    style={styles.input}
                    value={formData.dataTermino}
                    onChange={(e) => handleChange('dataTermino', e.target.value)}
                    disabled={formData.tipoContratoDuracao === '1'}
                  />
                </div>
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>Indicativo de Cláusula Assecuratória</label>
                <div style={styles.radioGroup}>
                  <label style={styles.radioLabel}>
                    <input
                      type="radio"
                      name="clausulaAssecuratoria"
                      style={styles.radio}
                      checked={formData.clausulaAssecuratoria === 'nao'}
                      onChange={() => handleChange('clausulaAssecuratoria', 'nao')}
                    />
                    Não
                  </label>
                  <label style={styles.radioLabel}>
                    <input
                      type="radio"
                      name="clausulaAssecuratoria"
                      style={styles.radio}
                      checked={formData.clausulaAssecuratoria === 'sim'}
                      onChange={() => handleChange('clausulaAssecuratoria', 'sim')}
                    />
                    Sim
                  </label>
                </div>
              </div>

              <div style={{ ...styles.formGroup, marginTop: '16px' }}>
                <label style={styles.label}>Objeto determinante da contratação por prazo determinado</label>
                <textarea
                  style={styles.textarea}
                  value={formData.objetoDeterminante}
                  onChange={(e) => handleChange('objetoDeterminante', e.target.value.slice(0, 255))}
                  placeholder="Objeto determinante da contratação por prazo determinado"
                />
                <div style={styles.charCount}>{formData.objetoDeterminante.length} de 255</div>
              </div>
            </div>

            {/* Observações */}
            <div style={styles.formSection}>
              <h3 style={styles.sectionTitle}>Observações</h3>
              <textarea
                style={styles.textarea}
                value={formData.observacoes}
                onChange={(e) => handleChange('observacoes', e.target.value)}
                placeholder="Observações adicionais..."
              />
            </div>

            {/* Sucessão do Vínculo */}
            <div style={styles.formSection}>
              <h3 style={styles.sectionTitle}>Sucessão do Vínculo</h3>
              <label style={styles.checkboxLabel}>
                <input
                  type="checkbox"
                  style={styles.checkbox}
                  checked={formData.preencherSucessao}
                  onChange={(e) => handleChange('preencherSucessao', e.target.checked)}
                />
                Preencher informações?
              </label>

              {formData.preencherSucessao && (
                <div style={styles.conditionalFields}>
                  <div style={styles.conditionalHeader}>
                    Tipo de Inscrição do empregador anterior
                  </div>
                  <div style={styles.formRow}>
                    <div style={styles.formGroup}>
                      <label style={styles.label}>
                        Tipo de Inscrição <span style={styles.labelRequired}>*</span>
                      </label>
                      <select
                        style={styles.select}
                        value={formData.tipoInscricaoAnterior}
                        onChange={(e) => handleChange('tipoInscricaoAnterior', e.target.value)}
                      >
                        {tipoInscricao.map(opt => (
                          <option key={opt.value} value={opt.value}>{opt.label}</option>
                        ))}
                      </select>
                    </div>
                    <div style={styles.formGroup}>
                      <label style={styles.label}>
                        Número de Inscrição <span style={styles.labelRequired}>*</span>
                      </label>
                      <input
                        type="text"
                        style={styles.input}
                        value={formData.numeroInscricaoAnterior}
                        onChange={(e) => handleChange('numeroInscricaoAnterior', e.target.value)}
                      />
                    </div>
                  </div>
                  <div style={styles.formRow}>
                    <div style={{ ...styles.formGroup, maxWidth: '200px' }}>
                      <label style={styles.label}>
                        Data da Transferência <span style={styles.labelRequired}>*</span>
                      </label>
                      <input
                        type="date"
                        style={styles.input}
                        value={formData.dataTransferencia}
                        onChange={(e) => handleChange('dataTransferencia', e.target.value)}
                      />
                    </div>
                    <div style={styles.formGroup}>
                      <label style={styles.label}>Matrícula Anterior</label>
                      <input
                        type="text"
                        style={styles.input}
                        value={formData.matriculaAnterior}
                        onChange={(e) => handleChange('matriculaAnterior', e.target.value)}
                      />
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Reconhecimentos */}
            <div style={styles.formSection}>
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Houve reconhecimento de categoria de empregado diferente da cadastrada (no eSocial ou na GFIP) pelo declarante? <span style={styles.labelRequired}>*</span>
                </label>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '8px' }}>
                  <label style={styles.radioLabel}>
                    <input
                      type="radio"
                      name="reconhecimentoCategoria"
                      style={styles.radio}
                      checked={formData.reconhecimentoCategoria === 'nao'}
                      onChange={() => handleChange('reconhecimentoCategoria', 'nao')}
                    />
                    Não
                  </label>
                  <label style={styles.radioLabel}>
                    <input
                      type="radio"
                      name="reconhecimentoCategoria"
                      style={styles.radio}
                      checked={formData.reconhecimentoCategoria === 'sim'}
                      onChange={() => handleChange('reconhecimentoCategoria', 'sim')}
                    />
                    Sim
                  </label>
                </div>
              </div>

              <div style={{ ...styles.formGroup, marginTop: '24px' }}>
                <label style={styles.label}>
                  Houve reconhecimento da natureza da atividade diferente da cadastrada pelo declarante? <span style={styles.labelRequired}>*</span>
                </label>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '8px' }}>
                  <label style={styles.radioLabel}>
                    <input
                      type="radio"
                      name="reconhecimentoNatureza"
                      style={styles.radio}
                      checked={formData.reconhecimentoNatureza === 'nao'}
                      onChange={() => handleChange('reconhecimentoNatureza', 'nao')}
                    />
                    Não
                  </label>
                  <label style={styles.radioLabel}>
                    <input
                      type="radio"
                      name="reconhecimentoNatureza"
                      style={styles.radio}
                      checked={formData.reconhecimentoNatureza === 'sim'}
                      onChange={() => handleChange('reconhecimentoNatureza', 'sim')}
                    />
                    Sim
                  </label>
                </div>
              </div>

              <div style={{ ...styles.formGroup, marginTop: '24px' }}>
                <label style={styles.label}>
                  Houve reconhecimento de motivo de desligamento diferente do informado pelo declarante? <span style={styles.labelRequired}>*</span>
                </label>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '8px' }}>
                  <label style={styles.radioLabel}>
                    <input
                      type="radio"
                      name="reconhecimentoMotivo"
                      style={styles.radio}
                      checked={formData.reconhecimentoMotivo === 'nao'}
                      onChange={() => handleChange('reconhecimentoMotivo', 'nao')}
                    />
                    Não
                  </label>
                  <label style={styles.radioLabel}>
                    <input
                      type="radio"
                      name="reconhecimentoMotivo"
                      style={styles.radio}
                      checked={formData.reconhecimentoMotivo === 'sim'}
                      onChange={() => handleChange('reconhecimentoMotivo', 'sim')}
                    />
                    Sim
                  </label>
                </div>
              </div>
            </div>
          </>
        )}

        {/* Step 2 - Consolidação dos Valores do Contrato */}
        {currentStep === 2 && (
          <>
            <div style={styles.formSection}>
              <p style={{ fontSize: '14px', color: '#333', marginBottom: '24px' }}>
                Identificação do estabelecimento responsável pelo pagamento ao trabalhador dos valores informados
              </p>

              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Tipo de Inscrição <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.tipoInscricaoEstabelecimento}
                    onChange={(e) => handleChange('tipoInscricaoEstabelecimento', e.target.value)}
                  >
                    {tipoInscricao.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Número de Inscrição <span style={styles.labelRequired}>*</span>
                  </label>
                  <input
                    type="text"
                    style={styles.input}
                    value={formData.numeroInscricaoEstabelecimento}
                    onChange={(e) => handleChange('numeroInscricaoEstabelecimento', e.target.value)}
                    placeholder="00.000.000/0000-00"
                  />
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, maxWidth: '180px' }}>
                  <label style={styles.label}>
                    Início do Processo <span style={styles.labelRequired}>*</span>
                  </label>
                  <input
                    type="text"
                    style={styles.input}
                    value={formData.inicioProcesso}
                    onChange={(e) => handleChange('inicioProcesso', e.target.value)}
                    placeholder="MM/AAAA"
                  />
                </div>
                <div style={{ ...styles.formGroup, maxWidth: '180px' }}>
                  <label style={styles.label}>
                    Fim do Processo <span style={styles.labelRequired}>*</span>
                  </label>
                  <input
                    type="text"
                    style={styles.input}
                    value={formData.fimProcesso}
                    onChange={(e) => handleChange('fimProcesso', e.target.value)}
                    placeholder="MM/AAAA"
                  />
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, flex: 2 }}>
                  <label style={styles.label}>
                    Repercussão do Processo Trabalhista <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={formData.repercussaoProcesso}
                    onChange={(e) => handleChange('repercussaoProcesso', e.target.value)}
                  >
                    {repercussaoOptions.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div style={{ display: 'flex', gap: '32px', marginTop: '16px' }}>
                <label style={styles.checkboxLabel}>
                  <input
                    type="checkbox"
                    style={styles.checkbox}
                    checked={formData.indenizacaoSeguroDesemprego}
                    onChange={(e) => handleChange('indenizacaoSeguroDesemprego', e.target.checked)}
                  />
                  Indicativo de indenização substitutiva do seguro-desemprego
                </label>
                <label style={styles.checkboxLabel}>
                  <input
                    type="checkbox"
                    style={styles.checkbox}
                    checked={formData.indenizacaoAbonoSalarial}
                    onChange={(e) => handleChange('indenizacaoAbonoSalarial', e.target.checked)}
                  />
                  Indicativo de indenização substitutiva de abono salarial
                </label>
              </div>

              <div style={{ marginTop: '24px' }}>
                <label style={styles.checkboxLabel}>
                  <input
                    type="checkbox"
                    style={styles.checkbox}
                    checked={formData.incluirTrabalhoIntermitente}
                    onChange={(e) => handleChange('incluirTrabalhoIntermitente', e.target.checked)}
                  />
                  Incluir informação relativa ao trabalho intermitente
                </label>

                {formData.incluirTrabalhoIntermitente && (
                  <div style={styles.conditionalFields}>
                    <button
                      style={styles.addButton}
                      onClick={() => setShowIntermitenteModal(true)}
                    >
                      + INCLUIR INFORMAÇÃO DE TRABALHO INTERMITENTE
                    </button>
                    {formData.trabalhosIntermitentes.length === 0 ? (
                      <p style={styles.emptyMessage}>Nenhuma informação de trabalho intermitente adicionada</p>
                    ) : (
                      <div style={{ marginTop: '16px' }}>
                        {formData.trabalhosIntermitentes.map((item) => (
                          <div key={item.id} style={{ padding: '8px 12px', background: '#f5f5f5', marginBottom: '8px', borderRadius: '4px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <span>Dia: {item.diaMesTrabalhado} - Horas: {item.qtdHorasDia || 'N/A'}</span>
                            <button
                              type="button"
                              onClick={() => handleRemoveIntermitente(item.id)}
                              style={{ background: 'none', border: 'none', color: '#d32f2f', cursor: 'pointer', fontSize: '14px', padding: '4px 8px' }}
                            >
                              ✕
                            </button>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </>
        )}

        {/* Step 3 - Bases de Cálculo */}
        {currentStep === 3 && (
          <>
            {/* Aviso se não tem período definido */}
            {availableMonths.length === 0 && (
              <div style={{
                background: '#fff3cd',
                border: '1px solid #ffc107',
                borderRadius: '8px',
                padding: '16px',
                marginBottom: '24px'
              }}>
                <p style={{ color: '#856404', margin: 0 }}>
                  ⚠️ Para preencher as bases de cálculo, primeiro informe o <strong>Início do Processo</strong> e <strong>Fim do Processo</strong> no passo anterior.
                </p>
              </div>
            )}

            {availableMonths.length > 0 && (
              <div style={styles.formSection}>
                {/* Grid de Anos */}
                <div style={{ display: 'flex', gap: '8px', marginBottom: '16px', flexWrap: 'wrap' }}>
                  <span style={{ fontSize: '14px', fontWeight: '600', color: '#333', marginRight: '8px' }}>Anos:</span>
                  {uniqueYears.map(year => (
                    <span key={year} style={{
                      padding: '6px 16px',
                      border: '1px solid #e5e7eb',
                      borderRadius: '6px',
                      background: '#fff',
                      fontSize: '14px',
                      fontWeight: '500',
                      color: '#374151'
                    }}>
                      {year}
                    </span>
                  ))}
                </div>

                {/* Grid de Meses por Ano */}
                {uniqueYears.map(year => (
                  <div key={year} style={{ marginBottom: '20px' }}>
                    <p style={{ fontSize: '13px', fontWeight: '600', color: '#374151', marginBottom: '10px' }}>{year}</p>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(12, 1fr)', gap: '8px' }}>
                      {Array.from({ length: 12 }, (_, i) => i + 1).map(month => {
                        const perRef = `${year}-${String(month).padStart(2, '0')}`;
                        const available = isMonthAvailable(year, month);
                        const selected = isMonthSelected(perRef);
                        const filled = isMonthFilled(perRef);
                        const current = isCurrentMonth(perRef);

                        let bgColor = '#f9fafb';
                        let borderColor = '#e5e7eb';
                        let textColor = '#d1d5db';
                        let boxShadow = 'none';

                        if (available) {
                          if (filled) {
                            bgColor = '#22c55e';
                            borderColor = '#16a34a';
                            textColor = '#fff';
                            boxShadow = '0 2px 4px rgba(34, 197, 94, 0.3)';
                          } else if (current) {
                            bgColor = '#9333ea';
                            borderColor = '#7e22ce';
                            textColor = '#fff';
                            boxShadow = '0 2px 8px rgba(147, 51, 234, 0.4)';
                          } else if (selected) {
                            bgColor = '#3b82f6';
                            borderColor = '#2563eb';
                            textColor = '#fff';
                            boxShadow = '0 2px 4px rgba(59, 130, 246, 0.3)';
                          } else {
                            bgColor = '#fff';
                            borderColor = '#d1d5db';
                            textColor = '#374151';
                          }
                        }

                        return (
                          <button
                            key={month}
                            type="button"
                            onClick={() => available && selectMonth(perRef)}
                            disabled={!available}
                            style={{
                              padding: '10px 4px',
                              border: `2px solid ${borderColor}`,
                              borderRadius: '8px',
                              background: bgColor,
                              color: textColor,
                              fontSize: '12px',
                              fontWeight: '600',
                              cursor: available ? 'pointer' : 'not-allowed',
                              transition: 'all 0.2s ease',
                              boxShadow,
                              position: 'relative'
                            }}
                          >
                            {MONTH_NAMES[month - 1]}
                            {filled && (
                              <span style={{
                                position: 'absolute',
                                top: '-4px',
                                right: '-4px',
                                width: '14px',
                                height: '14px',
                                background: '#fff',
                                borderRadius: '50%',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                fontSize: '10px',
                                boxShadow: '0 1px 2px rgba(0,0,0,0.2)'
                              }}>
                                ✓
                              </span>
                            )}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                ))}

                {/* Legenda */}
                <div style={{ display: 'flex', gap: '16px', marginTop: '16px', flexWrap: 'wrap' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <div style={{ width: '16px', height: '16px', borderRadius: '4px', background: '#9333ea' }} />
                    <span style={{ fontSize: '12px', color: '#666' }}>Mês atual</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <div style={{ width: '16px', height: '16px', borderRadius: '4px', background: '#3b82f6' }} />
                    <span style={{ fontSize: '12px', color: '#666' }}>Selecionado</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <div style={{ width: '16px', height: '16px', borderRadius: '4px', background: '#22c55e' }} />
                    <span style={{ fontSize: '12px', color: '#666' }}>Preenchido</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <div style={{ width: '16px', height: '16px', borderRadius: '4px', background: '#f9fafb', border: '1px solid #e5e7eb' }} />
                    <span style={{ fontSize: '12px', color: '#666' }}>Indisponível</span>
                  </div>
                </div>

                {/* Formulário do Mês Atual */}
                {currentPeriod && (
                  <div style={{ marginTop: '32px', padding: '24px', background: '#f8fafc', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
                    {/* Header do período */}
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
                      <div>
                        <h4 style={{ margin: 0, fontSize: '18px', fontWeight: '600', color: '#1f2937' }}>
                          📅 {formatPerRef(currentPeriod.perRef)}
                        </h4>
                        <p style={{ margin: '4px 0 0', fontSize: '13px', color: '#6b7280' }}>
                          Período {currentPeriodIndex + 1} de {periodos.length}
                        </p>
                      </div>
                      <div style={{ display: 'flex', gap: '8px' }}>
                        <button
                          type="button"
                          onClick={fillWithZero}
                          style={{
                            padding: '8px 12px',
                            border: '1px solid #d1d5db',
                            borderRadius: '6px',
                            background: '#fff',
                            fontSize: '12px',
                            cursor: 'pointer',
                            color: '#374151'
                          }}
                        >
                          Preencher 0,00
                        </button>
                        {currentPeriodIndex > 0 && (
                          <button
                            type="button"
                            onClick={copyFromPrevious}
                            style={{
                              padding: '8px 12px',
                              border: '1px solid #3b82f6',
                              borderRadius: '6px',
                              background: '#eff6ff',
                              fontSize: '12px',
                              cursor: 'pointer',
                              color: '#1d4ed8'
                            }}
                          >
                            Copiar do anterior
                          </button>
                        )}
                        <button
                          type="button"
                          onClick={replicateToAll}
                          style={{
                            padding: '8px 12px',
                            border: '1px solid #22c55e',
                            borderRadius: '6px',
                            background: '#f0fdf4',
                            fontSize: '12px',
                            cursor: 'pointer',
                            color: '#15803d'
                          }}
                        >
                          Replicar para todos
                        </button>
                      </div>
                    </div>

                    {/* Campos principais */}
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                      <div>
                        <label style={styles.label}>
                          Base de Cálculo CP (Mensal) <span style={styles.labelRequired}>*</span>
                        </label>
                        <div style={{ position: 'relative' }}>
                          <span style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: '#6b7280' }}>R$</span>
                          <input
                            type="text"
                            style={{ ...styles.input, paddingLeft: '40px' }}
                            value={currentPeriod.vrBcCp00 || ''}
                            onChange={(e) => updatePeriodField(currentPeriodIndex, 'vrBcCp00', e.target.value)}
                            placeholder="0,00"
                          />
                        </div>
                      </div>
                      <div>
                        <label style={styles.label}>
                          Base de Cálculo CP (13º) <span style={styles.labelRequired}>*</span>
                        </label>
                        <div style={{ position: 'relative' }}>
                          <span style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: '#6b7280' }}>R$</span>
                          <input
                            type="text"
                            style={{ ...styles.input, paddingLeft: '40px' }}
                            value={currentPeriod.vrBcCp13 || ''}
                            onChange={(e) => updatePeriodField(currentPeriodIndex, 'vrBcCp13', e.target.value)}
                            placeholder="0,00"
                          />
                        </div>
                      </div>
                    </div>

                    <div style={{ marginTop: '16px' }}>
                      <label style={styles.label}>Grau de Exposição a Agentes Nocivos</label>
                      <select
                        style={{ ...styles.select, maxWidth: '400px' }}
                        value={currentPeriod.grauExp || '1'}
                        onChange={(e) => updatePeriodField(currentPeriodIndex, 'grauExp', e.target.value)}
                      >
                        <option value="1">1 - Não ensejador de aposentadoria especial</option>
                        <option value="2">2 - Ensejador de aposentadoria especial - 15 anos</option>
                        <option value="3">3 - Ensejador de aposentadoria especial - 20 anos</option>
                        <option value="4">4 - Ensejador de aposentadoria especial - 25 anos</option>
                      </select>
                    </div>

                    {/* Toggle FGTS */}
                    <div style={{ marginTop: '24px', padding: '16px', background: '#fff', borderRadius: '8px', border: '1px solid #e5e7eb' }}>
                      <label style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer' }}>
                        <input
                          type="checkbox"
                          checked={showFgtsMap[currentPeriod.perRef] || false}
                          onChange={() => toggleFgts(currentPeriod.perRef)}
                          style={{ width: '18px', height: '18px' }}
                        />
                        <div>
                          <span style={{ fontSize: '14px', fontWeight: '600', color: '#1f2937' }}>
                            💰 Preencher informações de FGTS?
                          </span>
                          <p style={{ fontSize: '12px', color: '#6b7280', margin: '4px 0 0' }}>
                            Informações referentes a bases de cálculo de FGTS para geração de guia
                          </p>
                        </div>
                      </label>

                      {showFgtsMap[currentPeriod.perRef] && (
                        <div style={{ marginTop: '20px', paddingTop: '20px', borderTop: '1px solid #e5e7eb' }}>
                          <div style={{ display: 'grid', gap: '16px' }}>
                            <div>
                              <label style={styles.label}>Valor da Base de Cálculo de FGTS</label>
                              <div style={{ position: 'relative' }}>
                                <span style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: '#6b7280' }}>R$</span>
                                <input
                                  type="text"
                                  style={{ ...styles.input, paddingLeft: '40px' }}
                                  value={currentPeriod.infoFGTS?.vrBcFGTSProcTrab || ''}
                                  onChange={(e) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSProcTrab', e.target.value)}
                                  placeholder="0,00"
                                />
                              </div>
                            </div>
                            <div>
                              <label style={styles.label}>Valor da Base de Cálculo de FGTS Declarada em SEFIP</label>
                              <div style={{ position: 'relative' }}>
                                <span style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: '#6b7280' }}>R$</span>
                                <input
                                  type="text"
                                  style={{ ...styles.input, paddingLeft: '40px' }}
                                  value={currentPeriod.infoFGTS?.vrBcFGTSSefip || ''}
                                  onChange={(e) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSSefip', e.target.value)}
                                  placeholder="0,00"
                                />
                              </div>
                            </div>
                            <div>
                              <label style={styles.label}>Valor da Base de Cálculo de FGTS Declarada Anteriormente</label>
                              <div style={{ position: 'relative' }}>
                                <span style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: '#6b7280' }}>R$</span>
                                <input
                                  type="text"
                                  style={{ ...styles.input, paddingLeft: '40px' }}
                                  value={currentPeriod.infoFGTS?.vrBcFGTSDecAnt || ''}
                                  onChange={(e) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSDecAnt', e.target.value)}
                                  placeholder="0,00"
                                />
                              </div>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>

                    {/* Navegação entre meses */}
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '24px' }}>
                      <button
                        type="button"
                        disabled={currentPeriodIndex === 0}
                        onClick={() => setCurrentPeriodIndex(prev => prev - 1)}
                        style={{
                          padding: '10px 20px',
                          border: '1px solid #d1d5db',
                          borderRadius: '6px',
                          background: currentPeriodIndex === 0 ? '#f9fafb' : '#fff',
                          cursor: currentPeriodIndex === 0 ? 'not-allowed' : 'pointer',
                          color: currentPeriodIndex === 0 ? '#9ca3af' : '#374151'
                        }}
                      >
                        ← Mês Anterior
                      </button>
                      <button
                        type="button"
                        disabled={currentPeriodIndex >= periodos.length - 1}
                        onClick={() => setCurrentPeriodIndex(prev => prev + 1)}
                        style={{
                          padding: '10px 20px',
                          border: '1px solid #1976d2',
                          borderRadius: '6px',
                          background: currentPeriodIndex >= periodos.length - 1 ? '#f9fafb' : '#1976d2',
                          cursor: currentPeriodIndex >= periodos.length - 1 ? 'not-allowed' : 'pointer',
                          color: currentPeriodIndex >= periodos.length - 1 ? '#9ca3af' : '#fff'
                        }}
                      >
                        Próximo Mês →
                      </button>
                    </div>
                  </div>
                )}
              </div>
            )}
          </>
        )}

        {/* Footer */}
        <div style={styles.footer}>
          <div style={styles.footerLeft}>
            <button type="button" style={styles.btnText}>CANCELAR</button>
            <button type="button" style={styles.btnText}>SALVAR RASCUNHO</button>
          </div>
          <div style={styles.footerRight}>
            <button 
              type="button"
              style={styles.btnOutline}
              disabled={currentStep === 1}
              onClick={() => setCurrentStep(prev => prev - 1)}
            >
              ANTERIOR
            </button>
            <button 
              type="button"
              style={styles.btnPrimary}
              onClick={() => setCurrentStep(prev => Math.min(prev + 1, 3))}
            >
              PRÓXIMO
            </button>
          </div>
        </div>
      </div>

      {/* Modal Salário */}
      {showSalarioModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: '#fff',
            borderRadius: '4px',
            width: '90%',
            maxWidth: '800px',
            maxHeight: '90vh',
            overflow: 'auto'
          }}>
            <div style={{ padding: '16px 24px', borderBottom: '1px solid #e0e0e0' }}>
              <h3 style={{ margin: 0, fontSize: '16px', fontWeight: '400' }}>
                Incluir salário contratual ou reajuste salarial ao longo do contrato
              </h3>
            </div>
            <div style={{ padding: '24px' }}>
              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, flex: 3 }}>
                  <label style={styles.label}>
                    Data a partir da qual as informações de remuneração e periodicidade de pagamento estão vigentes
                  </label>
                  <input
                    type="date"
                    style={styles.input}
                    value={salarioForm.dataInicio}
                    onChange={(e) => setSalarioForm(prev => ({ ...prev, dataInicio: e.target.value }))}
                  />
                </div>
                <div style={{ ...styles.formGroup, maxWidth: '150px' }}>
                  <label style={styles.label}>
                    Valor <span style={styles.labelRequired}>*</span>
                  </label>
                  <input
                    type="text"
                    style={styles.input}
                    value={salarioForm.valor}
                    onChange={(e) => setSalarioForm(prev => ({ ...prev, valor: e.target.value }))}
                    placeholder="0,00"
                  />
                </div>
              </div>

              <div style={styles.formRow}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Unidade de Pagamento <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={salarioForm.unidadePagamento}
                    onChange={(e) => setSalarioForm(prev => ({ ...prev, unidadePagamento: e.target.value }))}
                  >
                    {unidadePagamento.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>Descrição do Salário Variável</label>
                <textarea
                  style={styles.textarea}
                  value={salarioForm.descricaoVariavel}
                  onChange={(e) => setSalarioForm(prev => ({ ...prev, descricaoVariavel: e.target.value.slice(0, 999) }))}
                />
                <div style={styles.charCount}>{salarioForm.descricaoVariavel.length} de 999</div>
              </div>
            </div>
            <div style={{ padding: '16px 24px', borderTop: '1px solid #e0e0e0', display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
              <button 
                type="button"
                style={styles.btnText}
                onClick={() => setShowSalarioModal(false)}
              >
                CANCELAR
              </button>
              <button 
                type="button"
                style={{ ...styles.btnText, color: '#ff9800' }}
                onClick={handleAddSalario}
              >
                SALVAR
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal Trabalho Intermitente */}
      {showIntermitenteModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: '#fff',
            borderRadius: '4px',
            width: '90%',
            maxWidth: '800px',
            maxHeight: '90vh',
            overflow: 'auto'
          }}>
            <div style={{ padding: '16px 24px', borderBottom: '1px solid #e0e0e0' }}>
              <h3 style={{ margin: 0, fontSize: '16px', fontWeight: '400' }}>
                Incluir informação relativa ao trabalho intermitente
              </h3>
            </div>
            <div style={{ padding: '24px' }}>
              <div style={{
                background: '#1976d2',
                color: '#fff',
                padding: '12px 16px',
                borderRadius: '4px',
                fontSize: '13px',
                marginBottom: '24px'
              }}>
                <strong>Dia do mês efetivamente trabalhado pelo empregado</strong> com contrato de trabalho intermitente. Caso não tenha havido trabalho no mês, informar 0 (zero).
              </div>

              <p style={{ fontSize: '13px', color: '#666', marginBottom: '16px' }}>
                <strong>Dias no dia</strong> só deve ser preenchido quando o empregador for Segurado Especial.
              </p>

              <div style={styles.formRow}>
                <div style={{ ...styles.formGroup, maxWidth: '200px' }}>
                  <label style={styles.label}>
                    Dia do mês trabalhado <span style={styles.labelRequired}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={intermitenteForm.diaMesTrabalhado}
                    onChange={(e) => setIntermitenteForm(prev => ({ ...prev, diaMesTrabalhado: e.target.value }))}
                  >
                    {diasMesOptions.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Quantidade de horas trabalhadas no dia</label>
                  <input
                    type="text"
                    style={styles.input}
                    value={intermitenteForm.qtdHorasDia}
                    onChange={(e) => setIntermitenteForm(prev => ({ ...prev, qtdHorasDia: e.target.value }))}
                    placeholder="Quantidade de horas trabalhadas no dia"
                  />
                </div>
              </div>

              <div style={{ marginTop: '24px', fontSize: '12px', color: '#666' }}>
                <p style={{ marginBottom: '8px' }}>
                  Nos meses para os quais não foram informados valores na base de cálculo, será considerado o valor 0,00.
                </p>
                <p>
                  Para o campo grau de exposição a agentes nocivos, quando for obrigatório, dadas as condições do leiaute, a informação padrão considerada será "1 - não ensejador de aposentadoria especial".
                </p>
              </div>
            </div>
            <div style={{ padding: '16px 24px', borderTop: '1px solid #e0e0e0', display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
              <button 
                type="button"
                style={styles.btnText}
                onClick={() => setShowIntermitenteModal(false)}
              >
                CANCELAR
              </button>
              <button 
                type="button"
                style={{ ...styles.btnText, color: '#ff9800' }}
                onClick={() => {
                  setFormData(prev => ({
                    ...prev,
                    trabalhosIntermitentes: [...prev.trabalhosIntermitentes, { ...intermitenteForm, id: Date.now() }]
                  }));
                  setIntermitenteForm({ diaMesTrabalhado: '0', qtdHorasDia: '' });
                  setShowIntermitenteModal(false);
                }}
              >
                SALVAR
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Step5Board;
