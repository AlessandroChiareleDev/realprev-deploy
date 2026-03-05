import React, { useState, useEffect, useMemo } from 'react';
import { useWizard } from './WizardContext';
import { requiresIdeResp } from '../../utils/s2500Options';
import axios from 'axios';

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
 * Step 2: Informações do Empregador S-2500
 * 
 * REGRA XSD: ideResp é OBRIGATÓRIO quando tpContr = 8 (Responsabilidade Indireta)
 * O campo aparece automaticamente baseado na seleção de tpContr no Step 5
 */
export default function Step2EmployerInfo() {
  const { formData, updateFormData, companyId } = useWizard();
  const data = formData.ideEmpregador || {};
  const tpContr = formData.infoContr?.tpContr || '';
  
  const [companies, setCompanies] = useState([]);
  const [selectedCompany, setSelectedCompany] = useState(null);
  
  // ideResp é obrigatório quando tpContr=8, opcional quando tpContr=6
  const showResponsavel = useMemo(() => requiresIdeResp(tpContr), [tpContr]);
  const isIdeRespObrigatorio = useMemo(() => tpContr === '8', [tpContr]);
  
  const token = localStorage.getItem('access_token');
  const headers = { Authorization: `Bearer ${token}` };

  useEffect(() => {
    loadCompanies();
  }, []);

  useEffect(() => {
    if (companyId && companies.length > 0) {
      // Converter companyId para número para comparação (vem como string da URL)
      const numericCompanyId = parseInt(companyId, 10);
      const company = companies.find(c => c.id === numericCompanyId);
      if (company) {
        setSelectedCompany(company);
        const tpInsc = company.tp_insc === 2 ? '2' : '1';
        updateFormData('ideEmpregador', {
          ...data,
          tpInsc,
          nrInsc: company.cnpj
        });
      }
    }
  }, [companyId, companies]);

  const loadCompanies = async () => {
    try {
      const resp = await axios.get(`${API_URL}/api/companies`, { headers, params: { per_page: 100 } });
      setCompanies(resp.data.items);
    } catch (err) {
      console.error('Erro ao carregar empresas:', err);
    }
  };

  const handleCompanySelect = (e) => {
    const id = parseInt(e.target.value);
    const company = companies.find(c => c.id === id);
    setSelectedCompany(company);
    if (company) {
      const tpInsc = company.tp_insc === 2 ? '2' : '1';
      updateFormData('ideEmpregador', {
        ...data,
        tpInsc,
        nrInsc: company.cnpj
      });
    }
  };

  const handleResponsavelChange = (field, value) => {
    const ideResp = data.ideResp || {};
    updateFormData('ideEmpregador', {
      ...data,
      ideResp: { ...ideResp, [field]: value }
    });
  };

  // Limpar ideResp se tpContr mudar e não for mais 6 ou 8
  useEffect(() => {
    if (!showResponsavel && data.ideResp) {
      const { ideResp, ...rest } = data;
      updateFormData('ideEmpregador', rest);
    }
  }, [showResponsavel]);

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
    companyCard: {
      backgroundColor: '#e3f2fd',
      borderRadius: '8px',
      padding: '16px',
      marginBottom: '20px'
    },
    companyName: {
      fontSize: '16px',
      fontWeight: '600',
      color: '#1565c0',
      marginBottom: '8px'
    },
    companyInfo: {
      fontSize: '13px',
      color: '#555'
    },
    checkbox: {
      display: 'flex',
      alignItems: 'center',
      gap: '10px',
      padding: '12px',
      backgroundColor: '#f5f5f5',
      borderRadius: '8px',
      cursor: 'pointer',
      marginBottom: '20px'
    },
    checkboxLabel: {
      fontSize: '14px',
      fontWeight: '500',
      color: '#333'
    }
  };

  return (
    <div>
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📋 Dados do Empregador</h3>

        {/* Seleção de Empresa Cadastrada */}
        <div style={{ ...styles.formGroup, marginBottom: '20px' }}>
          <label style={styles.label}>
            Selecionar Empregador Cadastrado
          </label>
          <select
            style={styles.select}
            value={selectedCompany?.id || ''}
            onChange={handleCompanySelect}
          >
            <option value="">-- Selecione um empregador --</option>
            {companies.map(c => (
              <option key={c.id} value={c.id}>
                {c.tp_insc === 2 ? `${c.nome} (CPF: ${c.cnpj})` : `${c.razao_social || c.nome} (CNPJ: ${c.cnpj})`}
              </option>
            ))}
          </select>
        </div>

        {selectedCompany && (
          <div style={styles.companyCard}>
            <div style={styles.companyName}>
              {selectedCompany.tp_insc === 2 ? `👤 ${selectedCompany.nome}` : `🏢 ${selectedCompany.razao_social || selectedCompany.nome}`}
            </div>
            <div style={styles.companyInfo}>
              {selectedCompany.tp_insc === 2 ? 'CPF' : 'CNPJ'}: {selectedCompany.cnpj}
              {selectedCompany.tp_insc !== 2 && (
                <> | CNAE: {selectedCompany.cod_cnae || 'N/I'} | Nat.Jur: {selectedCompany.nat_jur || 'N/I'}</>
              )}
            </div>
          </div>
        )}

        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              Tipo de Inscrição <span style={styles.required}>*</span>
            </label>
            <select
              style={styles.select}
              value={data.tpInsc || ''}
              onChange={(e) => updateFormData('ideEmpregador', { ...data, tpInsc: e.target.value })}
              required
            >
              <option value="">Selecione...</option>
              <option value="1">1 - CNPJ</option>
              <option value="2">2 - CPF</option>
            </select>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              {data.tpInsc === '2' ? 'CPF' : 'CNPJ'} do Empregador <span style={styles.required}>*</span>
            </label>
            <input
              type="text"
              style={styles.input}
              value={data.nrInsc || ''}
              onChange={(e) => updateFormData('ideEmpregador', { ...data, nrInsc: e.target.value.replace(/\D/g, '') })}
              placeholder={data.tpInsc === '2' ? '11 dígitos' : '14 dígitos'}
              maxLength={data.tpInsc === '2' ? 11 : 14}
              required
            />
          </div>
        </div>
      </div>

      {/* Responsável Indireto - OBRIGATÓRIO quando tpContr=8, OPCIONAL quando tpContr=6 */}
      {showResponsavel && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            🔗 Responsável Indireto {isIdeRespObrigatorio && <span style={styles.required}>*</span>}
            <span style={{ fontSize: '12px', fontWeight: 'normal', color: '#666', marginLeft: '10px' }}>
              ({isIdeRespObrigatorio ? 'Obrigatório para tpContr = 8' : 'Opcional para tpContr = 6'})
            </span>
          </h3>
          
          <div style={{
            backgroundColor: isIdeRespObrigatorio ? '#fff3e0' : '#e3f2fd',
            borderRadius: '8px',
            padding: '16px',
            marginBottom: '20px',
            border: `1px solid ${isIdeRespObrigatorio ? '#ffcc80' : '#90caf9'}`
          }}>
            <span style={{ fontSize: '14px', color: isIdeRespObrigatorio ? '#e65100' : '#1565c0' }}>
              {isIdeRespObrigatorio 
                ? '⚠️ Como o tipo de contrato é "Responsabilidade Indireta", você deve informar os dados do responsável direto pelas verbas.'
                : 'ℹ️ Para TSVE, você pode informar opcionalmente os dados do responsável direto pelas verbas.'}
            </span>
          </div>

          <div style={styles.grid}>
            <div style={styles.formGroup}>
              <label style={styles.label}>Tipo de Inscrição do Responsável {isIdeRespObrigatorio && <span style={styles.required}>*</span>}</label>
              <select
                style={styles.select}
                value={data.ideResp?.tpInsc || ''}
                onChange={(e) => handleResponsavelChange('tpInsc', e.target.value)}
                required={isIdeRespObrigatorio}
              >
                <option value="">Selecione...</option>
                <option value="1">1 - CNPJ</option>
                <option value="2">2 - CPF</option>
              </select>
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>Número de Inscrição {isIdeRespObrigatorio && <span style={styles.required}>*</span>}</label>
              <input
                type="text"
                style={styles.input}
                value={data.ideResp?.nrInsc || ''}
                onChange={(e) => handleResponsavelChange('nrInsc', e.target.value.replace(/\D/g, ''))}
                placeholder="Número do documento"
                maxLength={14}
                required={isIdeRespObrigatorio}
              />
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>Data de Admissão no Responsável Direto {isIdeRespObrigatorio && <span style={styles.required}>*</span>}</label>
              <DateInput
                style={styles.input}
                value={data.ideResp?.dtAdmRespDir || ''}
                onChange={(val) => handleResponsavelChange('dtAdmRespDir', val)}
                required={isIdeRespObrigatorio}
              />
              <span style={styles.hint}>Data de admissão do trabalhador no responsável direto</span>
            </div>

            <div style={styles.formGroup}>
              <label style={styles.label}>Matrícula no Responsável Direto</label>
              <input
                type="text"
                style={styles.input}
                value={data.ideResp?.matRespDir || ''}
                onChange={(e) => handleResponsavelChange('matRespDir', e.target.value)}
                placeholder="Matrícula no responsável direto"
                maxLength={30}
              />
              <span style={styles.hint}>Matrícula atribuída ao trabalhador pelo responsável direto (opcional)</span>
            </div>
          </div>
        </div>
      )}
      
      {/* Alerta se tpContr não foi definido ainda */}
      {!tpContr && (
        <div style={{
          backgroundColor: '#e3f2fd',
          borderRadius: '8px',
          padding: '16px',
          marginTop: '20px',
          border: '1px solid #90caf9'
        }}>
          <span style={{ fontSize: '14px', color: '#1565c0' }}>
            ℹ️ Campos adicionais podem aparecer aqui após você definir o Tipo de Contrato no Step 5.
          </span>
        </div>
      )}
    </div>
  );
}
