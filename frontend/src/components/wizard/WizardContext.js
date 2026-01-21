import React, { createContext, useContext, useState, useCallback } from 'react';

/**
 * WizardContext para S-2500 (Processo Trabalhista)
 * Gerencia estado do wizard de 8 steps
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
  // Step 1: Evento
  ideEvento: {
    indRetif: '1',
    tpAmb: '2',
    procEmi: '1',
    verProc: '1.0',
    nrRecibo: ''
  },
  // Step 2: Empregador
  ideEmpregador: {
    tpInsc: '1',
    nrInsc: '',
    // ideResp - responsabilidade indireta (quando tpContr = 8)
    ideResp: null // { tpInsc, nrInsc, dtAdmRespDir, matRespDir }
  },
  // Step 3: Processo
  infoProcesso: {
    origem: '',
    nrProcTrab: '',
    obsProcTrab: '', // NOVO
    dadosCompl: {
      infoProcJud: { dtSent: '', ufVara: '', codMunic: '', idVara: '' },
      infoCCP: { dtCCP: '', tpCCP: '', cnpjCCP: '' }
    }
  },
  // Step 4: Trabalhador
  ideTrab: {
    cpfTrab: '',
    nmTrab: '',
    dtNascto: '',
    ideSeqTrab: '1'
  },
  // Step 5: Contrato de Trabalho (EXPANDIDO para XSD completo)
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
          clauAssec: ''   // S/N
        },
        observacoes: [],  // Array { observacao }
        sucessaoVinc: null, // { tpInsc, nrInsc, matricAnt, dtAdm }
        infoDeslig: {
          dtDeslig: '',
          mtvDeslig: '',  // Tabela 19
          dtProjFimAPI: '',
          pensAlim: '',   // 0-3
          percAliment: '',
          vrAlim: ''
        }
      },
      infoTerm: null      // { dtTerm } - se encerrado por termo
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
  // Step 6: Bases e Tributos - LEGADO (agora usa infoContr.ideEstab.infoVlr)
  infoBaseTrib: {
    periodos: []  // Mantido para compatibilidade
  },
  // Step 7: Validação
  validacao: {
    errors: [],
    warnings: [],
    isValid: false
  },
  // Step 8: XML
  xmlGerado: null
};

const STEPS = [
  { id: 1, title: 'Evento', description: 'Informações do evento' },
  { id: 2, title: 'Empregador', description: 'Dados do empregador' },
  { id: 3, title: 'Processo', description: 'Informações do processo' },
  { id: 4, title: 'Trabalhador', description: 'Dados do trabalhador' },
  { id: 5, title: 'Contrato', description: 'Informações contratuais' },
  { id: 6, title: 'Bases/Tributos', description: 'Bases e tributos' },
  { id: 7, title: 'Validação', description: 'Revisão e validação' },
  { id: 8, title: 'XML', description: 'Geração do XML' }
];

export function WizardProvider({ children, companyId, employeeId, existingDraft }) {
  const [currentStep, setCurrentStep] = useState(0);
  const [formData, setFormData] = useState(existingDraft?.formData || INITIAL_FORM_DATA);
  const [isSaving, setIsSaving] = useState(false);
  const [draftId, setDraftId] = useState(existingDraft?.id || null);

  const updateFormData = useCallback((section, data) => {
    setFormData(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        ...data
      }
    }));
  }, []);

  const setFormDataFull = useCallback((data) => {
    setFormData(data);
  }, []);

  const nextStep = useCallback(() => {
    if (currentStep < STEPS.length) {
      setCurrentStep(prev => prev + 1);
    }
  }, [currentStep]);

  const prevStep = useCallback(() => {
    if (currentStep > 1) {
      setCurrentStep(prev => prev - 1);
    }
  }, [currentStep]);

  const goToStep = useCallback((step) => {
    if (step >= 1 && step <= STEPS.length) {
      setCurrentStep(step);
    }
  }, []);

  const resetWizard = useCallback(() => {
    setCurrentStep(1);
    setFormData(INITIAL_FORM_DATA);
    setDraftId(null);
  }, []);

  const isStepComplete = useCallback((stepId) => {
    switch (stepId) {
      case 1:
        return formData.ideEvento?.indRetif && formData.ideEvento?.tpAmb;
      case 2:
        return formData.ideEmpregador?.tpInsc && formData.ideEmpregador?.nrInsc;
      case 3:
        return formData.infoProcesso?.origem && formData.infoProcesso?.nrProcTrab;
      case 4:
        return formData.ideTrab?.cpfTrab && formData.ideTrab?.nmTrab;
      case 5:
        return formData.infoContr?.tpContr && formData.infoContr?.codCateg;
      case 6:
        return formData.infoBaseTrib?.periodos?.length > 0;
      case 7:
        return formData.validacao?.isValid;
      case 8:
        return !!formData.xmlGerado;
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
    isSaving,
    setIsSaving,
    draftId,
    setDraftId,
    companyId,
    employeeId
  };

  return (
    <WizardContext.Provider value={value}>
      {children}
    </WizardContext.Provider>
  );
}

export { STEPS, INITIAL_FORM_DATA };
export default WizardContext;
