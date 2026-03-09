import React, { useState, useMemo, useRef, useEffect, useCallback } from 'react';
import cboData from '../../data/cbo_esocial.json';
import { useWizard } from './WizardContext';
import {
  TP_CONTR_OPTIONS,
  IND_CONTR_OPTIONS,
  SIM_NAO_OPTIONS,
  COD_CATEG_OPTIONS,
  NAT_ATIVIDADE_OPTIONS,
  TP_REG_TRAB_OPTIONS,
  TP_REG_PREV_OPTIONS,
  TMP_PARC_OPTIONS,
  TP_CONTR_DURACAO_OPTIONS,
  MTV_DESLIG_OPTIONS,
  MTV_DESLIG_TSV_OPTIONS,
  PENS_ALIM_OPTIONS,
  UND_SAL_FIXO_OPTIONS,
  TP_INSC_OPTIONS,
  requiresMatricula,
  requiresUnicContr,
  requiresMudCategAtiv,
  requiresIndContrSim,
  requiresIndContrNao,
  requiresInfoVinc,
  isIntermitente,
  isTSVE
} from '../../utils/s2500Options';

/**
 * Formata entrada de data como dd/mm/aaaa
 * Aceita apenas números e insere barras automaticamente
 */
const formatDateInput = (value) => {
  // Remove tudo que não é número
  const digits = value.replace(/\D/g, '').slice(0, 8);
  
  // Aplica máscara dd/mm/aaaa
  if (digits.length <= 2) return digits;
  if (digits.length <= 4) return `${digits.slice(0, 2)}/${digits.slice(2)}`;
  return `${digits.slice(0, 2)}/${digits.slice(2, 4)}/${digits.slice(4)}`;
};

/**
 * Converte dd/mm/aaaa para yyyy-mm-dd (formato ISO para envio)
 */
const dateToISO = (dateStr) => {
  if (!dateStr) return '';
  const digits = dateStr.replace(/\D/g, '');
  if (digits.length !== 8) return dateStr; // Retorna como está se incompleto
  const dd = digits.slice(0, 2);
  const mm = digits.slice(2, 4);
  const yyyy = digits.slice(4, 8);
  return `${yyyy}-${mm}-${dd}`;
};

/**
 * Converte yyyy-mm-dd (ISO) para dd/mm/aaaa (exibição)
 */
const isoToDate = (isoStr) => {
  if (!isoStr) return '';
  // Se já está no formato dd/mm/aaaa, retorna
  if (isoStr.includes('/')) return isoStr;
  // Se está no formato ISO yyyy-mm-dd
  const parts = isoStr.split('-');
  if (parts.length === 3) {
    return `${parts[2]}/${parts[1]}/${parts[0]}`;
  }
  return isoStr;
};

/**
 * Componente de input de data com máscara dd/mm/aaaa
 */
const DateInput = ({ value, onChange, style, required, placeholder = 'dd/mm/aaaa', ...props }) => {
  const displayValue = isoToDate(value);
  
  const handleChange = (e) => {
    const formatted = formatDateInput(e.target.value);
    // Converte para ISO quando completo (8 dígitos)
    const digits = formatted.replace(/\D/g, '');
    if (digits.length === 8) {
      onChange(dateToISO(formatted));
    } else {
      // Mantém o formato de exibição enquanto digita
      onChange(formatted);
    }
  };

  return (
    <input
      type="text"
      style={style}
      value={displayValue}
      onChange={handleChange}
      placeholder={placeholder}
      maxLength={10}
      required={required}
      {...props}
    />
  );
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
  // Converte valor API (1234.56) para exibição (1.234,56)
  const getDisplayValue = () => {
    if (!value) return '';
    // Se já está no formato de exibição (tem vírgula), retorna
    if (String(value).includes(',')) return value;
    // Converte de API para exibição
    const cleaned = String(value).replace(/\D/g, '');
    if (cleaned.length === 0) return '';
    return formatCurrencyDisplay(cleaned);
  };

  const handleChange = (e) => {
    const input = e.target.value;
    const cleaned = input.replace(/\D/g, '');
    
    if (cleaned.length === 0) {
      onChange('');
      return;
    }
    
    // Formata para exibição
    const displayValue = formatCurrencyDisplay(cleaned);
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

/**
 * Componente customizado de Autocomplete para CBO
 * Usa HTML nativo para compatibilidade total - mesmo estilo dos selects
 */
function CboAutocomplete({ value, onChange, selectStyle }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [showDropdown, setShowDropdown] = useState(false);
  const [highlightIndex, setHighlightIndex] = useState(-1);
  const wrapperRef = useRef(null);
  const listRef = useRef(null);

  // Buscar o CBO selecionado para exibir no input
  const selectedCbo = useMemo(
    () => cboData.find(c => c.code === value),
    [value]
  );

  // Texto exibido no input
  const displayText = useMemo(() => {
    if (showDropdown) return searchTerm;
    return selectedCbo ? `${selectedCbo.code} - ${selectedCbo.title}` : '';
  }, [showDropdown, searchTerm, selectedCbo]);

  // Filtrar resultados
  const filtered = useMemo(() => {
    const term = searchTerm.toLowerCase().trim();
    if (!term) return cboData.slice(0, 50);
    return cboData.filter(o =>
      o.code.includes(term) || o.title.toLowerCase().includes(term)
    ).slice(0, 50);
  }, [searchTerm]);

  // Fechar ao clicar fora
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setShowDropdown(false);
        setSearchTerm('');
        setHighlightIndex(-1);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Scroll item destacado para visão
  useEffect(() => {
    if (highlightIndex >= 0 && listRef.current) {
      const item = listRef.current.children[highlightIndex];
      if (item) item.scrollIntoView({ block: 'nearest' });
    }
  }, [highlightIndex]);

  const handleFocus = () => {
    setShowDropdown(true);
    setSearchTerm('');
    setHighlightIndex(-1);
  };

  const handleInputChange = (e) => {
    setSearchTerm(e.target.value);
    setShowDropdown(true);
    setHighlightIndex(-1);
  };

  const handleSelect = useCallback((cbo) => {
    onChange(cbo.code);
    setShowDropdown(false);
    setSearchTerm('');
    setHighlightIndex(-1);
  }, [onChange]);

  const handleKeyDown = (e) => {
    if (!showDropdown) return;
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setHighlightIndex(i => Math.min(i + 1, filtered.length - 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setHighlightIndex(i => Math.max(i - 1, 0));
    } else if (e.key === 'Enter' && highlightIndex >= 0) {
      e.preventDefault();
      handleSelect(filtered[highlightIndex]);
    } else if (e.key === 'Escape') {
      setShowDropdown(false);
      setSearchTerm('');
    }
  };

  const handleClear = (e) => {
    e.stopPropagation();
    onChange('');
    setSearchTerm('');
    setShowDropdown(false);
  };

  return (
    <div ref={wrapperRef} style={{ position: 'relative', width: '100%' }}>
      <div style={{ position: 'relative' }}>
        <input
          type="text"
          style={{
            ...selectStyle,
            cursor: 'text',
            textAlign: 'left',
            paddingRight: value ? '32px' : '12px',
          }}
          value={displayText}
          onChange={handleInputChange}
          onFocus={handleFocus}
          onKeyDown={handleKeyDown}
          placeholder="Digite código ou ocupação..."
        />
        {value && !showDropdown && (
          <span
            onClick={handleClear}
            style={{
              position: 'absolute',
              right: '10px',
              top: '50%',
              transform: 'translateY(-50%)',
              cursor: 'pointer',
              color: '#999',
              fontSize: '16px',
              lineHeight: 1,
            }}
            title="Limpar"
          >✕</span>
        )}
      </div>

      {showDropdown && (
        <div
          ref={listRef}
          style={{
            position: 'absolute',
            top: '100%',
            left: 0,
            right: 0,
            maxHeight: '250px',
            overflowY: 'auto',
            backgroundColor: '#fff',
            border: '1px solid #ddd',
            borderTop: 'none',
            borderRadius: '0 0 4px 4px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
            zIndex: 1000,
            textAlign: 'left',
          }}
        >
          {filtered.length === 0 ? (
            <div style={{ padding: '12px', textAlign: 'center', color: '#999', fontSize: '13px' }}>
              Nenhum CBO encontrado
            </div>
          ) : (
            filtered.map((cbo, idx) => (
              <div
                key={cbo.code}
                onClick={() => handleSelect(cbo)}
                onMouseEnter={() => setHighlightIndex(idx)}
                style={{
                  padding: '8px 12px',
                  cursor: 'pointer',
                  fontSize: '14px',
                  color: '#333',
                  textAlign: 'left',
                  backgroundColor: idx === highlightIndex ? '#e3f2fd' : '#fff',
                  borderBottom: '1px solid #f5f5f5',
                }}
              >
                <strong style={{ color: '#1976d2', marginRight: '8px' }}>{cbo.code}</strong>
                <span style={{ color: '#333' }}>{cbo.title}</span>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}

/**
 * Step 5: Informações do Contrato de Trabalho S-2500
 * Implementação COMPLETA conforme XSD evtProcTrab v_S_01_03_00
 */
export default function Step5ContractInfo() {
  const { formData, updateFormData } = useWizard();
  const data = formData.infoContr || {};
  const infoCompl = data.infoCompl || {};
  const infoVinc = infoCompl.infoVinc || {};
  const infoDeslig = infoVinc.infoDeslig || {};
  const duracao = infoVinc.duracao || {};

  // Modal de remuneração
  const [showSalarioModal, setShowSalarioModal] = useState(false);
  const [salarioForm, setSalarioForm] = useState({
    dtRemun: '',
    vrSalFx: '',
    undSalFixo: '5',
    dscSalVar: ''
  });

  // Modal de unicContr (tpContr=9)
  const [showUnicContrModal, setShowUnicContrModal] = useState(false);
  const [unicContrForm, setUnicContrForm] = useState({
    matUnic: '',
    codCateg: '',
    dtInicio: ''
  });

  // Modal de mudCategAtiv (indCateg=S ou indNatAtiv=S)
  const [showMudCategModal, setShowMudCategModal] = useState(false);
  const [mudCategForm, setMudCategForm] = useState({
    codCateg: '',
    natAtividade: '',
    dtMudCategAtiv: ''
  });

  // Modal de observações (observacoes[])
  const [showObservacaoModal, setShowObservacaoModal] = useState(false);
  const [observacaoForm, setObservacaoForm] = useState('');

  // Seção de sucessão de vínculos (sucessaoVinc)
  const [showSucessaoVinc, setShowSucessaoVinc] = useState(false);

  // Lista de remunerações
  const remuneracoes = infoCompl.remuneracao || [];
  
  // Lista de unicContr (tpContr=9)
  const unicContrs = data.unicContr || [];
  
  // Lista de mudCategAtiv
  const mudCategAtivs = data.mudCategAtiv || [];

  // Lista de observações
  const observacoes = infoVinc.observacoes || [];

  // Dados de sucessão de vínculos
  const sucessaoVinc = infoVinc.sucessaoVinc || null;

  // Handlers
  const handleChange = (field, value) => {
    updateFormData('infoContr', { ...data, [field]: value });
  };

  const handleInfoComplChange = (field, value) => {
    updateFormData('infoContr', {
      ...data,
      infoCompl: { ...infoCompl, [field]: value }
    });
  };

  const handleInfoVincChange = (field, value) => {
    updateFormData('infoContr', {
      ...data,
      infoCompl: {
        ...infoCompl,
        infoVinc: { ...infoVinc, [field]: value }
      }
    });
  };

  const handleDuracaoChange = (field, value) => {
    updateFormData('infoContr', {
      ...data,
      infoCompl: {
        ...infoCompl,
        infoVinc: {
          ...infoVinc,
          duracao: { ...duracao, [field]: value }
        }
      }
    });
  };

  const handleInfoDesligChange = (field, value) => {
    updateFormData('infoContr', {
      ...data,
      infoCompl: {
        ...infoCompl,
        infoVinc: {
          ...infoVinc,
          infoDeslig: { ...infoDeslig, [field]: value }
        }
      }
    });
  };

  // Adicionar remuneração
  const addRemuneracao = () => {
    const newRemun = [...remuneracoes, { ...salarioForm, id: Date.now() }];
    handleInfoComplChange('remuneracao', newRemun);
    setSalarioForm({ dtRemun: '', vrSalFx: '', undSalFixo: '5', dscSalVar: '' });
    setShowSalarioModal(false);
  };

  // Remover remuneração
  const removeRemuneracao = (id) => {
    handleInfoComplChange('remuneracao', remuneracoes.filter(r => r.id !== id));
  };

  // Adicionar unicContr (tpContr=9)
  const addUnicContr = () => {
    const newUnic = [...unicContrs, { ...unicContrForm, id: Date.now() }];
    updateFormData('infoContr', { ...data, unicContr: newUnic });
    setUnicContrForm({ matUnic: '', codCateg: '', dtInicio: '' });
    setShowUnicContrModal(false);
  };

  // Remover unicContr
  const removeUnicContr = (id) => {
    updateFormData('infoContr', { ...data, unicContr: unicContrs.filter(u => u.id !== id) });
  };

  // Adicionar mudCategAtiv
  const addMudCategAtiv = () => {
    const newMud = [...mudCategAtivs, { ...mudCategForm, id: Date.now() }];
    updateFormData('infoContr', { ...data, mudCategAtiv: newMud });
    setMudCategForm({ codCateg: '', natAtividade: '', dtMudCategAtiv: '' });
    setShowMudCategModal(false);
  };

  // Remover mudCategAtiv
  const removeMudCategAtiv = (id) => {
    updateFormData('infoContr', { ...data, mudCategAtiv: mudCategAtivs.filter(m => m.id !== id) });
  };

  // Adicionar observação
  const addObservacao = () => {
    if (!observacaoForm.trim()) return;
    const newObs = [...observacoes, { observacao: observacaoForm.trim(), id: Date.now() }];
    updateFormData('infoContr', {
      ...data,
      infoCompl: {
        ...infoCompl,
        infoVinc: { ...infoVinc, observacoes: newObs }
      }
    });
    setObservacaoForm('');
    setShowObservacaoModal(false);
  };

  // Remover observação
  const removeObservacao = (id) => {
    const newObs = observacoes.filter(o => o.id !== id);
    updateFormData('infoContr', {
      ...data,
      infoCompl: {
        ...infoCompl,
        infoVinc: { ...infoVinc, observacoes: newObs }
      }
    });
  };

  // Atualizar sucessão de vínculos
  const handleSucessaoVincChange = (field, value) => {
    updateFormData('infoContr', {
      ...data,
      infoCompl: {
        ...infoCompl,
        infoVinc: {
          ...infoVinc,
          sucessaoVinc: { ...(infoVinc.sucessaoVinc || {}), [field]: value }
        }
      }
    });
  };

  // Limpar sucessão de vínculos
  const clearSucessaoVinc = () => {
    updateFormData('infoContr', {
      ...data,
      infoCompl: {
        ...infoCompl,
        infoVinc: { ...infoVinc, sucessaoVinc: null }
      }
    });
    setShowSucessaoVinc(false);
  };

  // Verificações condicionais
  const showInfoCompl = useMemo(() => data.indContr === 'N', [data.indContr]);
  const showMatricula = useMemo(() => requiresMatricula(data.tpContr, data.indContr), [data.tpContr, data.indContr]);
  const showDesligamento = useMemo(() => data.indMotDeslig === 'S' || ['3', '4', '7'].includes(data.tpContr), [data.indMotDeslig, data.tpContr]);
  const showUnicContr = useMemo(() => requiresUnicContr(data.tpContr), [data.tpContr]);
  const showMudCategAtiv = useMemo(() => requiresMudCategAtiv(data.indCateg, data.indNatAtiv), [data.indCateg, data.indNatAtiv]);
  const showTSVE = useMemo(() => data.tpContr === '6', [data.tpContr]);
  const showInfoVinc = useMemo(() => requiresInfoVinc(data.tpContr), [data.tpContr]);
  
  // Alertas de consistência
  const needsIndContrSim = useMemo(() => requiresIndContrSim(data.tpContr), [data.tpContr]);
  const needsIndContrNao = useMemo(() => requiresIndContrNao(data.tpContr), [data.tpContr]);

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
    select: {
      padding: '12px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px',
      backgroundColor: '#fff',
      cursor: 'pointer',
      width: '100%',
      boxSizing: 'border-box'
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
    addButton: {
      padding: '12px 20px',
      backgroundColor: '#1976d2',
      color: '#fff',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '500',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    removeButton: {
      padding: '6px 12px',
      backgroundColor: '#f44336',
      color: '#fff',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '12px'
    },
    table: {
      width: '100%',
      borderCollapse: 'collapse',
      marginTop: '16px'
    },
    th: {
      padding: '12px',
      backgroundColor: '#f5f5f5',
      borderBottom: '2px solid #ddd',
      textAlign: 'left',
      fontSize: '13px',
      fontWeight: '600'
    },
    td: {
      padding: '12px',
      borderBottom: '1px solid #eee',
      fontSize: '14px'
    },
    modal: {
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      backgroundColor: 'rgba(0,0,0,0.5)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000
    },
    modalContent: {
      backgroundColor: '#fff',
      borderRadius: '8px',
      padding: '24px',
      width: '500px',
      maxWidth: '90%'
    },
    modalTitle: {
      fontSize: '18px',
      fontWeight: '600',
      marginBottom: '20px',
      color: '#333'
    },
    modalButtons: {
      display: 'flex',
      gap: '12px',
      justifyContent: 'flex-end',
      marginTop: '24px'
    },
    cancelButton: {
      padding: '10px 20px',
      backgroundColor: '#f5f5f5',
      border: '1px solid #ddd',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '14px'
    },
    conditionalSection: {
      backgroundColor: '#fafafa',
      borderRadius: '8px',
      padding: '20px',
      marginTop: '20px',
      border: '1px dashed #ccc'
    }
  };

  return (
    <div>
      {/* SEÇÃO 1: TIPO DE CONTRATO */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>
          📄 Tipo de Contrato
        </h3>

        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Tipo de Contrato <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.tpContr || ''}
              onChange={(e) => handleChange('tpContr', e.target.value)}
              required
            >
              <option value="">Selecione...</option>
              {TP_CONTR_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.value} - {opt.label}</option>
              ))}
            </select>
            <span style={styles.hint}>
              Define o tipo de contrato do trabalhador no processo
            </span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Contrato no eSocial? <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.indContr || ''}
              onChange={(e) => handleChange('indContr', e.target.value)}
              required
            >
              <option value="">Selecione...</option>
              {IND_CONTR_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
            <span style={styles.hint}>
              Se [N], será necessário preencher infoCompl
            </span>
          </div>
        </div>

        {data.indContr === 'N' && (
          <div style={styles.warningBox}>
            <span style={{ fontSize: '20px' }}>⚠️</span>
            <div>
              <p style={{ fontSize: '14px', fontWeight: '500', color: '#e65100', margin: 0 }}>
                Contrato NÃO cadastrado no eSocial
              </p>
              <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                Você precisará informar todos os dados complementares do vínculo (CBO, regime, remuneração, etc.)
              </p>
            </div>
          </div>
        )}

        {/* Alerta de consistência: tpContr 1,2,3,4 requer indContr=S */}
        {needsIndContrSim && data.indContr === 'N' && (
          <div style={{
            backgroundColor: '#ffebee',
            borderRadius: '8px',
            padding: '16px',
            marginBottom: '20px',
            border: '1px solid #ef9a9a'
          }}>
            <span style={{ fontSize: '14px', color: '#c62828' }}>
              ❌ <strong>Inconsistência:</strong> O tipo de contrato {data.tpContr} (vínculo formalizado) requer que o contrato esteja cadastrado no eSocial (indContr = S).
            </span>
          </div>
        )}

        {/* Alerta de consistência: tpContr 8 requer indContr=N */}
        {needsIndContrNao && data.indContr === 'S' && (
          <div style={{
            backgroundColor: '#ffebee',
            borderRadius: '8px',
            padding: '16px',
            marginBottom: '20px',
            border: '1px solid #ef9a9a'
          }}>
            <span style={{ fontSize: '14px', color: '#c62828' }}>
              ❌ <strong>Inconsistência:</strong> O tipo de contrato 8 (responsabilidade indireta) requer que o contrato NÃO esteja cadastrado no eSocial (indContr = N).
            </span>
          </div>
        )}
      </div>

      {/* SEÇÃO 2: DADOS BÁSICOS DO VÍNCULO */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>
          📋 Dados do Vínculo
        </h3>

        <div style={styles.grid3}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Categoria do Trabalhador <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.codCateg || ''}
              onChange={(e) => handleChange('codCateg', e.target.value)}
              required
            >
              <option value="">Selecione...</option>
              {COD_CATEG_OPTIONS.map(cat => (
                <option key={cat.value} value={cat.value}>{cat.label}</option>
              ))}
            </select>
          </div>

          {/* dtAdmOrig - Obrigatório para tpContr 2 ou 4 */}
          {['2', '4'].includes(data.tpContr) && (
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Data de Admissão Original <span style={styles.required}>*</span>
              </label>
              <DateInput
                style={styles.input}
                value={data.dtAdmOrig || ''}
                onChange={(val) => handleChange('dtAdmOrig', val)}
                required
              />
              <span style={styles.hint}>Data de admissão ANTES da alteração judicial</span>
            </div>
          )}

          {/* dtAdmOrig opcional para outros tpContr */}
          {!['2', '4'].includes(data.tpContr) && (
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Data de Admissão Original
              </label>
              <DateInput
                style={styles.input}
                value={data.dtAdmOrig || ''}
                onChange={(val) => handleChange('dtAdmOrig', val)}
              />
              <span style={styles.hint}>Data de admissão original no empregador</span>
            </div>
          )}

          {showMatricula && (
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Matrícula {['1','2','3','4','7'].includes(data.tpContr) && <span style={styles.required}>*</span>}
              </label>
              <input
                type="text"
                style={styles.input}
                value={data.matricula || ''}
                onChange={(e) => handleChange('matricula', e.target.value)}
                placeholder="Matrícula do trabalhador"
                maxLength={30}
              />
            </div>
          )}
        </div>

        <div style={{ ...styles.grid, marginTop: '20px' }}>
          {/* dtInicio - Obrigatório e EXCLUSIVO se: (tpContr=6 E indContr=N) OU matrícula não preenchida */}
          {/* Ocultar para tpContr=7 (vínculo anterior ao eSocial) */}
          {data.tpContr !== '7' && ((data.tpContr === '6' && data.indContr === 'N') || !data.matricula) && (
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Data de Início TSVE {(data.tpContr === '6' && data.indContr === 'N') && <span style={styles.required}>*</span>}
            </label>
            <DateInput
              style={styles.input}
              value={data.dtInicio || ''}
              onChange={(val) => handleChange('dtInicio', val)}
              required={data.tpContr === '6' && data.indContr === 'N'}
            />
            <span style={styles.hint}>Data de início do Trabalhador Sem Vínculo de Emprego (TSVE)</span>
          </div>
          )}
        </div>
      </div>

      {/* SEÇÃO 3: INDICADORES */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>
          🔄 Indicadores
        </h3>

        <div style={styles.grid3}>
          {/* indReint - Obrigatório e exclusivo se: tpContr ≠ 6 E indContr = S */}
          {data.tpContr !== '6' && data.indContr === 'S' && (
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Reintegração? <span style={styles.required}>*</span>
              </label>
              <select
                style={styles.select}
                value={data.indReint || ''}
                onChange={(e) => handleChange('indReint', e.target.value)}
                required
              >
                <option value="">Selecione...</option>
                {SIM_NAO_OPTIONS.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
              <span style={styles.hint}>Houve reintegração determinada judicialmente? (Obrigatório para vínculo existente)</span>
            </div>
          )}

          <div style={styles.formGroup}>
            <label style={styles.label}>Mudança de Categoria?</label>
            <select
              style={styles.select}
              value={data.indCateg || ''}
              onChange={(e) => handleChange('indCateg', e.target.value)}
            >
              <option value="">Selecione...</option>
              {SIM_NAO_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
            <span style={styles.hint}>Houve reconhecimento de mudança de categoria?</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Mudança Natureza Atividade?</label>
            <select
              style={styles.select}
              value={data.indNatAtiv || ''}
              onChange={(e) => handleChange('indNatAtiv', e.target.value)}
            >
              <option value="">Selecione...</option>
              {SIM_NAO_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
            <span style={styles.hint}>Houve reconhecimento de mudança de natureza?</span>
          </div>
        </div>

        <div style={{ ...styles.grid, marginTop: '20px' }}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Alteração no Motivo de Desligamento? <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.indMotDeslig || ''}
              onChange={(e) => handleChange('indMotDeslig', e.target.value)}
            >
              <option value="">Selecione...</option>
              {SIM_NAO_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
            <span style={styles.hint}>Houve inclusão/alteração do desligamento?</span>
          </div>
        </div>
      </div>

      {/* SEÇÃO 3.1: UNICIDADE CONTRATUAL (tpContr = 9) */}
      {showUnicContr && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            🔗 Unicidade Contratual (unicContr) <span style={styles.required}>*</span>
          </h3>
          
          <div style={styles.warningBox}>
            <span style={{ fontSize: '20px' }}>⚠️</span>
            <div>
              <p style={{ fontSize: '14px', fontWeight: '500', color: '#e65100', margin: 0 }}>
                Unicidade Contratual Selecionada (tpContr=9)
              </p>
              <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                Informe os contratos que serão unificados. É necessário pelo menos 1 registro.
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '16px' }}>
            <button
              type="button"
              style={styles.addButton}
              onClick={() => setShowUnicContrModal(true)}
            >
              + Adicionar Contrato Unificado
            </button>
          </div>

          {unicContrs.length > 0 ? (
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Matrícula</th>
                  <th style={styles.th}>Categoria</th>
                  <th style={styles.th}>Data Início</th>
                  <th style={styles.th}>Ações</th>
                </tr>
              </thead>
              <tbody>
                {unicContrs.map((unic) => (
                  <tr key={unic.id}>
                    <td style={styles.td}>{unic.matUnic}</td>
                    <td style={styles.td}>{COD_CATEG_OPTIONS.find(c => c.value === unic.codCateg)?.label || unic.codCateg}</td>
                    <td style={styles.td}>{unic.dtInicio}</td>
                    <td style={styles.td}>
                      <button
                        type="button"
                        style={styles.removeButton}
                        onClick={() => removeUnicContr(unic.id)}
                      >
                        Remover
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p style={{ color: '#d32f2f', fontSize: '13px', fontStyle: 'italic' }}>
              ⚠️ Nenhum contrato informado. Adicione pelo menos 1 contrato para unicidade.
            </p>
          )}
        </div>
      )}

      {/* SEÇÃO 3.2: MUDANÇA CATEGORIA/ATIVIDADE (indCateg=S ou indNatAtiv=S) */}
      {showMudCategAtiv && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            📋 Mudança de Categoria/Atividade (mudCategAtiv) <span style={styles.required}>*</span>
          </h3>
          
          <div style={styles.infoBox}>
            <span style={{ fontSize: '20px' }}>ℹ️</span>
            <div>
              <p style={{ fontSize: '14px', fontWeight: '500', color: '#1565c0', margin: 0 }}>
                Reconhecimento de Mudança de Categoria ou Natureza da Atividade
              </p>
              <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                Informe as alterações reconhecidas. É necessário pelo menos 1 registro.
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '16px' }}>
            <button
              type="button"
              style={styles.addButton}
              onClick={() => setShowMudCategModal(true)}
            >
              + Adicionar Mudança
            </button>
          </div>

          {mudCategAtivs.length > 0 ? (
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Categoria</th>
                  <th style={styles.th}>Natureza Atividade</th>
                  <th style={styles.th}>Data Mudança</th>
                  <th style={styles.th}>Ações</th>
                </tr>
              </thead>
              <tbody>
                {mudCategAtivs.map((mud) => (
                  <tr key={mud.id}>
                    <td style={styles.td}>{COD_CATEG_OPTIONS.find(c => c.value === mud.codCateg)?.label || mud.codCateg}</td>
                    <td style={styles.td}>{NAT_ATIVIDADE_OPTIONS.find(n => n.value === mud.natAtividade)?.label || mud.natAtividade}</td>
                    <td style={styles.td}>{mud.dtMudCategAtiv}</td>
                    <td style={styles.td}>
                      <button
                        type="button"
                        style={styles.removeButton}
                        onClick={() => removeMudCategAtiv(mud.id)}
                      >
                        Remover
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p style={{ color: '#d32f2f', fontSize: '13px', fontStyle: 'italic' }}>
              ⚠️ Nenhuma mudança informada. Adicione pelo menos 1 registro.
            </p>
          )}
        </div>
      )}

      {/* SEÇÃO 4: INFORMAÇÕES COMPLEMENTARES (se indContr = N) */}
      {showInfoCompl && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            📝 Informações Complementares
          </h3>
          
          <div style={styles.infoBox}>
            <span style={{ fontSize: '20px' }}>ℹ️</span>
            <div>
              <p style={{ fontSize: '14px', fontWeight: '500', color: '#1565c0', margin: 0 }}>
                Grupo obrigatório quando contrato NÃO está no eSocial
              </p>
              <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                Preencha os dados do vínculo que seriam informados via S-2200/S-2300
              </p>
            </div>
          </div>

          <div style={styles.grid}>
            <div style={styles.formGroup}>
              <label style={styles.label}>
                CBO <span style={styles.required}>*</span>
              </label>
              <CboAutocomplete
                value={infoCompl.codCBO || ''}
                onChange={(code) => handleInfoComplChange('codCBO', code)}
                selectStyle={styles.select}
              />
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                Natureza da Atividade <span style={styles.required}>*</span>
              </label>
              <select
                style={styles.select}
                value={infoCompl.natAtividade || ''}
                onChange={(e) => handleInfoComplChange('natAtividade', e.target.value)}
              >
                <option value="">Selecione...</option>
                {NAT_ATIVIDADE_OPTIONS.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          </div>
        </div>
      )}

      {/* SEÇÃO 4B: INFORMAÇÕES DO VÍNCULO (se tpContr ≠ 6) */}
      {showInfoVinc && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            📋 Informações do Vínculo
          </h3>

          {/* Regime Trabalhista e Previdenciário */}
          <div style={{ ...styles.grid, marginTop: '0px' }}>
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Regime Trabalhista <span style={styles.required}>*</span>
              </label>
              <select
                style={styles.select}
                value={infoVinc.tpRegTrab || ''}
                onChange={(e) => handleInfoVincChange('tpRegTrab', e.target.value)}
              >
                <option value="">Selecione...</option>
                {TP_REG_TRAB_OPTIONS.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                Regime Previdenciário <span style={styles.required}>*</span>
              </label>
              <select
                style={styles.select}
                value={infoVinc.tpRegPrev || ''}
                onChange={(e) => handleInfoVincChange('tpRegPrev', e.target.value)}
              >
                <option value="">Selecione...</option>
                {TP_REG_PREV_OPTIONS.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Data Admissão e Tempo Parcial */}
          <div style={{ ...styles.grid, marginTop: '20px' }}>
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Data de Admissão <span style={styles.required}>*</span>
              </label>
              <DateInput
                style={styles.input}
                value={infoVinc.dtAdm || ''}
                onChange={(val) => handleInfoVincChange('dtAdm', val)}
              />
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                Contrato em Tempo Parcial <span style={styles.required}>*</span>
              </label>
              <select
                style={styles.select}
                value={infoVinc.tmpParc || ''}
                onChange={(e) => handleInfoVincChange('tmpParc', e.target.value)}
              >
                <option value="">Selecione...</option>
                {TMP_PARC_OPTIONS.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Duração do Contrato */}
          <div style={styles.conditionalSection}>
            <h4 style={{ margin: '0 0 16px 0', fontSize: '14px', color: '#555' }}>
              Duração do Contrato
            </h4>
            <div style={styles.grid3}>
              <div style={styles.formGroup}>
                <label style={styles.label}>Tipo de Duração</label>
                <select
                  style={styles.select}
                  value={duracao.tpContr || ''}
                  onChange={(e) => handleDuracaoChange('tpContr', e.target.value)}
                >
                  <option value="">Selecione...</option>
                  {TP_CONTR_DURACAO_OPTIONS.map(opt => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                  ))}
                </select>
              </div>

              {duracao.tpContr === '2' && (
                <div style={styles.formGroup}>
                  <label style={styles.label}>Data Término</label>
                  <DateInput
                    style={styles.input}
                    value={duracao.dtTerm || ''}
                    onChange={(val) => handleDuracaoChange('dtTerm', val)}
                  />
                </div>
              )}

              {duracao.tpContr === '2' && (
                <div style={styles.formGroup}>
                  <label style={styles.label}>Cláusula Assecuratória?</label>
                  <select
                    style={styles.select}
                    value={duracao.clauAssec || ''}
                    onChange={(e) => handleDuracaoChange('clauAssec', e.target.value)}
                  >
                    <option value="">Selecione...</option>
                    {SIM_NAO_OPTIONS.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              )}

              {/* objDet - Objeto Determinante (quando tpContr=3 - prazo determinado por fato) */}
              {duracao.tpContr === '3' && (
                <div style={{ ...styles.formGroup, gridColumn: 'span 2' }}>
                  <label style={styles.label}>
                    Objeto/Fato Determinante <span style={styles.required}>*</span>
                  </label>
                  <input
                    type="text"
                    style={styles.input}
                    value={duracao.objDet || ''}
                    onChange={(e) => handleDuracaoChange('objDet', e.target.value.slice(0, 255))}
                    placeholder="Descrição do objeto ou fato que determina o término do contrato"
                    maxLength={255}
                    required
                  />
                  <span style={styles.hint}>
                    Descreva o fato ou objeto que determina o fim do contrato. Ex: "Término da obra X", "Conclusão do projeto Y"
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Remunerações */}
          <div style={{ ...styles.conditionalSection, marginTop: '20px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <h4 style={{ margin: 0, fontSize: '14px', color: '#555' }}>
                💰 Remunerações/Reajustes Salariais
              </h4>
              <button
                type="button"
                style={styles.addButton}
                onClick={() => setShowSalarioModal(true)}
              >
                + Adicionar Salário
              </button>
            </div>

            {remuneracoes.length > 0 ? (
              <table style={styles.table}>
                <thead>
                  <tr>
                    <th style={styles.th}>Data</th>
                    <th style={styles.th}>Valor Fixo</th>
                    <th style={styles.th}>Unidade</th>
                    <th style={styles.th}>Parte Variável</th>
                    <th style={styles.th}>Ações</th>
                  </tr>
                </thead>
                <tbody>
                  {remuneracoes.map((rem) => (
                    <tr key={rem.id}>
                      <td style={styles.td}>{rem.dtRemun ? rem.dtRemun.split('-').reverse().join('/') : '-'}</td>
                      <td style={styles.td}>R$ {rem.vrSalFx || '0.00'}</td>
                      <td style={styles.td}>
                        {UND_SAL_FIXO_OPTIONS.find(o => o.value === rem.undSalFixo)?.label || rem.undSalFixo}
                      </td>
                      <td style={styles.td}>{rem.dscSalVar || '-'}</td>
                      <td style={styles.td}>
                        <button
                          type="button"
                          style={styles.removeButton}
                          onClick={() => removeRemuneracao(rem.id)}
                        >
                          Remover
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <p style={{ color: '#888', fontSize: '13px', fontStyle: 'italic' }}>
                Nenhuma remuneração informada. Clique em "Adicionar Salário" para incluir.
              </p>
            )}
          </div>
        </div>
      )}

      {/* SEÇÃO 5: INFORMAÇÕES DO DESLIGAMENTO (se indMotDeslig = S) */}
      {showDesligamento && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            📤 Informações do Desligamento
          </h3>

          <div style={styles.grid}>
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Data de Desligamento <span style={styles.required}>*</span>
              </label>
              <DateInput
                style={styles.input}
                value={infoDeslig.dtDeslig || ''}
                onChange={(val) => handleInfoDesligChange('dtDeslig', val)}
              />
            </div>

            {/* mtvDeslig para categorias normais (101-309) */}
            {!showTSVE && (
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Motivo do Desligamento <span style={styles.required}>*</span>
                </label>
                <select
                  style={styles.select}
                  value={infoDeslig.mtvDeslig || ''}
                  onChange={(e) => handleInfoDesligChange('mtvDeslig', e.target.value)}
                >
                  <option value="">Selecione...</option>
                  {MTV_DESLIG_OPTIONS.map(opt => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                  ))}
                </select>
                <span style={styles.hint}>Tabela 19 - Motivos de desligamento CLT/Estatutário</span>
              </div>
            )}

            {/* mtvDesligTSV para categorias TSVE (7XX, 9XX) */}
            {showTSVE && (
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Motivo do Término TSVE <span style={styles.required}>*</span>
                </label>
                <select
                  style={styles.select}
                  value={infoDeslig.mtvDesligTSV || ''}
                  onChange={(e) => handleInfoDesligChange('mtvDesligTSV', e.target.value)}
                >
                  <option value="">Selecione...</option>
                  {MTV_DESLIG_TSV_OPTIONS.map(opt => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                  ))}
                </select>
                <span style={styles.hint}>Tabela 25 - Motivos de término para TSVE (Diretor, Estagiário, Bolsista, etc.)</span>
              </div>
            )}
          </div>

          <div style={{ ...styles.grid, marginTop: '20px' }}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Data Projetada Término API</label>
              <DateInput
                style={styles.input}
                value={infoDeslig.dtProjFimAPI || ''}
                onChange={(val) => handleInfoDesligChange('dtProjFimAPI', val)}
              />
              <span style={styles.hint}>Data projetada para término do aviso prévio indenizado</span>
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                Pensão Alimentícia <span style={styles.required}>*</span>
              </label>
              <select
                style={styles.select}
                value={infoDeslig.pensAlim || ''}
                onChange={(e) => handleInfoDesligChange('pensAlim', e.target.value)}
              >
                <option value="">Selecione...</option>
                {PENS_ALIM_OPTIONS.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Valores de pensão alimentícia */}
          {['1', '3'].includes(infoDeslig.pensAlim) && (
            <div style={{ ...styles.grid, marginTop: '20px' }}>
              <div style={styles.formGroup}>
                <label style={styles.label}>Percentual de Pensão (%)</label>
                <input
                  type="number"
                  style={styles.input}
                  value={infoDeslig.percAliment || ''}
                  onChange={(e) => handleInfoDesligChange('percAliment', e.target.value)}
                  min="0"
                  max="100"
                  step="0.01"
                  placeholder="Ex: 30.00"
                />
              </div>
            </div>
          )}

          {['2', '3'].includes(infoDeslig.pensAlim) && (
            <div style={{ ...styles.grid, marginTop: '20px' }}>
              <div style={styles.formGroup}>
                <label style={styles.label}>Valor de Pensão (R$)</label>
                <CurrencyInput
                  style={styles.input}
                  value={infoDeslig.vrAlim || ''}
                  onChange={(val) => handleInfoDesligChange('vrAlim', val)}
                  placeholder="0,00"
                />
              </div>
            </div>
          )}
        </div>
      )}

      {/* SEÇÃO 6: OBSERVAÇÕES DO VÍNCULO (observacoes[]) - Opcional, até 99 */}
      {showInfoVinc && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            📝 Observações do Vínculo (observacoes)
            <span style={{ fontSize: '12px', fontWeight: 'normal', color: '#666', marginLeft: '10px' }}>
              (Opcional - até 99)
            </span>
          </h3>
          
          <div style={styles.infoBox}>
            <span style={{ fontSize: '20px' }}>ℹ️</span>
            <div>
              <p style={{ fontSize: '14px', fontWeight: '500', color: '#1565c0', margin: 0 }}>
                Observações adicionais sobre o vínculo
              </p>
              <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                Inclua informações relevantes que complementem os dados do contrato. Cada observação pode ter até 255 caracteres.
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '16px' }}>
            <button
              type="button"
              style={styles.addButton}
              onClick={() => setShowObservacaoModal(true)}
              disabled={observacoes.length >= 99}
            >
              + Adicionar Observação
            </button>
          </div>

          {observacoes.length > 0 ? (
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>#</th>
                  <th style={styles.th}>Observação</th>
                  <th style={styles.th}>Ações</th>
                </tr>
              </thead>
              <tbody>
                {observacoes.map((obs, idx) => (
                  <tr key={obs.id}>
                    <td style={styles.td}>{idx + 1}</td>
                    <td style={styles.td}>{obs.observacao}</td>
                    <td style={styles.td}>
                      <button
                        type="button"
                        style={styles.removeButton}
                        onClick={() => removeObservacao(obs.id)}
                      >
                        Remover
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p style={{ color: '#888', fontSize: '13px', fontStyle: 'italic' }}>
              Nenhuma observação adicionada. Clique em "Adicionar Observação" se necessário.
            </p>
          )}
        </div>
      )}

      {/* SEÇÃO 7: SUCESSÃO DE VÍNCULOS (sucessaoVinc) - Opcional */}
      {showInfoVinc && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            🔄 Sucessão de Vínculos (sucessaoVinc)
            <span style={{ fontSize: '12px', fontWeight: 'normal', color: '#666', marginLeft: '10px' }}>
              (Opcional)
            </span>
          </h3>
          
          <div style={styles.infoBox}>
            <span style={{ fontSize: '20px' }}>ℹ️</span>
            <div>
              <p style={{ fontSize: '14px', fontWeight: '500', color: '#1565c0', margin: 0 }}>
                Dados de sucessão de empregadores
              </p>
              <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                Preencha caso tenha havido transferência do trabalhador de outro empregador (fusão, incorporação, cisão, etc.).
              </p>
            </div>
          </div>

          {!showSucessaoVinc && !sucessaoVinc && (
            <button
              type="button"
              style={styles.addButton}
              onClick={() => setShowSucessaoVinc(true)}
            >
              + Informar Sucessão de Vínculos
            </button>
          )}

          {(showSucessaoVinc || sucessaoVinc) && (
            <div style={styles.conditionalSection}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                <h4 style={{ margin: 0, fontSize: '14px', color: '#555' }}>
                  Dados do Empregador Anterior
                </h4>
                <button
                  type="button"
                  style={styles.removeButton}
                  onClick={clearSucessaoVinc}
                >
                  Remover Sucessão
                </button>
              </div>

              <div style={styles.grid}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Tipo de Inscrição <span style={styles.required}>*</span>
                  </label>
                  <select
                    style={styles.select}
                    value={sucessaoVinc?.tpInsc || ''}
                    onChange={(e) => handleSucessaoVincChange('tpInsc', e.target.value)}
                  >
                    <option value="">Selecione...</option>
                    {TP_INSC_OPTIONS.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.value} - {opt.label}</option>
                    ))}
                  </select>
                </div>

                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Número de Inscrição <span style={styles.required}>*</span>
                  </label>
                  <input
                    type="text"
                    style={styles.input}
                    value={sucessaoVinc?.nrInsc || ''}
                    onChange={(e) => handleSucessaoVincChange('nrInsc', e.target.value.replace(/\D/g, ''))}
                    placeholder="CNPJ ou CPF"
                    maxLength={14}
                  />
                </div>

                <div style={styles.formGroup}>
                  <label style={styles.label}>Matrícula Anterior</label>
                  <input
                    type="text"
                    style={styles.input}
                    value={sucessaoVinc?.matricAnt || ''}
                    onChange={(e) => handleSucessaoVincChange('matricAnt', e.target.value)}
                    placeholder="Matrícula no empregador anterior"
                    maxLength={30}
                  />
                </div>

                <div style={styles.formGroup}>
                  <label style={styles.label}>
                    Data de Admissão Original <span style={styles.required}>*</span>
                  </label>
                  <DateInput
                    style={styles.input}
                    value={sucessaoVinc?.dtAdm || ''}
                    onChange={(val) => handleSucessaoVincChange('dtAdm', val)}
                  />
                  <span style={styles.hint}>Data de admissão no empregador anterior</span>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* SEÇÃO 8: INFORMAÇÕES DE TÉRMINO TSVE (infoTerm) - Só para tpContr=6 */}
      {data.tpContr === '6' && showInfoCompl && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            📋 Término do TSVE (infoTerm)
            <span style={{ fontSize: '12px', fontWeight: 'normal', color: '#666', marginLeft: '10px' }}>
              (Opcional - para encerramento de Trabalhador Sem Vínculo)
            </span>
          </h3>
          
          <div style={styles.infoBox}>
            <span style={{ fontSize: '20px' }}>ℹ️</span>
            <div>
              <p style={{ fontSize: '14px', fontWeight: '500', color: '#1565c0', margin: 0 }}>
                Informações de término para TSVE (categoria {data.codCateg})
              </p>
              <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
                Preencha se o contrato TSVE (Diretor, Estagiário, Bolsista, etc.) foi encerrado.
              </p>
            </div>
          </div>

          <div style={styles.grid}>
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Data de Término <span style={styles.required}>*</span>
              </label>
              <DateInput
                style={styles.input}
                value={infoCompl.infoTerm?.dtTerm || ''}
                onChange={(val) => handleInfoComplChange('infoTerm', { 
                  ...infoCompl.infoTerm, 
                  dtTerm: val 
                })}
              />
              <span style={styles.hint}>Data do término do TSVE</span>
            </div>

            {/* mtvDesligTSV - Obrigatório e exclusivo para codCateg = 721 (Diretor não empregado) */}
            {data.codCateg === '721' && (
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Motivo do Término <span style={styles.required}>*</span>
                </label>
                <select
                  style={styles.select}
                  value={infoCompl.infoTerm?.mtvDesligTSV || ''}
                  onChange={(e) => handleInfoComplChange('infoTerm', { 
                    ...infoCompl.infoTerm, 
                    mtvDesligTSV: e.target.value 
                  })}
                  required
                >
                  <option value="">Selecione...</option>
                  {MTV_DESLIG_TSV_OPTIONS.map(opt => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                  ))}
                </select>
                <span style={styles.hint}>Tabela 25 - Obrigatório para Diretor não empregado (721)</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ALERTA INTERMITENTE */}
      {isIntermitente(data.codCateg) && (
        <div style={styles.warningBox}>
          <span style={{ fontSize: '20px' }}>⚠️</span>
          <div>
            <p style={{ fontSize: '14px', fontWeight: '500', color: '#e65100', margin: 0 }}>
              Contrato Intermitente Selecionado
            </p>
            <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
              Você precisará informar os dias trabalhados (infoInterm) no Step 6 - Bases/Tributos.
            </p>
          </div>
        </div>
      )}

      {/* MODAL DE REMUNERAÇÃO */}
      {showSalarioModal && (
        <div style={styles.modal}>
          <div style={styles.modalContent}>
            <h4 style={styles.modalTitle}>💰 Adicionar Salário/Reajuste</h4>
            
            <div style={styles.grid}>
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Data <span style={styles.required}>*</span>
                </label>
                <DateInput
                  style={styles.input}
                  value={salarioForm.dtRemun}
                  onChange={(val) => setSalarioForm({ ...salarioForm, dtRemun: val })}
                />
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Valor Fixo (R$) <span style={styles.required}>*</span>
                </label>
                <CurrencyInput
                  style={styles.input}
                  value={salarioForm.vrSalFx}
                  onChange={(val) => setSalarioForm({ ...salarioForm, vrSalFx: val })}
                  placeholder="0,00"
                />
              </div>
            </div>

            <div style={{ marginTop: '16px' }}>
              <div style={styles.formGroup}>
                <label style={styles.label}>Unidade do Salário Fixo</label>
                <select
                  style={styles.select}
                  value={salarioForm.undSalFixo}
                  onChange={(e) => setSalarioForm({ ...salarioForm, undSalFixo: e.target.value })}
                >
                  {UND_SAL_FIXO_OPTIONS.map(opt => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                  ))}
                </select>
              </div>
            </div>

            <div style={{ marginTop: '16px' }}>
              <div style={styles.formGroup}>
                <label style={styles.label}>Descrição da Parte Variável</label>
                <input
                  type="text"
                  style={styles.input}
                  value={salarioForm.dscSalVar}
                  onChange={(e) => setSalarioForm({ ...salarioForm, dscSalVar: e.target.value })}
                  placeholder="Ex: Comissão de 10% sobre vendas"
                  maxLength={999}
                />
              </div>
            </div>

            <div style={styles.modalButtons}>
              <button
                type="button"
                style={styles.cancelButton}
                onClick={() => setShowSalarioModal(false)}
              >
                Cancelar
              </button>
              <button
                type="button"
                style={styles.addButton}
                onClick={addRemuneracao}
                disabled={!salarioForm.dtRemun || !salarioForm.vrSalFx}
              >
                Adicionar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* MODAL DE UNICIDADE CONTRATUAL (tpContr=9) */}
      {showUnicContrModal && (
        <div style={styles.modal}>
          <div style={styles.modalContent}>
            <h4 style={styles.modalTitle}>🔗 Adicionar Contrato Unificado</h4>
            
            <div style={styles.grid}>
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Matrícula <span style={styles.required}>*</span>
                </label>
                <input
                  type="text"
                  style={styles.input}
                  value={unicContrForm.matUnic}
                  onChange={(e) => setUnicContrForm({ ...unicContrForm, matUnic: e.target.value })}
                  placeholder="Matrícula do contrato"
                  maxLength={30}
                />
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Categoria <span style={styles.required}>*</span>
                </label>
                <select
                  style={styles.select}
                  value={unicContrForm.codCateg}
                  onChange={(e) => setUnicContrForm({ ...unicContrForm, codCateg: e.target.value })}
                >
                  <option value="">Selecione...</option>
                  {COD_CATEG_OPTIONS.map(cat => (
                    <option key={cat.value} value={cat.value}>{cat.label}</option>
                  ))}
                </select>
              </div>
            </div>

            <div style={{ marginTop: '16px' }}>
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Data de Início <span style={styles.required}>*</span>
                </label>
                <DateInput
                  style={styles.input}
                  value={unicContrForm.dtInicio}
                  onChange={(val) => setUnicContrForm({ ...unicContrForm, dtInicio: val })}
                />
              </div>
            </div>

            <div style={styles.modalButtons}>
              <button
                type="button"
                style={styles.cancelButton}
                onClick={() => setShowUnicContrModal(false)}
              >
                Cancelar
              </button>
              <button
                type="button"
                style={styles.addButton}
                onClick={addUnicContr}
                disabled={!unicContrForm.matUnic || !unicContrForm.codCateg || !unicContrForm.dtInicio}
              >
                Adicionar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* MODAL DE MUDANÇA CATEGORIA/ATIVIDADE */}
      {showMudCategModal && (
        <div style={styles.modal}>
          <div style={styles.modalContent}>
            <h4 style={styles.modalTitle}>📋 Adicionar Mudança de Categoria/Atividade</h4>
            
            <div style={styles.grid}>
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Nova Categoria <span style={styles.required}>*</span>
                </label>
                <select
                  style={styles.select}
                  value={mudCategForm.codCateg}
                  onChange={(e) => setMudCategForm({ ...mudCategForm, codCateg: e.target.value })}
                >
                  <option value="">Selecione...</option>
                  {COD_CATEG_OPTIONS.map(cat => (
                    <option key={cat.value} value={cat.value}>{cat.label}</option>
                  ))}
                </select>
              </div>

              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Nova Natureza da Atividade <span style={styles.required}>*</span>
                </label>
                <select
                  style={styles.select}
                  value={mudCategForm.natAtividade}
                  onChange={(e) => setMudCategForm({ ...mudCategForm, natAtividade: e.target.value })}
                >
                  <option value="">Selecione...</option>
                  {NAT_ATIVIDADE_OPTIONS.map(nat => (
                    <option key={nat.value} value={nat.value}>{nat.label}</option>
                  ))}
                </select>
              </div>
            </div>

            <div style={{ marginTop: '16px' }}>
              <div style={styles.formGroup}>
                <label style={styles.label}>
                  Data da Mudança <span style={styles.required}>*</span>
                </label>
                <DateInput
                  style={styles.input}
                  value={mudCategForm.dtMudCategAtiv}
                  onChange={(val) => setMudCategForm({ ...mudCategForm, dtMudCategAtiv: val })}
                />
              </div>
            </div>

            <div style={styles.modalButtons}>
              <button
                type="button"
                style={styles.cancelButton}
                onClick={() => setShowMudCategModal(false)}
              >
                Cancelar
              </button>
              <button
                type="button"
                style={styles.addButton}
                onClick={addMudCategAtiv}
                disabled={!mudCategForm.codCateg || !mudCategForm.natAtividade || !mudCategForm.dtMudCategAtiv}
              >
                Adicionar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* MODAL DE OBSERVAÇÃO */}
      {showObservacaoModal && (
        <div style={styles.modal}>
          <div style={styles.modalContent}>
            <h4 style={styles.modalTitle}>📝 Adicionar Observação</h4>
            
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Observação <span style={styles.required}>*</span>
              </label>
              <textarea
                style={{ ...styles.input, minHeight: '100px', resize: 'vertical' }}
                value={observacaoForm}
                onChange={(e) => setObservacaoForm(e.target.value.slice(0, 255))}
                placeholder="Digite a observação sobre o vínculo (máx. 255 caracteres)"
                maxLength={255}
              />
              <span style={styles.hint}>
                Caracteres: {observacaoForm.length}/255
              </span>
            </div>

            <div style={styles.modalButtons}>
              <button
                type="button"
                style={styles.cancelButton}
                onClick={() => {
                  setShowObservacaoModal(false);
                  setObservacaoForm('');
                }}
              >
                Cancelar
              </button>
              <button
                type="button"
                style={styles.addButton}
                onClick={addObservacao}
                disabled={!observacaoForm.trim()}
              >
                Adicionar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
