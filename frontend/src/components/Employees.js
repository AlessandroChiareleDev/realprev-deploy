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

const formatCurrency = (value) => {
  const num = parseFloat(value);
  if (isNaN(num)) return '';
  return num.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
};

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
  
  // Form state
  const [formData, setFormData] = useState({
    cpf: '',
    nome: '',
    company_id: '',
    matricula: '',
    data_nascimento: '',
    data_admissao: '',
    data_demissao: '',
    cbo: '',
    cargo: '',
    salario: '',
    categoria: '',
    tipo_contrato: '',
    grau_instrucao: '',
    sexo: '',
    estado_civil: '',
    raca_cor: '',
    pis: '',
    ctps: '',
    rg: ''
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
      cpf: '', nome: '', company_id: '', matricula: '', data_nascimento: '',
      data_admissao: '', data_demissao: '', cbo: '', cargo: '', salario: '',
      categoria: '', tipo_contrato: '', grau_instrucao: '', sexo: '',
      estado_civil: '', raca_cor: '', pis: '', ctps: '', rg: ''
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
        data_nascimento: data.data_nascimento || prev.data_nascimento
      }));
      
      setMessage({ 
        type: 'success', 
        text: data.from_cache ? 'Dados carregados do cache SERPRO' : 'Dados obtidos do SERPRO!'
      });
    } catch (err) {
      const detail = err?.response?.data?.detail || 'Erro ao consultar SERPRO';
      setMessage({ type: 'error', text: detail });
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
      company_id: parseInt(formData.company_id),
      salario: formData.salario ? parseFloat(formData.salario) : null,
      categoria: formData.categoria ? parseInt(formData.categoria) : null,
      tipo_contrato: formData.tipo_contrato ? parseInt(formData.tipo_contrato) : null,
      grau_instrucao: formData.grau_instrucao ? parseInt(formData.grau_instrucao) : null,
      estado_civil: formData.estado_civil ? parseInt(formData.estado_civil) : null,
      raca_cor: formData.raca_cor ? parseInt(formData.raca_cor) : null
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
        <div style={{ ...styles.message, ...(message.type === 'success' ? styles.messageSuccess : styles.messageError) }}>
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
              <h3 style={{ marginBottom: '15px', color: '#333' }}>Dados Pessoais</h3>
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
                        {serproLoading ? '...' : 'CPF'}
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
                  <label style={styles.label}>Sexo</label>
                  <select style={styles.inputFull} name="sexo" value={formData.sexo} onChange={handleInputChange}>
                    <option value="">Selecione...</option>
                    <option value="M">Masculino</option>
                    <option value="F">Feminino</option>
                  </select>
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Estado Civil</label>
                  <select style={styles.inputFull} name="estado_civil" value={formData.estado_civil} onChange={handleInputChange}>
                    <option value="">Selecione...</option>
                    <option value="1">Solteiro(a)</option>
                    <option value="2">Casado(a)</option>
                    <option value="3">Divorciado(a)</option>
                    <option value="4">Separado(a)</option>
                    <option value="5">Viúvo(a)</option>
                    <option value="6">União Estável</option>
                  </select>
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Grau de Instrucao</label>
                  <select style={styles.inputFull} name="grau_instrucao" value={formData.grau_instrucao} onChange={handleInputChange}>
                    <option value="">Selecione...</option>
                    <option value="1">Analfabeto</option>
                    <option value="2">Ate 5o ano incompleto</option>
                    <option value="3">5o ano completo</option>
                    <option value="4">6o ao 9o ano incompleto</option>
                    <option value="5">Fundamental completo</option>
                    <option value="6">Medio incompleto</option>
                    <option value="7">Medio completo</option>
                    <option value="8">Superior incompleto</option>
                    <option value="9">Superior completo</option>
                    <option value="10">Pos-graduacao</option>
                    <option value="11">Mestrado</option>
                    <option value="12">Doutorado</option>
                  </select>
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Raça/Cor</label>
                  <select style={styles.inputFull} name="raca_cor" value={formData.raca_cor} onChange={handleInputChange}>
                    <option value="">Selecione...</option>
                    <option value="1">Branca</option>
                    <option value="2">Preta</option>
                    <option value="3">Parda</option>
                    <option value="4">Amarela</option>
                    <option value="5">Indígena</option>
                    <option value="6">Não informado</option>
                  </select>
                </div>
              </div>

              <h3 style={{ marginTop: '20px', marginBottom: '15px', color: '#333' }}>Documentos</h3>
              <div style={styles.formGrid}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>PIS/PASEP</label>
                  <input style={styles.inputFull} name="pis" value={formData.pis} onChange={handleInputChange} maxLength={11} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>CTPS</label>
                  <input style={styles.inputFull} name="ctps" value={formData.ctps} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>RG</label>
                  <input style={styles.inputFull} name="rg" value={formData.rg} onChange={handleInputChange} />
                </div>
              </div>

              <h3 style={{ marginTop: '20px', marginBottom: '15px', color: '#333' }}>Dados do Contrato</h3>
              <div style={styles.formGrid}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Empresa *</label>
                  <select style={styles.inputFull} name="company_id" value={formData.company_id} onChange={handleInputChange} required>
                    <option value="">Selecione a empresa...</option>
                    {companies.map(c => (
                      <option key={c.id} value={c.id}>{c.razao_social}</option>
                    ))}
                  </select>
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Matrícula</label>
                  <input style={styles.inputFull} name="matricula" value={formData.matricula} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Data de Admissão</label>
                  <input style={styles.inputFull} type="date" name="data_admissao" value={formData.data_admissao} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Data de Demissão</label>
                  <input style={styles.inputFull} type="date" name="data_demissao" value={formData.data_demissao} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>CBO</label>
                  <input style={styles.inputFull} name="cbo" value={formData.cbo} onChange={handleInputChange} maxLength={6} placeholder="000000" />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Cargo</label>
                  <input style={styles.inputFull} name="cargo" value={formData.cargo} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Salário</label>
                  <input style={styles.inputFull} type="number" step="0.01" name="salario" value={formData.salario} onChange={handleInputChange} placeholder="0.00" />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Categoria eSocial</label>
                  <select style={styles.inputFull} name="categoria" value={formData.categoria} onChange={handleInputChange}>
                    <option value="">Selecione...</option>
                    <option value="101">101 - Empregado geral</option>
                    <option value="102">102 - Empregado rural</option>
                    <option value="103">103 - Empregado aprendiz</option>
                    <option value="104">104 - Empregado doméstico</option>
                    <option value="105">105 - Empregado contrato a termo</option>
                    <option value="106">106 - Trabalhador temporário</option>
                    <option value="111">111 - Empregado intermitente</option>
                    <option value="201">201 - Trabalhador avulso portuário</option>
                    <option value="202">202 - Trabalhador avulso não portuário</option>
                    <option value="301">301 - Servidor público estatutário</option>
                    <option value="721">721 - Contrib. individual - autônomo</option>
                    <option value="722">722 - Contrib. individual - transportador</option>
                    <option value="723">723 - Contrib. individual - cooperado</option>
                    <option value="901">901 - Estagiário</option>
                  </select>
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Tipo de Contrato</label>
                  <select style={styles.inputFull} name="tipo_contrato" value={formData.tipo_contrato} onChange={handleInputChange}>
                    <option value="">Selecione...</option>
                    <option value="1">1 - Prazo indeterminado</option>
                    <option value="2">2 - Prazo determinado</option>
                    <option value="3">3 - Prazo determinado - obra certa</option>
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
