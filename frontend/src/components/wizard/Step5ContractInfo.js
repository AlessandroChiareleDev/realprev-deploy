import React from 'react';
import { useWizard } from './WizardContext';

/**
 * Step 5: Informações do Contrato de Trabalho S-2500
 */
export default function Step5ContractInfo() {
  const { formData, updateFormData } = useWizard();
  const data = formData.infoContr || {};

  const handleChange = (field, value) => {
    updateFormData('infoContr', { ...data, [field]: value });
  };

  const CATEGORIAS = [
    { value: '101', label: '101 - Empregado geral' },
    { value: '102', label: '102 - Empregado rural' },
    { value: '103', label: '103 - Empregado aprendiz' },
    { value: '104', label: '104 - Empregado doméstico' },
    { value: '105', label: '105 - Empregado contrato a termo' },
    { value: '106', label: '106 - Trabalhador temporário' },
    { value: '111', label: '111 - Empregado intermitente' },
    { value: '201', label: '201 - Trab. avulso portuário' },
    { value: '202', label: '202 - Trab. avulso não portuário' },
    { value: '301', label: '301 - Servidor público estatutário' },
    { value: '721', label: '721 - Contrib. individual autônomo' },
    { value: '722', label: '722 - Contrib. individual transportador' },
    { value: '723', label: '723 - Contrib. individual cooperado' },
    { value: '901', label: '901 - Estagiário' }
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
      borderBottom: '2px solid #e3f2fd'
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
      backgroundColor: '#fff3e0',
      borderRadius: '8px',
      padding: '16px',
      marginBottom: '20px',
      display: 'flex',
      gap: '12px'
    }
  };

  return (
    <div>
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📄 Tipo de Contrato</h3>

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
              <option value="1">1 - Trabalhador com vínculo formalizado</option>
              <option value="2">2 - Trabalhador sem vínculo/estatutário</option>
              <option value="3">3 - Demais contribuintes</option>
            </select>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Indicador de Contrato <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.indContr || ''}
              onChange={(e) => handleChange('indContr', e.target.value)}
              required
            >
              <option value="">Selecione...</option>
              <option value="1">1 - Contrato único</option>
              <option value="2">2 - Múltiplos contratos no período</option>
            </select>
          </div>
        </div>
      </div>

      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📋 Dados do Vínculo</h3>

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
              {CATEGORIAS.map(cat => (
                <option key={cat.value} value={cat.value}>{cat.label}</option>
              ))}
            </select>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Data de Admissão Original
            </label>
            <input
              type="date"
              style={styles.input}
              value={data.dtAdmOrig || ''}
              onChange={(e) => handleChange('dtAdmOrig', e.target.value)}
            />
            <span style={styles.hint}>Data original de admissão</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Matrícula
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
        </div>

        <div style={{ ...styles.grid3, marginTop: '20px' }}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Indicador de Reintegração
            </label>
            <select
              style={styles.select}
              value={data.indReint || ''}
              onChange={(e) => handleChange('indReint', e.target.value)}
            >
              <option value="">Selecione...</option>
              <option value="S">S - Sim</option>
              <option value="N">N - Não</option>
            </select>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Indicador de Categoria
            </label>
            <select
              style={styles.select}
              value={data.indCateg || ''}
              onChange={(e) => handleChange('indCateg', e.target.value)}
            >
              <option value="">Selecione...</option>
              <option value="1">1 - Categoria única</option>
              <option value="2">2 - Múltiplas categorias</option>
            </select>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Natureza da Atividade
            </label>
            <select
              style={styles.select}
              value={data.indNatAtiv || ''}
              onChange={(e) => handleChange('indNatAtiv', e.target.value)}
            >
              <option value="">Selecione...</option>
              <option value="1">1 - Trabalho urbano</option>
              <option value="2">2 - Trabalho rural</option>
            </select>
          </div>
        </div>
      </div>

      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📅 Período do Contrato</h3>

        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Data de Início
            </label>
            <input
              type="date"
              style={styles.input}
              value={data.dtInicio || ''}
              onChange={(e) => handleChange('dtInicio', e.target.value)}
            />
            <span style={styles.hint}>Data de início das verbas do processo</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Indicador de Motivo de Desligamento
            </label>
            <select
              style={styles.select}
              value={data.indMotDeslig || ''}
              onChange={(e) => handleChange('indMotDeslig', e.target.value)}
            >
              <option value="">Selecione...</option>
              <option value="S">S - Houve desligamento</option>
              <option value="N">N - Não houve desligamento</option>
            </select>
          </div>
        </div>

        <div style={{ ...styles.infoBox, marginTop: '20px' }}>
          <span style={{ fontSize: '20px' }}>💡</span>
          <div>
            <p style={{ fontSize: '14px', fontWeight: '500', color: '#e65100', margin: 0 }}>
              Dica
            </p>
            <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
              Se houver múltiplos contratos ou categorias, você precisará informar cada um separadamente.
              O indicador de contrato único simplifica o preenchimento para casos mais simples.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
