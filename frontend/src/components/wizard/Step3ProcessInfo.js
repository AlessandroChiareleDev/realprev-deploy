import React from 'react';
import { useWizard } from './WizardContext';

/**
 * Step 3: Informações do Processo S-2500
 */
export default function Step3ProcessInfo() {
  const { formData, updateFormData } = useWizard();
  const data = formData.infoProcesso || {};
  const dadosCompl = data.dadosCompl || {};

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
            <input
              type="text"
              style={styles.input}
              value={data.nrProcTrab || ''}
              onChange={(e) => {
                const formatted = data.origem === '1' 
                  ? formatProcessoJudicial(e.target.value)
                  : e.target.value.replace(/\D/g, '').slice(0, 15);
                handleChange('nrProcTrab', formatted);
              }}
              placeholder={data.origem === '1' ? 'NNNNNNN-DD.AAAA.J.TT.OOOO' : '15 dígitos'}
              required
            />
            <span style={styles.hint}>
              {data.origem === '1' ? 'Formato CNJ: NNNNNNN-DD.AAAA.J.TT.OOOO' : '15 dígitos numéricos'}
            </span>
          </div>
        </div>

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
              <input
                type="date"
                style={styles.input}
                value={dadosCompl.infoProcJud?.dtSent || ''}
                onChange={(e) => handleDadosComplChange('dtSent', e.target.value)}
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
              <input
                type="text"
                style={styles.input}
                value={dadosCompl.infoProcJud?.codMunic || ''}
                onChange={(e) => handleDadosComplChange('codMunic', e.target.value.replace(/\D/g, '').slice(0, 7))}
                placeholder="7 dígitos IBGE"
                maxLength={7}
                required
              />
              <span style={styles.hint}>Código IBGE do município</span>
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>
                ID da Vara <span style={styles.required}>*</span>
              </label>
              <input
                type="text"
                style={styles.input}
                value={dadosCompl.infoProcJud?.idVara || ''}
                onChange={(e) => handleDadosComplChange('idVara', e.target.value.replace(/\D/g, '').slice(0, 4))}
                placeholder="1-9999"
                maxLength={4}
                required
              />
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
              <input
                type="date"
                style={styles.input}
                value={dadosCompl.infoCCP?.dtCCP || ''}
                onChange={(e) => handleDadosComplChange('dtCCP', e.target.value)}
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
