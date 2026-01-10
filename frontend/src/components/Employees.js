import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

// Formatação de CPF
const formatCPF = (value) => {
  const digits = value.replace(/\D/g, '').slice(0, 11);
  return digits
    .replace(/(\d{3})(\d)/, '$1.$2')
    .replace(/(\d{3})(\d)/, '$1.$2')
    .replace(/(\d{3})(\d{1,2})$/, '$1-$2');
};

const unformatCPF = (value) => value.replace(/\D/g, '');

export default function Employees() {
  const [employees, setEmployees] = useState([]);
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [search, setSearch] = useState('');
  const [filterCompany, setFilterCompany] = useState('');
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [editingEmployee, setEditingEmployee] = useState(null);
  const [serproLoading, setSerproLoading] = useState(false);
  
  // Form state - apenas campos essenciais
  const [formData, setFormData] = useState({
    cpf: '',
    nome: '',
    company_id: '',
    data_nascimento: ''
  });

  // Função para obter headers com token atualizado
  const getHeaders = () => {
    const token = localStorage.getItem('access_token');
    return { Authorization: `Bearer ${token}` };
  };

  const loadCompanies = useCallback(async () => {
    try {
      const resp = await axios.get(`${API_URL}/api/companies`, { headers: getHeaders(), params: { per_page: 100 } });
      setCompanies(resp.data.items);
    } catch (err) {
      console.error('Erro ao carregar empresas:', err);
    }
  }, []);

  const loadEmployees = useCallback(async () => {
    setLoading(true);
    try {
      const params = { page, per_page: 10 };
      if (search) params.search = search;
      if (filterCompany) params.company_id = filterCompany;
      
      const resp = await axios.get(`${API_URL}/api/employees`, { headers: getHeaders(), params });
      setEmployees(resp.data.items);
      setTotalPages(Math.ceil(resp.data.total / 10));
    } catch (err) {
      setMessage({ type: 'error', text: 'Erro ao carregar funcionários' });
    } finally {
      setLoading(false);
    }
  }, [page, search, filterCompany]);

  useEffect(() => {
    loadCompanies();
  }, [loadCompanies]);

  useEffect(() => {
    loadEmployees();
  }, [loadEmployees]);

  const resetForm = () => {
    setFormData({
      cpf: '', nome: '', company_id: '', data_nascimento: ''
    });
    setEditingEmployee(null);
    setShowForm(false);
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    if (name === 'cpf') {
      setFormData(prev => ({ ...prev, [name]: formatCPF(value) }));
    } else {
      setFormData(prev => ({ ...prev, [name]: value }));
    }
  };

  // Converte data SERPRO (ddMMyyyy) para formato HTML (yyyy-MM-dd)
  const formatSerproDate = (dateStr) => {
    if (!dateStr) return '';
    // Se já está no formato correto yyyy-MM-dd
    if (dateStr.includes('-') && dateStr.length === 10) return dateStr;
    // Formato SERPRO: ddMMyyyy (8 dígitos)
    if (dateStr.length === 8) {
      const day = dateStr.substring(0, 2);
      const month = dateStr.substring(2, 4);
      const year = dateStr.substring(4, 8);
      return `${year}-${month}-${day}`;
    }
    return dateStr;
  };

  const consultarSerpro = async () => {
    const cpf = unformatCPF(formData.cpf);
    if (cpf.length !== 11) {
      setMessage({ type: 'error', text: 'CPF deve ter 11 dígitos' });
      return;
    }
    
    setSerproLoading(true);
    setMessage({ type: '', text: '' });
    
    try {
      const resp = await axios.get(`${API_URL}/api/serpro/cpf/${cpf}`, { headers: getHeaders() });
      const data = resp.data;
      
      setFormData(prev => ({
        ...prev,
        nome: data.nome || prev.nome,
        data_nascimento: formatSerproDate(data.data_nascimento) || prev.data_nascimento
      }));
      
      setMessage({ 
        type: 'success', 
        text: data.from_cache ? 'Dados carregados do cache SERPRO' : 'Dados obtidos do SERPRO!'
      });
    } catch (err) {
      const detail = err?.response?.data?.detail || 'Erro ao consultar SERPRO';
      // Se CPF não encontrado, mostrar aviso mas permitir continuar
      if (err?.response?.status === 404) {
        setMessage({ type: 'warning', text: '⚠️ CPF não encontrado no SERPRO. Preencha os dados manualmente.' });
      } else {
        setMessage({ type: 'error', text: detail });
      }
    } finally {
      setSerproLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage({ type: '', text: '' });
    
    if (!formData.company_id) {
      setMessage({ type: 'error', text: 'Selecione uma empresa' });
      return;
    }
    
    const payload = {
      ...formData,
      cpf: unformatCPF(formData.cpf),
      company_id: parseInt(formData.company_id)
    };
    
    // Remove empty strings
    Object.keys(payload).forEach(key => {
      if (payload[key] === '') payload[key] = null;
    });
    
    try {
      if (editingEmployee) {
        await axios.put(`${API_URL}/api/employees/${editingEmployee.id}`, payload, { headers: getHeaders() });
        setMessage({ type: 'success', text: 'Funcionário atualizado com sucesso!' });
      } else {
        await axios.post(`${API_URL}/api/employees`, payload, { headers: getHeaders() });
        setMessage({ type: 'success', text: 'Funcionário criado com sucesso!' });
      }
      resetForm();
      loadEmployees();
    } catch (err) {
      const detail = err?.response?.data?.detail || 'Erro ao salvar funcionário';
      setMessage({ type: 'error', text: detail });
    }
  };

  const handleEdit = (employee) => {
    setEditingEmployee(employee);
    setFormData({
      cpf: formatCPF(employee.cpf),
      nome: employee.nome || '',
      company_id: employee.company_id?.toString() || '',
      matricula: employee.matricula || '',
      data_nascimento: employee.data_nascimento || '',
      data_admissao: employee.data_admissao || '',
      data_demissao: employee.data_demissao || '',
      cbo: employee.cbo || '',
      cargo: employee.cargo || '',
      salario: employee.salario?.toString() || '',
      categoria: employee.categoria?.toString() || '',
      tipo_contrato: employee.tipo_contrato?.toString() || '',
      grau_instrucao: employee.grau_instrucao?.toString() || '',
      sexo: employee.sexo || '',
      estado_civil: employee.estado_civil?.toString() || '',
      raca_cor: employee.raca_cor?.toString() || '',
      pis: employee.pis || '',
      ctps: employee.ctps || '',
      rg: employee.rg || ''
    });
    setShowForm(true);
  };

  const handleDelete = async (employee) => {
    if (!window.confirm(`Excluir funcionário ${employee.nome}?`)) return;
    
    try {
      await axios.delete(`${API_URL}/api/employees/${employee.id}`, { headers: getHeaders() });
      setMessage({ type: 'success', text: 'Funcionário excluído com sucesso!' });
      loadEmployees();
    } catch (err) {
      const detail = err?.response?.data?.detail || 'Erro ao excluir funcionário';
      setMessage({ type: 'error', text: detail });
    }
  };

  const getCompanyName = (companyId) => {
    const company = companies.find(c => c.id === companyId);
    return company ? company.razao_social : '-';
  };

  const styles = {
    container: { padding: '20px', maxWidth: '1400px', margin: '0 auto' },
    header: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' },
    title: { fontSize: '24px', fontWeight: 'bold', color: '#333' },
    button: { padding: '10px 20px', backgroundColor: '#007bff', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
    buttonSecondary: { padding: '10px 20px', backgroundColor: '#6c757d', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', marginLeft: '10px' },
    buttonSuccess: { padding: '10px 20px', backgroundColor: '#28a745', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
    buttonDanger: { padding: '8px 12px', backgroundColor: '#dc3545', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', marginLeft: '5px' },
    buttonSmall: { padding: '6px 12px', backgroundColor: '#007bff', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
    filterBox: { display: 'flex', gap: '10px', marginBottom: '20px', flexWrap: 'wrap' },
    input: { padding: '10px', border: '1px solid #ddd', borderRadius: '4px', fontSize: '14px' },
    inputFull: { padding: '10px', border: '1px solid #ddd', borderRadius: '4px', fontSize: '14px', width: '100%' },
    select: { padding: '10px', border: '1px solid #ddd', borderRadius: '4px', fontSize: '14px', minWidth: '200px' },
    table: { width: '100%', borderCollapse: 'collapse', marginTop: '10px' },
    th: { padding: '12px', backgroundColor: '#f8f9fa', borderBottom: '2px solid #dee2e6', textAlign: 'left', fontSize: '13px' },
    td: { padding: '12px', borderBottom: '1px solid #dee2e6', fontSize: '13px' },
    message: { padding: '10px', borderRadius: '4px', marginBottom: '15px' },
    messageSuccess: { backgroundColor: '#d4edda', color: '#155724' },
    messageError: { backgroundColor: '#f8d7da', color: '#721c24' },
    messageWarning: { backgroundColor: '#fff3cd', color: '#856404' },
    formGrid: { display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '15px', marginBottom: '20px' },
    formGroup: { display: 'flex', flexDirection: 'column' },
    label: { marginBottom: '5px', fontWeight: '500', color: '#555', fontSize: '13px' },
    pagination: { display: 'flex', justifyContent: 'center', gap: '10px', marginTop: '20px' },
    modal: { position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', justifyContent: 'center', alignItems: 'center', zIndex: 1000 },
    modalContent: { backgroundColor: 'white', padding: '30px', borderRadius: '8px', width: '95%', maxWidth: '1000px', maxHeight: '90vh', overflow: 'auto' },
    serproBtn: { padding: '10px 15px', backgroundColor: '#17a2b8', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
    badge: { padding: '4px 8px', borderRadius: '4px', fontSize: '11px', backgroundColor: '#28a745', color: 'white' }
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h1 style={styles.title}>Cadastro de Funcionarios</h1>
        <button style={styles.button} onClick={() => { resetForm(); setShowForm(true); }}>
          + Novo Funcionario
        </button>
      </div>

      {message.text && (
        <div style={{ 
          ...styles.message, 
          ...(message.type === 'success' ? styles.messageSuccess : 
              message.type === 'warning' ? styles.messageWarning : 
              styles.messageError) 
        }}>
          {message.text}
        </div>
      )}

      <div style={styles.filterBox}>
        <input
          style={{ ...styles.input, flex: 1, minWidth: '200px' }}
          placeholder="Buscar por CPF, Nome ou Matrícula..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && loadEmployees()}
        />
        <select 
          style={styles.select} 
          value={filterCompany} 
          onChange={(e) => { setFilterCompany(e.target.value); setPage(1); }}
        >
          <option value="">Todas as empresas</option>
          {companies.map(c => (
            <option key={c.id} value={c.id}>{c.razao_social}</option>
          ))}
        </select>
        <button style={styles.button} onClick={() => { setPage(1); loadEmployees(); }}>
          Buscar
        </button>
      </div>

      {loading ? (
        <p>Carregando...</p>
      ) : (
        <>
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>CPF</th>
                <th style={styles.th}>Nome</th>
                <th style={styles.th}>Empresa</th>
                <th style={styles.th}>Matrícula</th>
                <th style={styles.th}>Cargo</th>
                <th style={styles.th}>Admissão</th>
                <th style={styles.th}>Salário</th>
                <th style={styles.th}>SERPRO</th>
                <th style={styles.th}>Ações</th>
              </tr>
            </thead>
            <tbody>
              {employees.map(emp => (
                <tr key={emp.id}>
                  <td style={styles.td}>{formatCPF(emp.cpf)}</td>
                  <td style={styles.td}>{emp.nome}</td>
                  <td style={styles.td}>{getCompanyName(emp.company_id)}</td>
                  <td style={styles.td}>{emp.matricula || '-'}</td>
                  <td style={styles.td}>{emp.cargo || '-'}</td>
                  <td style={styles.td}>{emp.data_admissao || '-'}</td>
                  <td style={styles.td}>{emp.salario ? formatCurrency(emp.salario) : '-'}</td>
                  <td style={styles.td}>
                    {emp.serpro_data && <span style={styles.badge}>OK</span>}
                  </td>
                  <td style={styles.td}>
                    <button style={styles.buttonSmall} onClick={() => handleEdit(emp)}>Editar</button>
                    <button style={styles.buttonDanger} onClick={() => handleDelete(emp)}>Excluir</button>
                  </td>
                </tr>
              ))}
              {employees.length === 0 && (
                <tr><td colSpan={9} style={{ ...styles.td, textAlign: 'center' }}>Nenhum funcionário encontrado</td></tr>
              )}
            </tbody>
          </table>

          <div style={styles.pagination}>
            <button style={styles.buttonSmall} disabled={page <= 1} onClick={() => setPage(p => p - 1)}>
              Anterior
            </button>
            <span>Pagina {page} de {totalPages}</span>
            <button style={styles.buttonSmall} disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}>
              Proxima
            </button>
          </div>
        </>
      )}

      {/* Modal de Formulário */}
      {showForm && (
        <div style={styles.modal}>
          <div style={styles.modalContent}>
            <h2>{editingEmployee ? 'Editar Funcionário' : 'Novo Funcionário'}</h2>
            
            <form onSubmit={handleSubmit}>
              <div style={styles.formGrid}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>CPF *</label>
                  <div style={{ display: 'flex', gap: '10px' }}>
                    <input
                      style={{ ...styles.input, flex: 1 }}
                      name="cpf"
                      value={formData.cpf}
                      onChange={handleInputChange}
                      placeholder="000.000.000-00"
                      disabled={!!editingEmployee}
                      required
                    />
                    {!editingEmployee && (
                      <button 
                        type="button" 
                        style={styles.serproBtn} 
                        onClick={consultarSerpro}
                        disabled={serproLoading}
                      >
                        {serproLoading ? '...' : '🔍 SERPRO'}
                      </button>
                    )}
                  </div>
                </div>
                
                <div style={{ ...styles.formGroup, gridColumn: 'span 2' }}>
                  <label style={styles.label}>Nome Completo *</label>
                  <input style={styles.inputFull} name="nome" value={formData.nome} onChange={handleInputChange} required />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Data de Nascimento</label>
                  <input style={styles.inputFull} type="date" name="data_nascimento" value={formData.data_nascimento} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Empresa *</label>
                  <select style={styles.inputFull} name="company_id" value={formData.company_id} onChange={handleInputChange} required>
                    <option value="">Selecione a empresa...</option>
                    {companies.map(c => (
                      <option key={c.id} value={c.id}>{c.razao_social || c.nome_fantasia || `CNPJ ${c.cnpj}`}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div style={{ marginTop: '30px', display: 'flex', gap: '10px' }}>
                <button type="submit" style={styles.buttonSuccess}>
                  {editingEmployee ? 'Atualizar' : 'Salvar'}
                </button>
                <button type="button" style={styles.buttonSecondary} onClick={resetForm}>
                  Cancelar
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
