import React, { createContext, useContext, useState, useCallback, useEffect } from 'react';

/**
 * Context para S-2500 (Processo Trabalhista)
 * Gerencia estado do formulário de 7 steps
 */

const WizardContext = createContext(null);

export const useWizard = () => {
  const context = useContext(WizardContext);
  if (!context) {
    throw new Error('useWizard must be used within WizardProvider');
  }
  return context;
};

const INITIAL_FORM_DATA = {
  // ideEvento - gerado automaticamente no XML (padrão S-2501)
  // NÃO editável pelo usuário
  ideEvento: {
    indRetif: '1',
    tpAmb: '2',
    procEmi: '1',
    verProc: '1.0',
    nrRecibo: ''
  },
  // Step 1: Empregador
  ideEmpregador: {
    tpInsc: '1',
    nrInsc: '',
    // ideResp - responsabilidade indireta (quando tpContr = 8)
    ideResp: null // { tpInsc, nrInsc, dtAdmRespDir, matRespDir }
  },
  // Step 2: Processo
  infoProcesso: {
    origem: '',
    nrProcTrab: '',
    obsProcTrab: '', // Observações do processo trabalhista (max 999 chars)
    dadosCompl: {
      infoProcJud: { dtSent: '', ufVara: '', codMunic: '', idVara: '' },
      infoCCP: { dtCCP: '', tpCCP: '', cnpjCCP: '' }
    }
  },
  // Step 3: Trabalhador
  ideTrab: {
    cpfTrab: '',
    nmTrab: '',
    dtNascto: '',
    ideSeqTrab: '1'
  },
  // Step 4: Contrato de Trabalho (EXPANDIDO para XSD completo)
  infoContr: {
    tpContr: '',          // 1-9 (9 tipos!)
    indContr: '',         // S/N
    dtAdmOrig: '',
    indReint: '',         // S/N
    indCateg: '',         // S/N - mudança categoria
    indNatAtiv: '',       // S/N - mudança natureza
    indMotDeslig: '',     // S/N - alteração desligamento
    matricula: '',
    codCateg: '',
    dtInicio: '',
    
    // infoCompl - obrigatório se indContr = N
    infoCompl: {
      codCBO: '',
      natAtividade: '',   // 1=urbano, 2=rural
      remuneracao: [],    // Array { dtRemun, vrSalFx, undSalFixo, dscSalVar }
      infoVinc: {
        tpRegTrab: '',    // 1=CLT, 2=Estatutário
        tpRegPrev: '',    // 1=RGPS, 2=RPPS, 3=Exterior
        dtAdm: '',
        tmpParc: '',      // 0=Não, 1=25h, 2=30h, 3=26h
        duracao: {
          tpContr: '',    // 1=Indeterminado, 2=Determinado dias, 3=Determinado fato
          dtTerm: '',     // se tpContr=2
          clauAssec: '',  // S/N
          objDet: ''      // Objeto determinante (se tpContr=3)
        },
        observacoes: [],  // Array { observacao } - até 99 observações
        sucessaoVinc: null, // { tpInsc, nrInsc, matricAnt, dtAdm }
        infoDeslig: {
          dtDeslig: '',
          mtvDeslig: '',     // Tabela 19 - para CLT/Estatutário
          mtvDesligTSV: '',  // Tabela 25 - para TSVE (categorias 7XX, 9XX)
          dtProjFimAPI: '',
          pensAlim: '',   // 0-3
          percAliment: '',
          vrAlim: ''
        }
      },
      infoTerm: null      // { dtTerm, mtvDesligTSV } - se encerrado por termo (TSVE)
    },
    
    // mudCategAtiv - se indCateg=S ou indNatAtiv=S
    mudCategAtiv: [],     // Array { codCateg, natAtividade, dtMudCategAtiv }
    
    // unicContr - se tpContr=9
    unicContr: [],        // Array { matUnic, codCateg, dtInicio }
    
    // ideEstab - estabelecimento (OBRIGATÓRIO)
    ideEstab: {
      tpInsc: '1',
      nrInsc: '',
      infoVlr: {
        compIni: '',      // YYYY-MM
        compFim: '',      // YYYY-MM
        indReperc: '',    // 1-5
        indenSD: '',      // S/N
        indenAbono: '',   // S/N
        abono: [],        // Array { anoBase }
        idePeriodo: []    // Array - até 999 períodos!
        // Cada idePeriodo: { perRef, baseCalculo: { vrBcCpMensal, vrBcCp13, infoAgNocivo }, infoFGTS, baseMudCateg, infoInterm }
      }
    }
  },
  // Step 5: Bases e Tributos - LEGADO (agora usa infoContr.ideEstab.infoVlr)
  infoBaseTrib: {
    periodos: []  // Mantido para compatibilidade
  },
  // Step 6: Validação
  validacao: {
    errors: [],
    warnings: [],
    isValid: false
  },
  // Step 7: XML/Repositório
  xmlGerado: null
};

const STEPS = [
  { id: 1, title: 'Empregador', description: 'Dados do empregador' },
  { id: 2, title: 'Processo', description: 'Informações do processo' },
  { id: 3, title: 'Trabalhador', description: 'Dados do trabalhador' },
  { id: 4, title: 'Contrato', description: 'Informações contratuais' },
  { id: 5, title: 'Bases/Tributos', description: 'Bases e tributos' },
  { id: 6, title: 'Revisar e Salvar', description: 'Revisão final e salvamento' },
  { id: 7, title: 'Repositório', description: 'Repositório de eventos S-2500' }
];

export function WizardProvider({ children, companyId, employeeId, existingProcesso }) {
  const [currentStep, setCurrentStep] = useState(0);
  const [formData, setFormData] = useState(existingProcesso?.formData || INITIAL_FORM_DATA);
  const [isSaving, setIsSaving] = useState(false);
  const [processoId, setProcessoId] = useState(existingProcesso?.id || null);
  const [visitedSteps, setVisitedSteps] = useState(new Set([0])); // Track visited steps (0-based)
  const [isEditing, setIsEditing] = useState(true); // ✏️ Controle de edição (true = campos habilitados)

  // ✅ Atualizar formData quando existingProcesso for carregado (async)
  useEffect(() => {
    console.log('🔍 WizardContext useEffect - existingProcesso changed:', existingProcesso);
    
    if (existingProcesso && existingProcesso.formData) {
      console.log('📥 WizardContext: Carregando dados do processo existente');
      console.log('  - Processo ID:', existingProcesso.id);
      console.log('  - formData:', existingProcesso.formData);
      console.log('  - ideEvento:', existingProcesso.formData.ideEvento);
      console.log('  - ideEmpregador:', existingProcesso.formData.ideEmpregador);
      console.log('  - infoProcesso:', existingProcesso.formData.infoProcesso);
      
      setFormData(existingProcesso.formData);
      setProcessoId(existingProcesso.id);
      
      console.log('✅ formData e processoId atualizados no WizardContext');
    } else {
      console.log('⚠️ WizardContext: existingProcesso vazio ou sem formData');
      console.log('  - existingProcesso:', existingProcesso);
    }
  }, [existingProcesso]);

  const updateFormData = useCallback((section, data) => {
    setFormData(prev => {
      // ✅ FIX: Se prev[section] é string/primitivo, não fazer merge
      // Caso contrário, o spread operator converte string em objeto com índices
      const prevSection = prev[section];
      const isObject = prevSection && typeof prevSection === 'object' && !Array.isArray(prevSection);
      const isDataObject = data && typeof data === 'object' && !Array.isArray(data);
      
      return {
        ...prev,
        [section]: (isObject && isDataObject)
          ? { ...prevSection, ...data }  // Merge objetos
          : data                          // Substitui primitivos (string, number)
      };
    });
  }, []);

  const setFormDataFull = useCallback((data) => {
    setFormData(data);
  }, []);

  const nextStep = useCallback(() => {
    if (currentStep < STEPS.length - 1) {
      const newStep = currentStep + 1;
      setCurrentStep(newStep);
      setVisitedSteps(prev => new Set([...prev, newStep]));
    }
  }, [currentStep]);

  const prevStep = useCallback(() => {
    if (currentStep > 0) {
      setCurrentStep(prev => prev - 1);
    }
  }, [currentStep]);

  const goToStep = useCallback((stepIndex) => {
    // stepIndex é 0-based (0 a 6 para 7 steps)
    if (stepIndex >= 0 && stepIndex < STEPS.length) {
      setCurrentStep(stepIndex);
      setVisitedSteps(prev => new Set([...prev, stepIndex]));
    }
  }, []);

  const resetWizard = useCallback(() => {
    setCurrentStep(0);
    setFormData(INITIAL_FORM_DATA);
    setProcessoId(null);
    setVisitedSteps(new Set([0]));
  }, []);

  // Verificar se um step foi visitado (recebe índice 0-based)
  const isStepVisited = useCallback((stepIndex) => {
    return visitedSteps.has(stepIndex);
  }, [visitedSteps]);

  // isStepComplete recebe índice 0-based (0 a 6 para 7 steps)
  const isStepComplete = useCallback((stepIndex) => {
    switch (stepIndex) {
      case 0: // Step 1 - Empregador
        return formData.ideEmpregador?.tpInsc && formData.ideEmpregador?.nrInsc;
      case 1: // Step 2 - Processo
        return formData.infoProcesso?.origem && formData.infoProcesso?.nrProcTrab;
      case 2: // Step 3 - Trabalhador
        return formData.ideTrab?.cpfTrab && formData.ideTrab?.nmTrab;
      case 3: // Step 4 - Contrato
        return formData.infoContr?.tpContr && formData.infoContr?.codCateg;
      case 4: // Step 5 - Bases/Tributos
        return formData.infoContr?.ideEstab?.infoVlr?.idePeriodo?.length > 0;
      case 5: // Step 6 - Revisar e Salvar
        return formData.validacao?.isValid;
      case 6: // Step 7 - Repositório (não tem estado de completude)
        return false;
      default:
        return false;
    }
  }, [formData]);

  const value = {
    currentStep,
    setCurrentStep,
    steps: STEPS,
    formData,
    updateFormData,
    setFormDataFull,
    nextStep,
    prevStep,
    goToStep,
    resetWizard,
    isStepComplete,
    isStepVisited,
    isSaving,
    setIsSaving,
    processoId,
    setProcessoId,
    companyId,
    employeeId,
    isEditing,
    setIsEditing
  };

  return (
    <WizardContext.Provider value={value}>
      {children}
    </WizardContext.Provider>
  );
}

export { STEPS, INITIAL_FORM_DATA };
export default WizardContext;
