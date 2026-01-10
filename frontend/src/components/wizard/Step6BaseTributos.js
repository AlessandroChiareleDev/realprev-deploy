import React, { useState } from 'react';
import { useWizard } from './WizardContext';

/**
 * Step 6: Bases e Tributos S-2500
 * Informações de períodos, bases de cálculo e tributos
 */
export default function Step6BaseTributos() {
  const { formData, updateFormData } = useWizard();
  const data = formData.infoBaseTrib || {};
  const periodos = data.periodos || [];
  const [editingIndex, setEditingIndex] = useState(null);
  const [newPeriodo, setNewPeriodo] = useState({
    perRef: '',
    vrBcCpMensal: '',
    vrBcCp13: '',
    vrDescCp: '',
    vrDescCp13: '',
    infoAgNocivo: {
      grauExp: ''
    }
  });

  const addPeriodo = () => {
    if (!newPeriodo.perRef) return;
    
    const updated = [...periodos, { ...newPeriodo, id: Date.now() }];
    updateFormData('infoBaseTrib', { ...data, periodos: updated });
    setNewPeriodo({
      perRef: '',
      vrBcCpMensal: '',
      vrBcCp13: '',
      vrDescCp: '',
      vrDescCp13: '',
      infoAgNocivo: { grauExp: '' }
    });
  };

  const removePeriodo = (index) => {
    const updated = periodos.filter((_, i) => i !== index);
    updateFormData('infoBaseTrib', { ...data, periodos: updated });
  };

  const formatCurrency = (value) => {
    const num = parseFloat(value);
    if (isNaN(num)) return '';
    return num.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
  };

  const formatPerRef = (value) => {
    const digits = value.replace(/\D/g, '').slice(0, 6);
    if (digits.length <= 4) return digits;
    return `${digits.slice(0, 4)}-${digits.slice(4)}`;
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
      gridTemplateColumns: 'repeat(3, 1fr)',
      gap: '15px'
    },
    grid2: {
      display: 'grid',
      gridTemplateColumns: 'repeat(2, 1fr)',
      gap: '15px'
    },
    formGroup: {
      display: 'flex',
      flexDirection: 'column'
    },
    label: {
      fontSize: '12px',
      fontWeight: '500',
      color: '#555',
      marginBottom: '4px'
    },
    required: {
      color: '#d32f2f'
    },
    input: {
      padding: '10px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px'
    },
    select: {
      padding: '10px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px',
      backgroundColor: '#fff'
    },
    button: {
      padding: '10px 20px',
      backgroundColor: '#1976d2',
      color: 'white',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '14px',
      marginTop: '10px'
    },
    buttonDanger: {
      padding: '6px 12px',
      backgroundColor: '#dc3545',
      color: 'white',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '12px'
    },
    table: {
      width: '100%',
      borderCollapse: 'collapse',
      marginTop: '20px'
    },
    th: {
      padding: '12px',
      backgroundColor: '#f5f5f5',
      borderBottom: '2px solid #ddd',
      textAlign: 'left',
      fontSize: '12px',
      fontWeight: '600'
    },
    td: {
      padding: '12px',
      borderBottom: '1px solid #eee',
      fontSize: '13px'
    },
    emptyState: {
      padding: '40px',
      textAlign: 'center',
      color: '#999',
      backgroundColor: '#f9f9f9',
      borderRadius: '8px',
      marginTop: '20px'
    },
    infoBox: {
      backgroundColor: '#e3f2fd',
      borderRadius: '8px',
      padding: '16px',
      marginBottom: '20px',
      display: 'flex',
      gap: '12px'
    },
    summary: {
      backgroundColor: '#e8f5e9',
      borderRadius: '8px',
      padding: '20px',
      marginTop: '20px'
    },
    summaryTitle: {
      fontSize: '14px',
      fontWeight: '600',
      color: '#2e7d32',
      marginBottom: '15px'
    },
    summaryGrid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(4, 1fr)',
      gap: '15px'
    },
    summaryItem: {
      textAlign: 'center'
    },
    summaryLabel: {
      fontSize: '11px',
      color: '#666',
      marginBottom: '4px'
    },
    summaryValue: {
      fontSize: '16px',
      fontWeight: '600',
      color: '#2e7d32'
    }
  };

  // Calcular totais
  const totals = periodos.reduce((acc, p) => ({
    bcCpMensal: acc.bcCpMensal + (parseFloat(p.vrBcCpMensal) || 0),
    bcCp13: acc.bcCp13 + (parseFloat(p.vrBcCp13) || 0),
    descCp: acc.descCp + (parseFloat(p.vrDescCp) || 0),
    descCp13: acc.descCp13 + (parseFloat(p.vrDescCp13) || 0)
  }), { bcCpMensal: 0, bcCp13: 0, descCp: 0, descCp13: 0 });

  return (
    <div>
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>💰 Adicionar Período de Apuração</h3>

        <div style={styles.infoBox}>
          <span style={{ fontSize: '20px' }}>ℹ️</span>
          <span style={{ fontSize: '13px', color: '#1565c0' }}>
            Adicione cada período (mês/ano) com suas respectivas bases de cálculo e valores de desconto.
          </span>
        </div>

        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Período de Referência <span style={styles.required}>*</span>
            </label>
            <input
              type="text"
              style={styles.input}
              value={newPeriodo.perRef}
              onChange={(e) => setNewPeriodo({ ...newPeriodo, perRef: formatPerRef(e.target.value) })}
              placeholder="AAAA-MM"
              maxLength={7}
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Base CP Mensal (R$)</label>
            <input
              type="number"
              step="0.01"
              style={styles.input}
              value={newPeriodo.vrBcCpMensal}
              onChange={(e) => setNewPeriodo({ ...newPeriodo, vrBcCpMensal: e.target.value })}
              placeholder="0,00"
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Base CP 13º (R$)</label>
            <input
              type="number"
              step="0.01"
              style={styles.input}
              value={newPeriodo.vrBcCp13}
              onChange={(e) => setNewPeriodo({ ...newPeriodo, vrBcCp13: e.target.value })}
              placeholder="0,00"
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Desconto CP (R$)</label>
            <input
              type="number"
              step="0.01"
              style={styles.input}
              value={newPeriodo.vrDescCp}
              onChange={(e) => setNewPeriodo({ ...newPeriodo, vrDescCp: e.target.value })}
              placeholder="0,00"
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Desconto CP 13º (R$)</label>
            <input
              type="number"
              step="0.01"
              style={styles.input}
              value={newPeriodo.vrDescCp13}
              onChange={(e) => setNewPeriodo({ ...newPeriodo, vrDescCp13: e.target.value })}
              placeholder="0,00"
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Grau de Exposição</label>
            <select
              style={styles.select}
              value={newPeriodo.infoAgNocivo?.grauExp || ''}
              onChange={(e) => setNewPeriodo({ 
                ...newPeriodo, 
                infoAgNocivo: { ...newPeriodo.infoAgNocivo, grauExp: e.target.value }
              })}
            >
              <option value="">Sem exposição</option>
              <option value="1">1 - Não enseja aposentadoria especial</option>
              <option value="2">2 - Aposent. especial 15 anos</option>
              <option value="3">3 - Aposent. especial 20 anos</option>
              <option value="4">4 - Aposent. especial 25 anos</option>
            </select>
          </div>
        </div>

        <button style={styles.button} onClick={addPeriodo}>
          + Adicionar Período
        </button>
      </div>

      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📊 Períodos Cadastrados ({periodos.length})</h3>

        {periodos.length === 0 ? (
          <div style={styles.emptyState}>
            <p style={{ fontSize: '16px', marginBottom: '8px' }}>Nenhum período adicionado</p>
            <p style={{ fontSize: '13px' }}>Adicione os períodos de apuração acima</p>
          </div>
        ) : (
          <>
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Período</th>
                  <th style={styles.th}>Base CP Mensal</th>
                  <th style={styles.th}>Base CP 13º</th>
                  <th style={styles.th}>Desc. CP</th>
                  <th style={styles.th}>Desc. CP 13º</th>
                  <th style={styles.th}>Grau Exp.</th>
                  <th style={styles.th}>Ações</th>
                </tr>
              </thead>
              <tbody>
                {periodos.map((p, index) => (
                  <tr key={p.id || index}>
                    <td style={styles.td}>{p.perRef}</td>
                    <td style={styles.td}>{formatCurrency(p.vrBcCpMensal)}</td>
                    <td style={styles.td}>{formatCurrency(p.vrBcCp13)}</td>
                    <td style={styles.td}>{formatCurrency(p.vrDescCp)}</td>
                    <td style={styles.td}>{formatCurrency(p.vrDescCp13)}</td>
                    <td style={styles.td}>{p.infoAgNocivo?.grauExp || '-'}</td>
                    <td style={styles.td}>
                      <button style={styles.buttonDanger} onClick={() => removePeriodo(index)}>
                        Remover
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            <div style={styles.summary}>
              <div style={styles.summaryTitle}>📈 Resumo dos Totais</div>
              <div style={styles.summaryGrid}>
                <div style={styles.summaryItem}>
                  <div style={styles.summaryLabel}>Total Base CP Mensal</div>
                  <div style={styles.summaryValue}>{formatCurrency(totals.bcCpMensal)}</div>
                </div>
                <div style={styles.summaryItem}>
                  <div style={styles.summaryLabel}>Total Base CP 13º</div>
                  <div style={styles.summaryValue}>{formatCurrency(totals.bcCp13)}</div>
                </div>
                <div style={styles.summaryItem}>
                  <div style={styles.summaryLabel}>Total Desc. CP</div>
                  <div style={styles.summaryValue}>{formatCurrency(totals.descCp)}</div>
                </div>
                <div style={styles.summaryItem}>
                  <div style={styles.summaryLabel}>Total Desc. CP 13º</div>
                  <div style={styles.summaryValue}>{formatCurrency(totals.descCp13)}</div>
                </div>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
