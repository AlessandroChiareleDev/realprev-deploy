import React, { useState, useEffect } from 'react';
import { useWizard } from './WizardContext';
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
 * Step 4: Informações do Trabalhador S-2500
 */
export default function Step4WorkerInfo() {
  const { formData, updateFormData, companyId, employeeId } = useWizard();
  const data = formData.ideTrab || {};
  const [employees, setEmployees] = useState([]);
  const [selectedEmployee, setSelectedEmployee] = useState(null);
  const [serproLoading, setSerproLoading] = useState(false);
  const [message, setMessage] = useState('');
  
  const token = localStorage.getItem('access_token');
  const headers = { Authorization: `Bearer ${token}` };

  useEffect(() => {
    if (companyId) {
      loadEmployees();
    }
  }, [companyId]);

  useEffect(() => {
    if (employeeId && employees.length > 0) {
      // Converter employeeId para número para comparação (vem como string da URL)
      const numericEmployeeId = parseInt(employeeId, 10);
      const emp = employees.find(e => e.id === numericEmployeeId);
      
      // ✅ FIX: Não sobrescrever dados se já existem (vindos do processo ou SERPRO)
      // Apenas preencher se os campos estiverem vazios
      if (emp && !data.cpfTrab && !data.nmTrab) {
        selectEmployee(emp);
      } else if (emp) {
        // Apenas setar o selectedEmployee para UI, sem sobrescrever dados
        setSelectedEmployee(emp);
      }
    }
  }, [employeeId, employees]);

  const loadEmployees = async () => {
    try {
      const resp = await axios.get(`${API_URL}/api/employees`, { 
        headers, 
        params: { company_id: companyId, per_page: 100 } 
      });
      setEmployees(resp.data.items);
    } catch (err) {
      console.error('Erro ao carregar funcionários:', err);
    }
  };

  const selectEmployee = (emp) => {
    setSelectedEmployee(emp);
    updateFormData('ideTrab', {
      ...data,
      cpfTrab: emp.cpf,
      // ✅ FIX: Preservar nmTrab se já existir (dados SERPRO ou editados)
      nmTrab: data.nmTrab || emp.nome,
      // ✅ FIX: Preservar dtNascto se já existir (dados SERPRO ou editados)
      dtNascto: data.dtNascto || emp.data_nascimento || ''
    });
  };

  const handleEmployeeSelect = (e) => {
    const id = parseInt(e.target.value);
    const emp = employees.find(e => e.id === id);
    if (emp) {
      selectEmployee(emp);
    }
  };

  const consultarSerpro = async () => {
    const cpf = (data.cpfTrab || '').replace(/\D/g, '');
    if (cpf.length !== 11) {
      setMessage('CPF deve ter 11 dígitos');
      return;
    }
    
    setSerproLoading(true);
    setMessage('');
    
    try {
      const resp = await axios.get(`${API_URL}/api/serpro/cpf/${cpf}`, { headers });
      const result = resp.data;
      
      console.log('📡 Resposta SERPRO recebida:', result);
      
      const updatedData = {
        ...data,
        nmTrab: result.nome || data.nmTrab,
        dtNascto: result.data_nascimento || data.dtNascto
      };
      
      console.log('✅ Atualizando ideTrab com dados SERPRO:', updatedData);
      updateFormData('ideTrab', updatedData);
      
      setMessage(result.from_cache ? '✓ Dados do cache SERPRO' : '✓ Dados SERPRO obtidos!');
    } catch (err) {
      console.error('❌ Erro ao consultar SERPRO:', err);
      setMessage('Erro ao consultar SERPRO');
    } finally {
      setSerproLoading(false);
    }
  };

  const formatCPF = (value) => {
    const digits = value.replace(/\D/g, '').slice(0, 11);
    return digits
      .replace(/(\d{3})(\d)/, '$1.$2')
      .replace(/(\d{3})(\d)/, '$1.$2')
      .replace(/(\d{3})(\d{1,2})$/, '$1-$2');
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
    employeeCard: {
      backgroundColor: '#e8f5e9',
      borderRadius: '8px',
      padding: '16px',
      marginBottom: '20px'
    },
    employeeName: {
      fontSize: '16px',
      fontWeight: '600',
      color: '#2e7d32',
      marginBottom: '8px'
    },
    employeeInfo: {
      fontSize: '13px',
      color: '#555'
    },
    buttonRow: {
      display: 'flex',
      gap: '10px',
      alignItems: 'center'
    },
    serproBtn: {
      padding: '12px 16px',
      backgroundColor: '#17a2b8',
      color: 'white',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '14px',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    message: {
      padding: '10px',
      borderRadius: '4px',
      marginTop: '10px',
      fontSize: '13px'
    },
    messageSuccess: {
      backgroundColor: '#d4edda',
      color: '#155724'
    },
    messageError: {
      backgroundColor: '#f8d7da',
      color: '#721c24'
    },
    privacyBox: {
      backgroundColor: '#e3f2fd',
      borderRadius: '8px',
      padding: '16px',
      marginTop: '20px',
      display: 'flex',
      gap: '12px'
    }
  };

  return (
    <div>
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>👤 Dados do Trabalhador</h3>

        {/* Seleção de Funcionário Cadastrado */}
        {companyId && employees.length > 0 && (
          <div style={{ ...styles.formGroup, marginBottom: '20px' }}>
            <label style={styles.label}>
              Selecionar Funcionário Cadastrado
            </label>
            <select
              style={styles.select}
              value={selectedEmployee?.id || ''}
              onChange={handleEmployeeSelect}
            >
              <option value="">-- Selecione um funcionário --</option>
              {employees.map(e => (
                <option key={e.id} value={e.id}>
                  {e.nome} ({formatCPF(e.cpf)})
                </option>
              ))}
            </select>
          </div>
        )}

        {selectedEmployee && (
          <div style={styles.employeeCard}>
            <div style={styles.employeeName}>{selectedEmployee.nome}</div>
            <div style={styles.employeeInfo}>
              CPF: {formatCPF(selectedEmployee.cpf)} | 
              Matrícula: {selectedEmployee.matricula || 'N/I'} | 
              Cargo: {selectedEmployee.cargo || 'N/I'}
            </div>
          </div>
        )}

        <div style={styles.grid}>
          <div style={styles.formGroup}>
            <label style={styles.label}>
              CPF do Trabalhador <span style={styles.required}>*</span>
            </label>
            <div style={styles.buttonRow}>
              <input
                type="text"
                style={{ ...styles.input, flex: 1 }}
                value={data.cpfTrab || ''}
                onChange={(e) => updateFormData('ideTrab', { ...data, cpfTrab: e.target.value.replace(/\D/g, '').slice(0, 11) })}
                placeholder="11 dígitos"
                maxLength={11}
                required
              />
              <button 
                type="button"
                style={styles.serproBtn}
                onClick={consultarSerpro}
                disabled={serproLoading}
              >
                {serproLoading ? '...' : '🔍 SERPRO'}
              </button>
            </div>
            <span style={styles.hint}>Apenas números, sem pontos ou traços</span>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Nome Completo <span style={styles.required}>*</span>
            </label>
            <input
              type="text"
              style={styles.input}
              value={data.nmTrab || ''}
              onChange={(e) => updateFormData('ideTrab', { ...data, nmTrab: e.target.value })}
              placeholder="Nome completo do trabalhador"
              required
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Data de Nascimento <span style={styles.required}>*</span>
            </label>
            <DateInput
              style={styles.input}
              value={data.dtNascto || ''}
              onChange={(val) => updateFormData('ideTrab', { ...data, dtNascto: val })}
              required
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>
              Sequencial do Trabalhador <span style={styles.required}>*</span>
            </label>
            <input
              type="number"
              style={styles.input}
              min={1}
              max={999}
              value={data.ideSeqTrab || '1'}
              onChange={(e) => updateFormData('ideTrab', { ...data, ideSeqTrab: e.target.value })}
              placeholder="1-999"
              required
            />
            <span style={styles.hint}>Número sequencial único por processo (1-999)</span>
          </div>
        </div>

        {message && (
          <div style={{
            ...styles.message,
            ...(message.includes('✓') ? styles.messageSuccess : styles.messageError)
          }}>
            {message}
          </div>
        )}

        <div style={styles.privacyBox}>
          <span style={{ fontSize: '20px' }}>🔒</span>
          <div>
            <p style={{ fontSize: '14px', fontWeight: '500', color: '#1565c0', margin: 0 }}>
              Privacidade
            </p>
            <p style={{ fontSize: '13px', color: '#555', margin: '4px 0 0 0' }}>
              Os dados pessoais são tratados conforme a LGPD e enviados de forma segura ao eSocial.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
