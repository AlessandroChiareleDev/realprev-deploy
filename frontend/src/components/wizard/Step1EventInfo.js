import React from 'react';
import { useWizard } from './WizardContext';

/**
 * Step 1: Informações do Evento S-2500
 */
export default function Step1EventInfo() {
  const { formData, updateFormData } = useWizard();
  const data = formData.ideEvento || {};

  const handleChange = (field, value) => {
    updateFormData('ideEvento', { [field]: value });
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
      borderBottom: '2px solid #e3f2fd'
    },
    grid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(2, 1fr)',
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
      transition: 'border-color 0.2s'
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
      backgroundColor: '#fff3e0',
      border: '1px solid #ffcc02',
      borderRadius: '8px',
      padding: '16px',
      marginTop: '20px',
      display: 'flex',
      gap: '12px',
      alignItems: 'flex-start'
    },
    infoIcon: {
      fontSize: '20px'
    },
    infoText: {
      fontSize: '13px',
      color: '#e65100'
    }
  };

  return (
    <div>
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📋 Informações do Evento</h3>
        
        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Tipo de Arquivo <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.indRetif || ''}
              onChange={(e) => handleChange('indRetif', e.target.value)}
              required
            >
              <option value="">Selecione...</option>
              <option value="1">1 - Arquivo Original</option>
              <option value="2">2 - Arquivo de Retificação</option>
            </select>
            <span style={styles.hint}>Indica se é evento original ou retificação</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Ambiente <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.tpAmb || ''}
              onChange={(e) => handleChange('tpAmb', e.target.value)}
              required
            >
              <option value="">Selecione...</option>
              <option value="1">1 - Produção</option>
              <option value="2">2 - Pré-Produção (Testes)</option>
            </select>
            <span style={styles.hint}>Ambiente de envio do evento</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Processo de Emissão <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.procEmi || ''}
              onChange={(e) => handleChange('procEmi', e.target.value)}
              required
            >
              <option value="">Selecione...</option>
              <option value="1">1 - Aplicativo do Empregador</option>
              <option value="2">2 - Aplicativo Governamental</option>
            </select>
            <span style={styles.hint}>Tipo de aplicativo utilizado</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Versão do Processo <span style={styles.required}>*</span>
            </label>
            <input
              type="text"
              style={styles.input}
              value={data.verProc || ''}
              onChange={(e) => handleChange('verProc', e.target.value)}
              placeholder="Ex: 1.0"
              required
            />
            <span style={styles.hint}>Versão do aplicativo</span>
          </div>
        </div>

        {data.indRetif === '2' && (
          <div style={{ marginTop: '20px' }}>
            <div style={styles.formGroup}>
              <label style={styles.label}>
                Número do Recibo a Retificar <span style={styles.required}>*</span>
              </label>
              <input
                type="text"
                style={{ ...styles.input, borderColor: '#ff9800' }}
                value={data.nrRecibo || ''}
                onChange={(e) => handleChange('nrRecibo', e.target.value)}
                placeholder="Digite o número do recibo"
                maxLength={23}
                required
              />
              <span style={styles.hint}>Informe o recibo do evento original</span>
            </div>
            
            <div style={styles.infoBox}>
              <span style={styles.infoIcon}>⚠️</span>
              <span style={styles.infoText}>
                Para retificação, o número do recibo do evento original é obrigatório.
                Certifique-se de informar o recibo correto.
              </span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
