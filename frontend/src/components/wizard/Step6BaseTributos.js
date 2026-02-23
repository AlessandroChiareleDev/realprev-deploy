import React, { useState, useMemo, useEffect, useRef, useCallback } from 'react';
import { useWizard } from './WizardContext';
import {
  IND_REPERC_OPTIONS,
  GRAU_EXP_OPTIONS,
  SIM_NAO_OPTIONS,
  TP_INSC_OPTIONS,
  COD_CATEG_OPTIONS,
  isIntermitente
} from '../../utils/s2500Options';

// Helper: formata digitação como MM/AAAA
const formatMonthInput = (value) => {
  const digits = value.replace(/\D/g, '').slice(0, 6);
  if (digits.length <= 2) return digits;
  return `${digits.slice(0, 2)}/${digits.slice(2)}`;
};

// Helper: converte MM/AAAA para AAAA-MM (ISO)
const monthToISO = (mmyyyy) => {
  if (!mmyyyy) return '';
  const parts = mmyyyy.split('/');
  if (parts.length === 2 && parts[1].length === 4) {
    return `${parts[1]}-${parts[0]}`;
  }
  return mmyyyy;
};

// Helper: converte AAAA-MM (ISO) para MM/AAAA
const isoToMonth = (iso) => {
  if (!iso) return '';
  if (iso.includes('/')) return iso;
  const parts = iso.split('-');
  if (parts.length === 2) {
    return `${parts[1]}/${parts[0]}`;
  }
  return iso;
};

// ============================================================================
// INPUT DE VALOR MONETÁRIO - PADRÃO S-2501 (centavos primeiro)
// ============================================================================

// Formata valor para exibição: 123456 -> "1.234,56"
const formatCurrencyDisplay = (value) => {
  if (!value && value !== 0) return '';
  const cleanedValue = String(value).replace(/\D/g, '');
  if (cleanedValue.length === 0) return '';
  
  const paddedValue = cleanedValue.padStart(3, '0');
  const integerPart = paddedValue.slice(0, -2);
  const decimalPart = paddedValue.slice(-2);
  const formattedIntegerPart = integerPart.replace(/^0+/, '') || '0';
  const finalInteger = formattedIntegerPart.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  return finalInteger + ',' + decimalPart;
};

// Converte exibição para API: "1.234,56" -> "1234.56"
const currencyToApi = (value) => {
  if (!value) return '';
  const cleaned = String(value).replace(/\D/g, '');
  if (cleaned.length === 0) return '';
  const paddedValue = cleaned.padStart(3, '0');
  const integerPart = paddedValue.slice(0, -2).replace(/^0+/, '') || '0';
  const decimalPart = paddedValue.slice(-2);
  return integerPart + '.' + decimalPart;
};

// Input monetário - usuário digita centavos primeiro (padrão S-2501)
const CurrencyInput = ({ value, onChange, placeholder = "0,00", style, ...props }) => {
  const handleChange = (e) => {
    const input = e.target.value;
    const cleaned = input.replace(/\D/g, '');
    
    if (cleaned.length === 0) {
      onChange('');
      return;
    }
    
    // Converte para API
    const apiValue = currencyToApi(cleaned);
    onChange(apiValue);
  };
  
  return (
    <input
      type="text"
      style={style}
      value={formatCurrencyDisplay(String(value || '').replace(/\D/g, '') || String(value || '').replace('.', '').replace(',', ''))}
      onChange={handleChange}
      placeholder={placeholder}
      {...props}
    />
  );
};

// Componente MonthInput com máscara MM/AAAA
const MonthInput = ({ value, onChange, style, ...props }) => {
  const [display, setDisplay] = useState(isoToMonth(value));
  
  useEffect(() => {
    setDisplay(isoToMonth(value));
  }, [value]);
  
  const handleChange = (e) => {
    const formatted = formatMonthInput(e.target.value);
    setDisplay(formatted);
    if (formatted.length === 7) {
      onChange(monthToISO(formatted));
    } else if (formatted === '') {
      onChange('');
    }
  };
  
  return (
    <input
      type="text"
      style={style}
      value={display}
      onChange={handleChange}
      placeholder="MM/AAAA"
      maxLength={7}
      {...props}
    />
  );
};

/**
 * Step 6: Bases e Tributos S-2500
 * Implementação COMPLETA conforme XSD evtProcTrab v_S_01_03_00
 * 
 * Estrutura XSD:
 * - ideEstab (tpInsc, nrInsc)
 * - infoVlr (compIni, compFim, indReperc, indenSD, indenAbono, abono[], idePeriodo[])
 * - idePeriodo (perRef, baseCalculo, infoFGTS, baseMudCateg, infoInterm)
 */

// Constantes de meses (fora do componente para evitar re-criação)
const MONTH_NAMES = ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ'];
const MONTH_FULL_NAMES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'];

// Opções de dias para infoInterm (0-31)
const DIAS_MES_OPTIONS = Array.from({ length: 32 }, (_, i) => ({ value: String(i), label: String(i) }));

export default function Step6BaseTributos() {
  const { formData, updateFormData } = useWizard();
  
  // Dados do contrato (vem do Step 5)
  const infoContr = formData.infoContr || {};
  const codCateg = infoContr.codCateg || '';
  const indCateg = infoContr.indCateg || '';
  
  // Dados do estabelecimento
  const ideEstab = infoContr.ideEstab || { tpInsc: '1', nrInsc: '', infoVlr: {} };
  const infoVlr = ideEstab.infoVlr || {};
  
  // Estado local para períodos
  const [currentPeriodIndex, setCurrentPeriodIndex] = useState(0);
  const [periodos, setPeriodos] = useState(infoVlr.idePeriodo || []);
  const [showFgtsMap, setShowFgtsMap] = useState({});
  const [showMudCategMap, setShowMudCategMap] = useState({});
  const [showIntermMap, setShowIntermMap] = useState({});
  
  // Ref para evitar loop infinito no sync
  const prevPeriodosRef = useRef(JSON.stringify(periodos));
  const formDataRef = useRef(formData);
  
  // Manter formDataRef atualizado
  useEffect(() => {
    formDataRef.current = formData;
  }, [formData]);

  // Calcular meses disponíveis baseado em compIni e compFim
  const availableMonths = useMemo(() => {
    const compIni = infoVlr.compIni || '';
    const compFim = infoVlr.compFim || '';
    
    if (!compIni || !compFim) return [];
    
    // Parse AAAA-MM
    const parseCompetencia = (str) => {
      const parts = str.split('-');
      if (parts.length !== 2) return null;
      const year = parseInt(parts[0]);
      const month = parseInt(parts[1]);
      if (isNaN(year) || isNaN(month) || month < 1 || month > 12 || year < 1900 || year > 2100) {
        return null;
      }
      return { year, month };
    };

    const ini = parseCompetencia(compIni);
    const fim = parseCompetencia(compFim);
    
    if (!ini || !fim) return [];

    // Validar: início deve ser <= fim
    if (ini.year > fim.year || (ini.year === fim.year && ini.month > fim.month)) {
      return [];
    }

    // Limite máximo de 120 meses (10 anos)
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
  }, [infoVlr.compIni, infoVlr.compFim]);

  // Anos únicos para o grid
  const uniqueYears = useMemo(() => {
    const yearsSet = new Set(availableMonths.map(m => m.year));
    return Array.from(yearsSet).sort((a, b) => a - b);
  }, [availableMonths]);

  // Auto-criar períodos quando indReperc é 1 ou 5 (com tributação/FGTS)
  useEffect(() => {
    if (['1', '5'].includes(infoVlr.indReperc) && availableMonths.length > 0 && periodos.length === 0) {
      const newPeriods = availableMonths.map(m => ({
        perRef: m.perRef,
        baseCalculo: {
          vrBcCpMensal: '',
          vrInss: '',
          vrBcCp13: '',
          vrInss13: '',
          infoAgNocivo: { grauExp: '1' }  // Padrão: 1 (não enseja aposentadoria especial)
        },
        infoFGTS: null,
        baseMudCateg: null,
        infoInterm: []
      }));
      setPeriodos(newPeriods);
    }
  }, [availableMonths, infoVlr.indReperc, periodos.length]);

  // Sincronização bidirecional: contexto -> estado local
  // Atualiza estado local se o contexto mudar externamente (ex: navegação, reset)
  useEffect(() => {
    const contextPeriodos = formData.infoContr?.ideEstab?.infoVlr?.idePeriodo || [];
    const contextJson = JSON.stringify(contextPeriodos);
    const localJson = JSON.stringify(periodos);
    
    // Só atualiza se o contexto for diferente E não for vazio quando local não é
    if (contextJson !== localJson && contextJson !== prevPeriodosRef.current) {
      // Contexto mudou externamente
      if (contextPeriodos.length > 0 || periodos.length === 0) {
        setPeriodos(contextPeriodos);
        prevPeriodosRef.current = contextJson;
      }
    }
  }, [formData.infoContr?.ideEstab?.infoVlr?.idePeriodo]);

  // Sincronizar períodos com o contexto (usando refs para evitar loop)
  useEffect(() => {
    const currentJson = JSON.stringify(periodos);
    if (prevPeriodosRef.current !== currentJson) {
      prevPeriodosRef.current = currentJson;
      const currentFormData = formDataRef.current;
      updateFormData('infoContr', {
        ...currentFormData.infoContr,
        ideEstab: {
          ...currentFormData.infoContr?.ideEstab,
          infoVlr: {
            ...currentFormData.infoContr?.ideEstab?.infoVlr,
            idePeriodo: periodos
          }
        }
      });
    }
  }, [periodos, updateFormData]);

  // Handlers para ideEstab (estáveis sem deps de formData)
  const handleIdeEstabChange = useCallback((field, value) => {
    const currentFormData = formDataRef.current;
    updateFormData('infoContr', {
      ...currentFormData.infoContr,
      ideEstab: { ...currentFormData.infoContr?.ideEstab, [field]: value }
    });
  }, [updateFormData]);

  // Handlers para infoVlr (estáveis sem deps de formData)
  const handleInfoVlrChange = useCallback((field, value) => {
    const currentFormData = formDataRef.current;
    updateFormData('infoContr', {
      ...currentFormData.infoContr,
      ideEstab: {
        ...currentFormData.infoContr?.ideEstab,
        infoVlr: { ...currentFormData.infoContr?.ideEstab?.infoVlr, [field]: value }
      }
    });
  }, [updateFormData]);

  // Helpers para períodos
  const isMonthAvailable = (year, month) => {
    const perRef = `${year}-${String(month).padStart(2, '0')}`;
    return availableMonths.some(m => m.perRef === perRef);
  };

  const isMonthFilled = (perRef) => {
    const period = periodos.find(p => p.perRef === perRef);
    if (!period) return false;
    return period.baseCalculo?.vrBcCpMensal !== '' && period.baseCalculo?.vrBcCpMensal !== undefined;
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

  // Atualizar campo do período
  const updatePeriodField = (index, field, value) => {
    setPeriodos(prev => prev.map((p, i) => 
      i === index ? { ...p, baseCalculo: { ...p.baseCalculo, [field]: value } } : p
    ));
  };

  // Atualizar grau de exposição
  const updateGrauExp = (index, value) => {
    setPeriodos(prev => prev.map((p, i) => 
      i === index ? {
        ...p,
        baseCalculo: {
          ...p.baseCalculo,
          // Sempre incluir infoAgNocivo - grauExp=1 é obrigatório no XSD para categorias 1XX/2XX/3XX
          infoAgNocivo: { grauExp: value || '1' }
        }
      } : p
    ));
  };

  // Atualizar campo FGTS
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

  // Atualizar campo baseMudCateg (mudança de categoria)
  const updateBaseMudCategField = (index, field, value) => {
    setPeriodos(prev => prev.map((p, i) => {
      if (i === index) {
        return {
          ...p,
          baseMudCateg: { ...(p.baseMudCateg || { codCateg: '', vrBcCPrev: '' }), [field]: value }
        };
      }
      return p;
    }));
  };

  // Atualizar infoInterm (dias trabalhados intermitente)
  // XSD: infoInterm { dia: number, hrsTrab?: string (HHMM) quando classTrib=22 }
  const updateInfoIntermDia = (index, dias, hrsTrabValue = null) => {
    setPeriodos(prev => prev.map((p, i) => {
      if (i === index) {
        // Se já existe hrsTrab no período, preservar
        const existingHrsTrab = p.infoInterm?.[0]?.hrsTrab || '';
        const finalHrsTrab = hrsTrabValue !== null ? hrsTrabValue : existingHrsTrab;
        
        const diaArray = dias.split(',')
          .map(d => d.trim())
          .filter(d => d !== '' && !isNaN(parseInt(d)))
          .map(d => {
            const obj = { dia: parseInt(d) };
            // Adiciona hrsTrab se houver valor (para classTrib=22 MEI)
            if (finalHrsTrab && finalHrsTrab.trim() !== '') {
              obj.hrsTrab = finalHrsTrab.replace(/[^0-9]/g, '').substring(0, 4);
            }
            return obj;
          });
        return {
          ...p,
          infoInterm: diaArray
        };
      }
      return p;
    }));
  };

  // Atualizar hrsTrab de todos os dias em infoInterm
  const updateInfoIntermHrsTrab = (index, hrsTrab) => {
    setPeriodos(prev => prev.map((p, i) => {
      if (i === index && p.infoInterm && p.infoInterm.length > 0) {
        const sanitizedHrs = hrsTrab.replace(/[^0-9]/g, '').substring(0, 4);
        return {
          ...p,
          infoInterm: p.infoInterm.map(item => ({
            ...item,
            hrsTrab: sanitizedHrs || undefined
          }))
        };
      }
      return p;
    }));
  };

  // Toggle baseMudCateg
  const toggleMudCateg = (perRef) => {
    const isCurrentlyShowing = showMudCategMap[perRef] || false;
    setShowMudCategMap(prev => ({ ...prev, [perRef]: !isCurrentlyShowing }));
    
    if (!isCurrentlyShowing) {
      const periodIndex = periodos.findIndex(p => p.perRef === perRef);
      if (periodIndex >= 0 && !periodos[periodIndex].baseMudCateg) {
        setPeriodos(prev => prev.map((p, i) => 
          i === periodIndex ? {
            ...p,
            baseMudCateg: { codCateg: '', vrBcCPrev: '' }
          } : p
        ));
      }
    }
  };

  // Toggle infoInterm
  const toggleInfoInterm = (perRef) => {
    const isCurrentlyShowing = showIntermMap[perRef] || false;
    setShowIntermMap(prev => ({ ...prev, [perRef]: !isCurrentlyShowing }));
    
    if (!isCurrentlyShowing) {
      const periodIndex = periodos.findIndex(p => p.perRef === perRef);
      if (periodIndex >= 0 && (!periodos[periodIndex].infoInterm || periodos[periodIndex].infoInterm.length === 0)) {
        setPeriodos(prev => prev.map((p, i) => 
          i === periodIndex ? {
            ...p,
            infoInterm: []
          } : p
        ));
      }
    }
  };

  // Preencher com zeros
  const fillWithZero = () => {
    if (currentPeriodIndex < 0 || currentPeriodIndex >= periodos.length) return;
    const currentPerRef = periodos[currentPeriodIndex].perRef;
    const fgtsIsActive = showFgtsMap[currentPerRef] || periodos[currentPeriodIndex].infoFGTS;
    
    setPeriodos(prev => prev.map((p, i) => 
      i === currentPeriodIndex ? {
        ...p,
        baseCalculo: {
          vrBcCpMensal: '0.00',
          vrInss: '0.00',
          vrBcCp13: '0.00',
          vrInss13: '0.00',
          infoAgNocivo: { grauExp: p.baseCalculo?.infoAgNocivo?.grauExp || '1' }
        },
        infoFGTS: fgtsIsActive ? { vrBcFGTSProcTrab: '0.00', vrBcFGTSSefip: '0.00', vrBcFGTSDecAnt: '0.00' } : p.infoFGTS
      } : p
    ));
  };

  // Copiar do período anterior
  const copyFromPrevious = () => {
    if (currentPeriodIndex <= 0 || currentPeriodIndex >= periodos.length) return;
    const previousPeriod = periodos[currentPeriodIndex - 1];
    const currentPerRef = periodos[currentPeriodIndex].perRef;
    
    setPeriodos(prev => prev.map((p, i) => 
      i === currentPeriodIndex ? {
        ...p,
        baseCalculo: previousPeriod.baseCalculo ? { ...previousPeriod.baseCalculo } : p.baseCalculo,
        infoFGTS: previousPeriod.infoFGTS ? { ...previousPeriod.infoFGTS } : p.infoFGTS
      } : p
    ));
    
    if (previousPeriod.infoFGTS) {
      setShowFgtsMap(prev => ({ ...prev, [currentPerRef]: true }));
    }
  };

  // Replicar para todos
  const replicateToAll = () => {
    if (currentPeriodIndex < 0 || periodos.length === 0) return;
    const current = periodos[currentPeriodIndex];
    setPeriodos(prev => prev.map(p => ({
      ...p,
      baseCalculo: current.baseCalculo ? { ...current.baseCalculo } : p.baseCalculo,
      infoFGTS: current.infoFGTS ? { ...current.infoFGTS } : p.infoFGTS
    })));
  };

  // Toggle FGTS
  const toggleFgts = (perRef) => {
    const isCurrentlyShowing = showFgtsMap[perRef] || false;
    setShowFgtsMap(prev => ({ ...prev, [perRef]: !isCurrentlyShowing }));
    
    if (!isCurrentlyShowing) {
      const periodIndex = periodos.findIndex(p => p.perRef === perRef);
      if (periodIndex >= 0 && !periodos[periodIndex].infoFGTS) {
        setPeriodos(prev => prev.map((p, i) => 
          i === periodIndex ? {
            ...p,
            infoFGTS: { vrBcFGTSProcTrab: '', vrBcFGTSSefip: '', vrBcFGTSDecAnt: '' }
          } : p
        ));
      }
    }
  };

  // Formatar período para exibição
  const formatPerRef = (perRef) => {
    if (!perRef) return '';
    const [year, month] = perRef.split('-');
    return `${MONTH_FULL_NAMES[parseInt(month) - 1]}/${year}`;
  };

  // Período atual
  const currentPeriod = periodos[currentPeriodIndex] || null;

  // Verificações condicionais
  const showPeriodos = ['1', '5'].includes(infoVlr.indReperc);
  const showAbono = infoVlr.indenAbono === 'S';
  const needsIntermitenteInfo = isIntermitente(codCateg);
  const needsMudCategInfo = indCateg === 'S';

  // Calcular totais
  const totals = useMemo(() => {
    return periodos.reduce((acc, p) => ({
      bcCpMensal: acc.bcCpMensal + (parseFloat(p.baseCalculo?.vrBcCpMensal) || 0),
      inss: acc.inss + (parseFloat(p.baseCalculo?.vrInss) || 0),
      bcCp13: acc.bcCp13 + (parseFloat(p.baseCalculo?.vrBcCp13) || 0),
      inss13: acc.inss13 + (parseFloat(p.baseCalculo?.vrInss13) || 0),
      bcFgts: acc.bcFgts + (parseFloat(p.infoFGTS?.vrBcFGTSProcTrab) || 0)
    }), { bcCpMensal: 0, inss: 0, bcCp13: 0, inss13: 0, bcFgts: 0 });
  }, [periodos]);

  const formatCurrency = (value) => {
    const num = parseFloat(value);
    if (isNaN(num)) return 'R$ 0,00';
    return num.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
  };

  const styles = {
    section: {
      backgroundColor: '#fff',
      borderRadius: '8px',
      padding: '24px',
      marginBottom: '20px',
      border: '1px solid #e0e0e0'
    },
    sectionTitle: {
      fontSize: '16px',
      fontWeight: '600',
      color: '#1976d2',
      marginBottom: '20px',
      paddingBottom: '10px',
      borderBottom: '2px solid #e3f2fd',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    grid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(2, 1fr)',
      gap: '20px'
    },
    grid3: {
      display: 'grid',
      gridTemplateColumns: 'repeat(3, 1fr)',
      gap: '20px'
    },
    grid4: {
      display: 'grid',
      gridTemplateColumns: 'repeat(4, 1fr)',
      gap: '15px'
    },
    formGroup: {
      display: 'flex',
      flexDirection: 'column'
    },
    label: {
      fontSize: '13px',
      fontWeight: '500',
      color: '#555',
      marginBottom: '6px'
    },
    required: {
      color: '#d32f2f'
    },
    input: {
      padding: '12px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px',
      width: '100%',
      boxSizing: 'border-box'
    },
    inputCurrency: {
      padding: '12px',
      paddingLeft: '40px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px',
      width: '100%',
      boxSizing: 'border-box'
    },
    currencyPrefix: {
      position: 'absolute',
      left: '12px',
      top: '50%',
      transform: 'translateY(-50%)',
      color: '#6b7280',
      fontSize: '14px'
    },
    select: {
      padding: '12px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px',
      backgroundColor: '#fff',
      cursor: 'pointer',
      width: '100%'
    },
    hint: {
      fontSize: '11px',
      color: '#888',
      marginTop: '4px'
    },
    infoBox: {
      backgroundColor: '#e3f2fd',
      borderRadius: '8px',
      padding: '16px',
      marginBottom: '20px',
      display: 'flex',
      gap: '12px',
      border: '1px solid #90caf9'
    },
    warningBox: {
      backgroundColor: '#fff3e0',
      borderRadius: '8px',
      padding: '16px',
      marginBottom: '20px',
      display: 'flex',
      gap: '12px',
      border: '1px solid #ffcc80'
    },
    successBox: {
      backgroundColor: '#e8f5e9',
      borderRadius: '8px',
      padding: '16px',
      marginTop: '20px',
      border: '1px solid #a5d6a7'
    },
    monthGrid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(12, 1fr)',
      gap: '8px'
    },
    monthButton: {
      padding: '10px 4px',
      borderRadius: '8px',
      fontSize: '12px',
      fontWeight: '600',
      cursor: 'pointer',
      transition: 'all 0.2s ease',
      position: 'relative',
      border: '2px solid'
    },
    actionButton: {
      padding: '8px 12px',
      border: '1px solid #d1d5db',
      borderRadius: '6px',
      background: '#fff',
      fontSize: '12px',
      cursor: 'pointer',
      color: '#374151'
    },
    actionButtonBlue: {
      padding: '8px 12px',
      border: '1px solid #3b82f6',
      borderRadius: '6px',
      background: '#eff6ff',
      fontSize: '12px',
      cursor: 'pointer',
      color: '#1d4ed8'
    },
    actionButtonGreen: {
      padding: '8px 12px',
      border: '1px solid #22c55e',
      borderRadius: '6px',
      background: '#f0fdf4',
      fontSize: '12px',
      cursor: 'pointer',
      color: '#15803d'
    },
    navButton: {
      padding: '10px 20px',
      border: '1px solid #d1d5db',
      borderRadius: '6px',
      background: '#fff',
      cursor: 'pointer',
      color: '#374151'
    },
    navButtonPrimary: {
      padding: '10px 20px',
      border: '1px solid #1976d2',
      borderRadius: '6px',
      background: '#1976d2',
      cursor: 'pointer',
      color: '#fff'
    },
    periodForm: {
      marginTop: '32px',
      padding: '24px',
      background: '#f8fafc',
      borderRadius: '12px',
      border: '1px solid #e2e8f0'
    },
    fgtsToggle: {
      marginTop: '24px',
      padding: '16px',
      background: '#fff',
      borderRadius: '8px',
      border: '1px solid #e5e7eb'
    },
    legend: {
      display: 'flex',
      gap: '16px',
      marginTop: '16px',
      flexWrap: 'wrap'
    },
    legendItem: {
      display: 'flex',
      alignItems: 'center',
      gap: '6px'
    },
    legendBox: {
      width: '16px',
      height: '16px',
      borderRadius: '4px'
    },
    summaryGrid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(3, 1fr)',
      gap: '20px'
    },
    summaryItem: {
      textAlign: 'center',
      padding: '16px',
      background: '#f0fdf4',
      borderRadius: '8px'
    },
    summaryLabel: {
      fontSize: '12px',
      color: '#666',
      marginBottom: '4px'
    },
    summaryValue: {
      fontSize: '18px',
      fontWeight: '600',
      color: '#2e7d32'
    }
  };

  return (
    <div>
      {/* SEÇÃO 1: IDENTIFICAÇÃO DO ESTABELECIMENTO */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>
          🏢 Identificação do Estabelecimento (ideEstab)
        </h3>

        <div style={styles.infoBox}>
          <span style={{ fontSize: '20px' }}>ℹ️</span>
          <div>
            <p style={{ fontSize: '14px', fontWeight: '500', color: '#1565c0', margin: 0 }}>
              Estabelecimento responsável pelo pagamento
            </p>
            <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
              Informe o estabelecimento que será responsável pelo pagamento ao trabalhador dos valores decorrentes do processo trabalhista.
            </p>
          </div>
        </div>

        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Tipo de Inscrição <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={ideEstab.tpInsc || '1'}
              onChange={(e) => handleIdeEstabChange('tpInsc', e.target.value)}
            >
              {TP_INSC_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.value} - {opt.label}</option>
              ))}
            </select>
            <span style={styles.hint}>CNPJ para PJ, CPF para empregador doméstico</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Número de Inscrição <span style={styles.required}>*</span>
            </label>
            <input
              type="text"
              style={styles.input}
              value={ideEstab.nrInsc || ''}
              onChange={(e) => handleIdeEstabChange('nrInsc', e.target.value)}
              placeholder={ideEstab.tpInsc === '1' ? '00.000.000/0000-00' : '000.000.000-00'}
              maxLength={ideEstab.tpInsc === '1' ? 18 : 14}
            />
            <span style={styles.hint}>
              {ideEstab.tpInsc === '1' ? 'CNPJ completo (14 dígitos)' : 'CPF completo (11 dígitos)'}
            </span>
          </div>
        </div>
      </div>

      {/* SEÇÃO 2: INFORMAÇÕES DE VALORES */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>
          📊 Informações dos Períodos e Valores (infoVlr)
        </h3>

        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Competência Inicial <span style={styles.required}>*</span>
            </label>
            <MonthInput
              style={styles.input}
              value={infoVlr.compIni || ''}
              onChange={(val) => handleInfoVlrChange('compIni', val)}
            />
            <span style={styles.hint}>Mês/ano inicial do processo (MM/AAAA)</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Competência Final <span style={styles.required}>*</span>
            </label>
            <MonthInput
              style={styles.input}
              value={infoVlr.compFim || ''}
              onChange={(val) => handleInfoVlrChange('compFim', val)}
            />
            <span style={styles.hint}>Mês/ano final do processo (MM/AAAA)</span>
          </div>
        </div>

        <div style={{ marginTop: '20px' }}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Indicador de Repercussão <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={infoVlr.indReperc || ''}
              onChange={(e) => handleInfoVlrChange('indReperc', e.target.value)}
            >
              <option value="">Selecione...</option>
              {IND_REPERC_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.value} - {opt.label}</option>
              ))}
            </select>
            <span style={styles.hint}>
              Opções 1 e 5 exigem preenchimento das bases de cálculo por período
            </span>
          </div>
        </div>

        <div style={{ ...styles.grid3, marginTop: '20px' }}>
          <div style={styles.formGroup}>
            <label style={styles.label}>Indenização Seguro-Desemprego?</label>
            <select
              style={styles.select}
              value={infoVlr.indenSD || ''}
              onChange={(e) => handleInfoVlrChange('indenSD', e.target.value)}
            >
              <option value="">Selecione...</option>
              {SIM_NAO_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Indenização Abono Salarial?</label>
            <select
              style={styles.select}
              value={infoVlr.indenAbono || ''}
              onChange={(e) => handleInfoVlrChange('indenAbono', e.target.value)}
            >
              <option value="">Selecione...</option>
              {SIM_NAO_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
          </div>

          {showAbono && (
            <div style={styles.formGroup}>
              <label style={styles.label}>Ano(s)-Base do Abono</label>
              <input
                type="text"
                style={styles.input}
                value={(infoVlr.abono || []).map(a => a.anoBase).join(', ')}
                onChange={(e) => {
                  const anos = e.target.value.split(',').map(a => ({ anoBase: a.trim() })).filter(a => a.anoBase);
                  handleInfoVlrChange('abono', anos);
                }}
                placeholder="2023, 2024"
              />
              <span style={styles.hint}>Anos separados por vírgula</span>
            </div>
          )}
        </div>
      </div>

      {/* SEÇÃO 3: GRID DE PERÍODOS (se indReperc = 1 ou 5) */}
      {showPeriodos && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            📅 Bases de Cálculo por Período (idePeriodo)
          </h3>

          {availableMonths.length === 0 ? (
            <div style={styles.warningBox}>
              <span style={{ fontSize: '20px' }}>⚠️</span>
              <div>
                <p style={{ fontSize: '14px', fontWeight: '500', color: '#e65100', margin: 0 }}>
                  Defina as competências inicial e final
                </p>
                <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                  Preencha os campos "Competência Inicial" e "Competência Final" acima para habilitar o preenchimento dos períodos.
                </p>
              </div>
            </div>
          ) : (
            <>
              {/* Alertas condicionais */}
              {needsIntermitenteInfo && (
                <div style={styles.warningBox}>
                  <span style={{ fontSize: '20px' }}>⚠️</span>
                  <div>
                    <p style={{ fontSize: '14px', fontWeight: '500', color: '#e65100', margin: 0 }}>
                      Contrato Intermitente - Categoria 111
                    </p>
                    <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                      Você precisará informar os dias trabalhados (infoInterm) em cada período.
                    </p>
                  </div>
                </div>
              )}

              {needsMudCategInfo && (
                <div style={styles.warningBox}>
                  <span style={{ fontSize: '20px' }}>⚠️</span>
                  <div>
                    <p style={{ fontSize: '14px', fontWeight: '500', color: '#e65100', margin: 0 }}>
                      Mudança de Categoria Reconhecida
                    </p>
                    <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                      Você poderá informar as bases já declaradas em GFIP (baseMudCateg) nos períodos aplicáveis.
                    </p>
                  </div>
                </div>
              )}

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
                  <div style={styles.monthGrid}>
                    {Array.from({ length: 12 }, (_, i) => i + 1).map(month => {
                      const perRef = `${year}-${String(month).padStart(2, '0')}`;
                      const available = isMonthAvailable(year, month);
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
                            ...styles.monthButton,
                            background: bgColor,
                            borderColor,
                            color: textColor,
                            boxShadow,
                            cursor: available ? 'pointer' : 'not-allowed'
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
                              boxShadow: '0 1px 2px rgba(0,0,0,0.2)',
                              color: '#22c55e'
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
              <div style={styles.legend}>
                <div style={styles.legendItem}>
                  <div style={{ ...styles.legendBox, background: '#9333ea' }} />
                  <span style={{ fontSize: '12px', color: '#666' }}>Mês atual</span>
                </div>
                <div style={styles.legendItem}>
                  <div style={{ ...styles.legendBox, background: '#22c55e' }} />
                  <span style={{ fontSize: '12px', color: '#666' }}>Preenchido</span>
                </div>
                <div style={styles.legendItem}>
                  <div style={{ ...styles.legendBox, background: '#fff', border: '1px solid #d1d5db' }} />
                  <span style={{ fontSize: '12px', color: '#666' }}>Disponível</span>
                </div>
                <div style={styles.legendItem}>
                  <div style={{ ...styles.legendBox, background: '#f9fafb', border: '1px solid #e5e7eb' }} />
                  <span style={{ fontSize: '12px', color: '#666' }}>Indisponível</span>
                </div>
              </div>

              {/* Formulário do Período Atual */}
              {currentPeriod && (
                <div style={styles.periodForm}>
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
                      <button type="button" onClick={fillWithZero} style={styles.actionButton}>
                        Preencher 0,00
                      </button>
                      {currentPeriodIndex > 0 && (
                        <button type="button" onClick={copyFromPrevious} style={styles.actionButtonBlue}>
                          Copiar do anterior
                        </button>
                      )}
                      <button type="button" onClick={replicateToAll} style={styles.actionButtonGreen}>
                        Replicar para todos
                      </button>
                    </div>
                  </div>

                  {/* Campos principais - Bases de Cálculo CP + INSS */}
                  <div style={styles.grid4}>
                    <div style={styles.formGroup}>
                      <label style={styles.label}>
                        Base de Cálculo CP (Mensal) <span style={styles.required}>*</span>
                      </label>
                      <div style={{ position: 'relative' }}>
                        <span style={styles.currencyPrefix}>R$</span>
                        <CurrencyInput
                          style={styles.inputCurrency}
                          value={currentPeriod.baseCalculo?.vrBcCpMensal || ''}
                          onChange={(val) => updatePeriodField(currentPeriodIndex, 'vrBcCpMensal', val)}
                          placeholder="0,00"
                        />
                      </div>
                    </div>
                    <div style={styles.formGroup}>
                      <label style={styles.label}>
                        INSS Salário
                      </label>
                      <div style={{ position: 'relative' }}>
                        <span style={styles.currencyPrefix}>R$</span>
                        <CurrencyInput
                          style={styles.inputCurrency}
                          value={currentPeriod.baseCalculo?.vrInss || ''}
                          onChange={(val) => updatePeriodField(currentPeriodIndex, 'vrInss', val)}
                          placeholder="0,00"
                        />
                      </div>
                    </div>
                    <div style={styles.formGroup}>
                      <label style={styles.label}>
                        Base de Cálculo CP (13º)
                      </label>
                      <div style={{ position: 'relative' }}>
                        <span style={styles.currencyPrefix}>R$</span>
                        <CurrencyInput
                          style={styles.inputCurrency}
                          value={currentPeriod.baseCalculo?.vrBcCp13 || ''}
                          onChange={(val) => updatePeriodField(currentPeriodIndex, 'vrBcCp13', val)}
                          placeholder="0,00"
                        />
                      </div>
                    </div>
                    <div style={styles.formGroup}>
                      <label style={styles.label}>
                        INSS 13º
                      </label>
                      <div style={{ position: 'relative' }}>
                        <span style={styles.currencyPrefix}>R$</span>
                        <CurrencyInput
                          style={styles.inputCurrency}
                          value={currentPeriod.baseCalculo?.vrInss13 || ''}
                          onChange={(val) => updatePeriodField(currentPeriodIndex, 'vrInss13', val)}
                          placeholder="0,00"
                        />
                      </div>
                    </div>
                  </div>

                  <div style={{ marginTop: '16px' }}>
                    <div style={styles.formGroup}>
                      <label style={styles.label}>Grau de Exposição a Agentes Nocivos</label>
                      <select
                        style={{ ...styles.select, maxWidth: '500px' }}
                        value={currentPeriod.baseCalculo?.infoAgNocivo?.grauExp || '1'}
                        onChange={(e) => updateGrauExp(currentPeriodIndex, e.target.value)}
                      >
                        {GRAU_EXP_OPTIONS.map(opt => (
                          <option key={opt.value} value={opt.value}>{opt.label}</option>
                        ))}
                      </select>
                    </div>
                  </div>

                  {/* Toggle FGTS */}
                  <div style={styles.fgtsToggle}>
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
                          Informações de bases de cálculo de FGTS para geração de guia no FGTS Digital
                        </p>
                      </div>
                    </label>

                    {showFgtsMap[currentPeriod.perRef] && (
                      <div style={{ marginTop: '20px', paddingTop: '20px', borderTop: '1px solid #e5e7eb' }}>
                        <div style={styles.grid3}>
                          <div style={styles.formGroup}>
                            <label style={styles.label}>BC FGTS - Processo Trabalhista</label>
                            <div style={{ position: 'relative' }}>
                              <span style={styles.currencyPrefix}>R$</span>
                              <CurrencyInput
                                style={styles.inputCurrency}
                                value={currentPeriod.infoFGTS?.vrBcFGTSProcTrab || ''}
                                onChange={(val) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSProcTrab', val)}
                                placeholder="0,00"
                              />
                            </div>
                            <span style={styles.hint}>FGTS ainda não declarado</span>
                          </div>
                          <div style={styles.formGroup}>
                            <label style={styles.label}>BC FGTS - Declarado em SEFIP</label>
                            <div style={{ position: 'relative' }}>
                              <span style={styles.currencyPrefix}>R$</span>
                              <CurrencyInput
                                style={styles.inputCurrency}
                                value={currentPeriod.infoFGTS?.vrBcFGTSSefip || ''}
                                onChange={(val) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSSefip', val)}
                                placeholder="0,00"
                              />
                            </div>
                            <span style={styles.hint}>Declarado em SEFIP, não recolhido</span>
                          </div>
                          <div style={styles.formGroup}>
                            <label style={styles.label}>BC FGTS - Declarado Anteriormente</label>
                            <div style={{ position: 'relative' }}>
                              <span style={styles.currencyPrefix}>R$</span>
                              <CurrencyInput
                                style={styles.inputCurrency}
                                value={currentPeriod.infoFGTS?.vrBcFGTSDecAnt || ''}
                                onChange={(val) => updatePeriodFgtsField(currentPeriodIndex, 'vrBcFGTSDecAnt', val)}
                                placeholder="0,00"
                              />
                            </div>
                            <span style={styles.hint}>Declarado no eSocial, não recolhido</span>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Toggle baseMudCateg (se indCateg = S) */}
                  {needsMudCategInfo && (
                    <div style={styles.fgtsToggle}>
                      <label style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer' }}>
                        <input
                          type="checkbox"
                          checked={showMudCategMap[currentPeriod.perRef] || false}
                          onChange={() => toggleMudCateg(currentPeriod.perRef)}
                          style={{ width: '18px', height: '18px' }}
                        />
                        <div>
                          <span style={{ fontSize: '14px', fontWeight: '600', color: '#1f2937' }}>
                            🔄 Informar base de mudança de categoria (baseMudCateg)?
                          </span>
                          <p style={{ fontSize: '12px', color: '#6b7280', margin: '4px 0 0' }}>
                            Valores declarados em GFIP para categoria anterior
                          </p>
                        </div>
                      </label>

                      {showMudCategMap[currentPeriod.perRef] && (
                        <div style={{ marginTop: '20px', paddingTop: '20px', borderTop: '1px solid #e5e7eb' }}>
                          <div style={styles.grid}>
                            <div style={styles.formGroup}>
                              <label style={styles.label}>
                                Código da Categoria Anterior <span style={styles.required}>*</span>
                              </label>
                              <select
                                style={styles.select}
                                value={currentPeriod.baseMudCateg?.codCateg || ''}
                                onChange={(e) => updateBaseMudCategField(currentPeriodIndex, 'codCateg', e.target.value)}
                              >
                                <option value="">Selecione...</option>
                                {COD_CATEG_OPTIONS.map(opt => (
                                  <option key={opt.value} value={opt.value}>{opt.value} - {opt.label}</option>
                                ))}
                              </select>
                              <span style={styles.hint}>Categoria declarada anteriormente em GFIP</span>
                            </div>
                            <div style={styles.formGroup}>
                              <label style={styles.label}>
                                BC Contribuição Previdenciária (GFIP) <span style={styles.required}>*</span>
                              </label>
                              <div style={{ position: 'relative' }}>
                                <span style={styles.currencyPrefix}>R$</span>
                                <CurrencyInput
                                  style={styles.inputCurrency}
                                  value={currentPeriod.baseMudCateg?.vrBcCPrev || ''}
                                  onChange={(val) => updateBaseMudCategField(currentPeriodIndex, 'vrBcCPrev', val)}
                                  placeholder="0,00"
                                />
                              </div>
                              <span style={styles.hint}>Valor BC declarado em GFIP para a categoria anterior</span>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Toggle infoInterm (se categoria = 111) */}
                  {needsIntermitenteInfo && (
                    <div style={styles.fgtsToggle}>
                      <label style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer' }}>
                        <input
                          type="checkbox"
                          checked={showIntermMap[currentPeriod.perRef] || false}
                          onChange={() => toggleInfoInterm(currentPeriod.perRef)}
                          style={{ width: '18px', height: '18px' }}
                        />
                        <div>
                          <span style={{ fontSize: '14px', fontWeight: '600', color: '#1f2937' }}>
                            📆 Informar dias trabalhados (infoInterm)?
                          </span>
                          <p style={{ fontSize: '12px', color: '#6b7280', margin: '4px 0 0' }}>
                            Obrigatório para trabalhadores intermitentes (categoria 111)
                          </p>
                        </div>
                      </label>

                      {showIntermMap[currentPeriod.perRef] && (
                        <div style={{ marginTop: '20px', paddingTop: '20px', borderTop: '1px solid #e5e7eb' }}>
                          <div style={styles.formGroup}>
                            <label style={styles.label}>
                              Dias Trabalhados no Período <span style={styles.required}>*</span>
                            </label>
                            <input
                              type="text"
                              style={styles.input}
                              value={(currentPeriod.infoInterm || []).map(d => d.dia).join(', ')}
                              onChange={(e) => updateInfoIntermDia(currentPeriodIndex, e.target.value)}
                              placeholder="1, 5, 10, 15, 20, 25"
                            />
                            <span style={styles.hint}>
                              Dias do mês em que houve trabalho (separados por vírgula). 
                              Valores de 0 a 31 (0 = sem trabalho no mês).
                            </span>
                          </div>

                          {/* Campo hrsTrab - obrigatório quando classTrib=22 (MEI) */}
                          <div style={styles.formGroup}>
                            <label style={styles.label}>
                              Horas Trabalhadas (HHMM)
                              <span style={{ 
                                fontSize: '11px', 
                                color: '#6b7280', 
                                fontWeight: 'normal',
                                marginLeft: '8px' 
                              }}>
                                Obrigatório para classTrib=22 (MEI)
                              </span>
                            </label>
                            <input
                              type="text"
                              style={{ ...styles.input, maxWidth: '120px' }}
                              value={(currentPeriod.infoInterm || [])[0]?.hrsTrab || ''}
                              onChange={(e) => updateInfoIntermHrsTrab(currentPeriodIndex, e.target.value)}
                              placeholder="0,00"
                              maxLength={4}
                            />
                            <span style={styles.hint}>
                              Total de horas trabalhadas no formato HHMM (ex: 0800 = 8 horas).
                              Aplicado a todos os dias informados acima.
                            </span>
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Navegação entre meses */}
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '24px' }}>
                    <button
                      type="button"
                      disabled={currentPeriodIndex === 0}
                      onClick={() => setCurrentPeriodIndex(prev => prev - 1)}
                      style={{
                        ...styles.navButton,
                        opacity: currentPeriodIndex === 0 ? 0.5 : 1,
                        cursor: currentPeriodIndex === 0 ? 'not-allowed' : 'pointer'
                      }}
                    >
                      ← Mês Anterior
                    </button>
                    <button
                      type="button"
                      disabled={currentPeriodIndex >= periodos.length - 1}
                      onClick={() => setCurrentPeriodIndex(prev => prev + 1)}
                      style={{
                        ...styles.navButtonPrimary,
                        opacity: currentPeriodIndex >= periodos.length - 1 ? 0.5 : 1,
                        cursor: currentPeriodIndex >= periodos.length - 1 ? 'not-allowed' : 'pointer'
                      }}
                    >
                      Próximo Mês →
                    </button>
                  </div>
                </div>
              )}

              {/* Resumo dos Totais */}
              {periodos.length > 0 && (
                <div style={styles.successBox}>
                  <h4 style={{ margin: '0 0 16px 0', fontSize: '14px', fontWeight: '600', color: '#2e7d32' }}>
                    📈 Resumo dos Totais ({periodos.filter(p => isMonthFilled(p.perRef)).length} de {periodos.length} períodos preenchidos)
                  </h4>
                  <div style={{ ...styles.summaryGrid, gridTemplateColumns: 'repeat(5, 1fr)' }}>
                    <div style={styles.summaryItem}>
                      <div style={styles.summaryLabel}>Total Base CP Mensal</div>
                      <div style={styles.summaryValue}>{formatCurrency(totals.bcCpMensal)}</div>
                    </div>
                    <div style={styles.summaryItem}>
                      <div style={styles.summaryLabel}>Total INSS Salário</div>
                      <div style={styles.summaryValue}>{formatCurrency(totals.inss)}</div>
                    </div>
                    <div style={styles.summaryItem}>
                      <div style={styles.summaryLabel}>Total Base CP 13º</div>
                      <div style={styles.summaryValue}>{formatCurrency(totals.bcCp13)}</div>
                    </div>
                    <div style={styles.summaryItem}>
                      <div style={styles.summaryLabel}>Total INSS 13º</div>
                      <div style={styles.summaryValue}>{formatCurrency(totals.inss13)}</div>
                    </div>
                    <div style={styles.summaryItem}>
                      <div style={styles.summaryLabel}>Total Base FGTS</div>
                      <div style={styles.summaryValue}>{formatCurrency(totals.bcFgts)}</div>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {/* Mensagem quando não precisa preencher períodos */}
      {!showPeriodos && infoVlr.indReperc && (
        <div style={styles.section}>
          <div style={styles.infoBox}>
            <span style={{ fontSize: '20px' }}>✅</span>
            <div>
              <p style={{ fontSize: '14px', fontWeight: '500', color: '#1565c0', margin: 0 }}>
                Não é necessário preencher bases de cálculo por período
              </p>
              <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                A repercussão selecionada ({infoVlr.indReperc}) não exige detalhamento das bases de cálculo por competência.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
