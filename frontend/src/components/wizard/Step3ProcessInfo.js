import React, { useState, useEffect, useCallback } from 'react';
import { useWizard } from './WizardContext';
import MunicipioAutocomplete from '../MunicipioAutocomplete';
import ProcessoConsultaCard from './ProcessoConsultaCard';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

// Helper: formata digitação como dd/mm/aaaa
const formatDateInput = (value) => {
  const digits = value.replace(/\D/g, '').slice(0, 8);
  if (digits.length <= 2) return digits;
  if (digits.length <= 4) return `${digits.slice(0, 2)}/${digits.slice(2)}`;
  return `${digits.slice(0, 2)}/${digits.slice(2, 4)}/${digits.slice(4)}`;
};

// Helper: converte dd/mm/aaaa para yyyy-mm-dd (ISO)
const dateToISO = (ddmmyyyy) => {
  if (!ddmmyyyy) return '';
  const parts = ddmmyyyy.split('/');
  if (parts.length === 3 && parts[2].length === 4) {
    return `${parts[2]}-${parts[1]}-${parts[0]}`;
  }
  return ddmmyyyy;
};

// Helper: converte yyyy-mm-dd (ISO) para dd/mm/aaaa
const isoToDate = (iso) => {
  if (!iso) return '';
  if (iso.includes('/')) return iso;
  const parts = iso.split('-');
  if (parts.length === 3) {
    return `${parts[2]}/${parts[1]}/${parts[0]}`;
  }
  return iso;
};

// Componente DateInput com máscara dd/mm/aaaa
const DateInput = ({ value, onChange, style, ...props }) => {
  const [display, setDisplay] = useState(isoToDate(value));
  
  useEffect(() => {
    setDisplay(isoToDate(value));
  }, [value]);
  
  const handleChange = (e) => {
    const formatted = formatDateInput(e.target.value);
    setDisplay(formatted);
    if (formatted.length === 10) {
      onChange(dateToISO(formatted));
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
      placeholder="dd/mm/aaaa"
      maxLength={10}
      {...props}
    />
  );
};

/**
 * Step 3: Informações do Processo S-2500
 */
export default function Step3ProcessInfo() {
  const { formData, updateFormData } = useWizard();
  const data = formData.infoProcesso || {};
  const dadosCompl = data.dadosCompl || {};

  // ─── Estado da consulta Datajud ───
  const [consultaLoading, setConsultaLoading] = useState(false);
  const [consultaDados, setConsultaDados] = useState(null);
  const [consultaErro, setConsultaErro] = useState('');

  const handleChange = (field, value) => {
    updateFormData('infoProcesso', { ...data, [field]: value });
  };

  const handleOrigemChange = (origem) => {
    updateFormData('infoProcesso', { 
      ...data, 
      origem,
      dadosCompl: {} 
    });
  };

  const handleDadosComplChange = (field, value) => {
    const tipoCompl = data.origem === '1' ? 'infoProcJud' : 'infoCCP';
    updateFormData('infoProcesso', {
      ...data,
      dadosCompl: {
        [tipoCompl]: {
          ...dadosCompl[tipoCompl],
          [field]: value
        }
      }
    });
  };

  // ─── Consulta ao Datajud (CNJ) ───
  const nrProcDigitos = (data.nrProcTrab || '').replace(/\D/g, '');
  const podeConsultar = data.origem === '1' && nrProcDigitos.length === 20;

  const consultarProcesso = useCallback(async () => {
    if (!podeConsultar) return;
    setConsultaLoading(true);
    setConsultaErro('');
    setConsultaDados(null);

    try {
      const token = localStorage.getItem('access_token');
      const res = await fetch(`${API_URL}/api/datajud/consulta-processo`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ nrProcTrab: data.nrProcTrab })
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Erro ${res.status}`);
      }

      const result = await res.json();

      if (result.success && result.dados) {
        setConsultaDados(result.dados);

        // Auto-preencher campos do processo judicial
        const d = result.dados;
        const currentJud = dadosCompl.infoProcJud || {};
        updateFormData('infoProcesso', {
          ...data,
          dadosCompl: {
            infoProcJud: {
              ...currentJud,
              ufVara: d.ufVara || currentJud.ufVara || '',
              codMunic: d.codMunic || currentJud.codMunic || '',
              idVara: d.idVara || currentJud.idVara || ''
            }
          }
        });
      } else {
        setConsultaErro(result.message || 'Processo não encontrado.');
      }
    } catch (err) {
      console.error('Erro ao consultar Datajud:', err);
      setConsultaErro(err.message || 'Erro ao consultar processo.');
    } finally {
      setConsultaLoading(false);
    }
  }, [podeConsultar, data, dadosCompl, updateFormData]);

  const formatProcessoJudicial = (value) => {
    const digits = value.replace(/\D/g, '').slice(0, 20);
    if (digits.length <= 7) return digits;
    if (digits.length <= 9) return `${digits.slice(0, 7)}-${digits.slice(7)}`;
    if (digits.length <= 13) return `${digits.slice(0, 7)}-${digits.slice(7, 9)}.${digits.slice(9)}`;
    if (digits.length <= 14) return `${digits.slice(0, 7)}-${digits.slice(7, 9)}.${digits.slice(9, 13)}.${digits.slice(13)}`;
    if (digits.length <= 16) return `${digits.slice(0, 7)}-${digits.slice(7, 9)}.${digits.slice(9, 13)}.${digits.slice(13, 14)}.${digits.slice(14)}`;
    return `${digits.slice(0, 7)}-${digits.slice(7, 9)}.${digits.slice(9, 13)}.${digits.slice(13, 14)}.${digits.slice(14, 16)}.${digits.slice(16)}`;
  };

  const UF_OPTIONS = [
    'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA', 
    'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN', 
    'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
  ];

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
      gap: '10px'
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
    formGroupFull: {
      display: 'flex',
      flexDirection: 'column',
      gridColumn: 'span 2'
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
      fontSize: '14px'
    },
    select: {
      padding: '12px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px',
      backgroundColor: '#fff',
      cursor: 'pointer'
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
      alignItems: 'flex-start'
    },
    infoIcon: {
      fontSize: '20px'
    },
    infoText: {
      fontSize: '13px',
      color: '#1565c0'
    }
  };

  return (
    <div>
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>
          ⚖️ Informações do Processo
        </h3>

        <div style={styles.infoBox}>
          <span style={styles.infoIcon}>ℹ️</span>
          <span style={styles.infoText}>
            Informe os dados do processo trabalhista ou acordo CCP/NINTER que originou as verbas.
          </span>
        </div>

        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Origem do Processo <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.origem || ''}
              onChange={(e) => handleOrigemChange(e.target.value)}
              required
            >
              <option value="">Selecione...</option>
              <option value="1">1 - Processo Judicial</option>
              <option value="2">2 - Demanda CCP/NINTER</option>
            </select>
            <span style={styles.hint}>Tipo de origem do processo</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Número do Processo <span style={styles.required}>*</span>
            </label>
            <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-start' }}>
              <input
                type="text"
                style={{ ...styles.input, flex: 1 }}
                value={data.nrProcTrab || ''}
                onChange={(e) => {
                  const formatted = data.origem === '1' 
                    ? formatProcessoJudicial(e.target.value)
                    : e.target.value.replace(/\D/g, '').slice(0, 15);
                  handleChange('nrProcTrab', formatted);
                  // Limpar consulta anterior ao mudar número
                  if (consultaDados) {
                    setConsultaDados(null);
                    setConsultaErro('');
                  }
                }}
                placeholder={data.origem === '1' ? 'NNNNNNN-DD.AAAA.J.TT.OOOO' : '15 dígitos'}
                required
              />
              {data.origem === '1' && (
                <button
                  type="button"
                  onClick={consultarProcesso}
                  disabled={!podeConsultar || consultaLoading}
                  style={{
                    padding: '12px 16px',
                    backgroundColor: podeConsultar && !consultaLoading ? '#1976d2' : '#ccc',
                    color: '#fff',
                    border: 'none',
                    borderRadius: '4px',
                    cursor: podeConsultar && !consultaLoading ? 'pointer' : 'not-allowed',
                    fontSize: '14px',
                    fontWeight: '500',
                    whiteSpace: 'nowrap',
                    minWidth: '140px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px'
                  }}
                  title={!podeConsultar ? 'Digite o número completo do processo (20 dígitos)' : 'Consultar dados do processo no Datajud/CNJ'}
                >
                  {consultaLoading ? '⏳ Consultando...' : '🔍 Consultar'}
                </button>
              )}
            </div>
            <span style={styles.hint}>
              {data.origem === '1' ? 'Formato CNJ: NNNNNNN-DD.AAAA.J.TT.OOOO — Use o botão para auto-preencher os dados da vara' : '15 dígitos numéricos'}
            </span>
            {/* Erro da consulta */}
            {consultaErro && (
              <div style={{ color: '#d32f2f', fontSize: '13px', marginTop: '6px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                ⚠️ {consultaErro}
              </div>
            )}
          </div>
        </div>

        {/* Card com dados do processo consultado */}
        {consultaDados && (
          <ProcessoConsultaCard
            dados={consultaDados}
            onClose={() => setConsultaDados(null)}
            onSelecionarData={(dataValor) => {
              // Preencher dtSent com a data selecionada pelo usuário
              handleDadosComplChange('dtSent', dataValor);
            }}
          />
        )}

        {/* Campo obsProcTrab - Observações do Processo */}
        <div style={{ marginTop: '20px' }}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Observações do Processo Trabalhista
            </label>
            <textarea
              style={{ ...styles.input, minHeight: '80px', resize: 'vertical' }}
              value={data.obsProcTrab || ''}
              onChange={(e) => handleChange('obsProcTrab', e.target.value.slice(0, 999))}
              placeholder="Informações adicionais relevantes sobre o processo trabalhista (opcional)"
              maxLength={999}
            />
            <span style={styles.hint}>
              Máximo 999 caracteres. Caracteres usados: {(data.obsProcTrab || '').length}/999
            </span>
          </div>
        </div>
      </div>

      {/* Dados do Processo Judicial */}
      {data.origem === '1' && (
        <div style={{ ...styles.section, borderLeft: '4px solid #1976d2' }}>
          <h3 style={styles.sectionTitle}>
            📜 Dados do Processo Judicial
          </h3>

          <div style={styles.grid}>
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Data da Sentença <span style={styles.required}>*</span>
              </label>
              <DateInput
                style={styles.input}
                value={dadosCompl.infoProcJud?.dtSent || ''}
                onChange={(val) => handleDadosComplChange('dtSent', val)}
                required
              />
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                UF da Vara <span style={styles.required}>*</span>
              </label>
              <select
                style={styles.select}
                value={dadosCompl.infoProcJud?.ufVara || ''}
                onChange={(e) => handleDadosComplChange('ufVara', e.target.value)}
                required
              >
                <option value="">Selecione...</option>
                {UF_OPTIONS.map(uf => (
                  <option key={uf} value={uf}>{uf}</option>
                ))}
              </select>
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                Código do Município <span style={styles.required}>*</span>
              </label>
              <MunicipioAutocomplete
                value={dadosCompl.infoProcJud?.codMunic || ''}
                onChange={(code) => handleDadosComplChange('codMunic', code)}
                uf={dadosCompl.infoProcJud?.ufVara}
                required
              />
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                ID da Vara <span style={styles.required}>*</span>
              </label>
              <input
                type="text"
                style={styles.input}
                value={dadosCompl.infoProcJud?.idVara || ''}
                onChange={(e) => {
                  // Durante digitação: apenas remove não-dígitos e limita a 4 caracteres
                  const digits = e.target.value.replace(/\D/g, '').slice(0, 4);
                  handleDadosComplChange('idVara', digits);
                }}
                onBlur={(e) => {
                  // Ao sair do campo: aplica padding com zeros à esquerda
                  const digits = e.target.value.replace(/\D/g, '');
                  if (digits) {
                    const formatted = digits.padStart(4, '0');
                    handleDadosComplChange('idVara', formatted);
                  }
                }}
                placeholder="Digite 1-9999 (auto formata ao sair)"
                maxLength={4}
                required
              />
              <span style={styles.hint}>Ex: digite "46" e saia do campo → será formatado para "0046"</span>
            </div>
          </div>
        </div>
      )}

      {/* Dados da CCP/NINTER */}
      {data.origem === '2' && (
        <div style={{ ...styles.section, borderLeft: '4px solid #4caf50' }}>
          <h3 style={styles.sectionTitle}>
            🤝 Dados da CCP/NINTER
          </h3>

          <div style={styles.grid3}>
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Data da CCP <span style={styles.required}>*</span>
              </label>
              <DateInput
                style={styles.input}
                value={dadosCompl.infoCCP?.dtCCP || ''}
                onChange={(val) => handleDadosComplChange('dtCCP', val)}
                required
              />
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                Tipo de CCP <span style={styles.required}>*</span>
              </label>
              <select
                style={styles.select}
                value={dadosCompl.infoCCP?.tpCCP || ''}
                onChange={(e) => handleDadosComplChange('tpCCP', e.target.value)}
                required
              >
                <option value="">Selecione...</option>
                <option value="1">1 - CCP</option>
                <option value="2">2 - NINTER</option>
              </select>
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                CNPJ da CCP <span style={styles.required}>*</span>
              </label>
              <input
                type="text"
                style={styles.input}
                value={dadosCompl.infoCCP?.cnpjCCP || ''}
                onChange={(e) => handleDadosComplChange('cnpjCCP', e.target.value.replace(/\D/g, '').slice(0, 14))}
                placeholder="14 dígitos"
                maxLength={14}
                required
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
