import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

// Formatação de CPF
const formatCPF = (value) => {
  if (!value) return '';
  const digits = value.replace(/\D/g, '').slice(0, 11);
  return digits
    .replace(/(\d{3})(\d)/, '$1.$2')
    .replace(/(\d{3})(\d)/, '$1.$2')
    .replace(/(\d{3})(\d{1,2})$/, '$1-$2');
};

const unformatCPF = (value) => value ? value.replace(/\D/g, '') : '';

// Formatação de CNPJ
const formatCNPJ = (value) => {
  if (!value) return '';
  const digits = value.replace(/\D/g, '').slice(0, 14);
  return digits
    .replace(/^(\d{2})(\d)/, '$1.$2')
    .replace(/^(\d{2})\.(\d{3})(\d)/, '$1.$2.$3')
    .replace(/\.(\d{3})(\d)/, '.$1/$2')
    .replace(/(\d{4})(\d)/, '$1-$2');
};

export default function Employees() {
  const navigate = useNavigate();
  const { companyId } = useParams(); // Pega empresa da URL se houver
  
  const [companies, setCompanies] = useState([]);
  const [selectedCompany, setSelectedCompany] = useState(null);
  const [employees, setEmployees] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [showForm, setShowForm] = useState(false);
  const [editingEmployee, setEditingEmployee] = useState(null);
  const [serproLoading, setSerproLoading] = useState(false);
  
  // Dados do CAEPF
  const [caepfData, setCaepfData] = useState(null);
  const [caepfLoading, setCaepfLoading] = useState(false);
  
  // Form state
  const [formData, setFormData] = useState({
    cpf: '',
    nome: '',
    data_nascimento: ''
  });

  // Modal de rascunhos S-2500/S-2501
  const [showDraftsModal, setShowDraftsModal] = useState(false);
  const [draftsModalType, setDraftsModalType] = useState(''); // 's2500' ou 's2501'
  const [drafts, setDrafts] = useState([]);
  const [loadingDrafts, setLoadingDrafts] = useState(false);
  const [selectedEmployeeForDraft, setSelectedEmployeeForDraft] = useState(null);

  const getHeaders = () => {
    const token = localStorage.getItem('access_token');
    return { Authorization: `Bearer ${token}` };
  };

  // Carregar empresas
  const loadCompanies = useCallback(async () => {
    setLoading(true);
    try {
      const resp = await axios.get(`${API_URL}/api/companies`, { 
        headers: getHeaders(), 
        params: { per_page: 100 } 
      });
      setCompanies(resp.data.items);
      
      // Se tem companyId na URL, selecionar essa empresa
      if (companyId) {
        const company = resp.data.items.find(c => c.id === parseInt(companyId));
        if (company) {
          setSelectedCompany(company);
        }
      }
    } catch (err) {
      setMessage({ type: 'error', text: 'Erro ao carregar empresas' });
    } finally {
      setLoading(false);
    }
  }, [companyId]);

  // Carregar funcionários de uma empresa
  const loadEmployees = useCallback(async (companyIdParam) => {
    if (!companyIdParam) return;
    setLoading(true);
    try {
      const resp = await axios.get(`${API_URL}/api/employees`, { 
        headers: getHeaders(), 
        params: { company_id: companyIdParam, per_page: 100 } 
      });
      setEmployees(resp.data.items);
    } catch (err) {
      setMessage({ type: 'error', text: 'Erro ao carregar funcionários' });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadCompanies();
  }, [loadCompanies]);

  useEffect(() => {
    if (selectedCompany) {
      loadEmployees(selectedCompany.id);
      // Atualizar URL
      navigate(`/employees/company/${selectedCompany.id}`, { replace: true });
    }
  }, [selectedCompany, loadEmployees, navigate]);

  // Selecionar empresa
  const handleSelectCompany = (company) => {
    setSelectedCompany(company);
    setEmployees([]);
    setMessage({ type: '', text: '' });
  };

  // Voltar para lista de empresas
  const handleBackToCompanies = () => {
    setSelectedCompany(null);
    setEmployees([]);
    navigate('/employees', { replace: true });
  };

  // Converter data SERPRO (ddMMyyyy) para formato HTML (yyyy-MM-dd)
  const formatSerproDate = (dateStr) => {
    if (!dateStr) return '';
    if (dateStr.includes('-') && dateStr.length === 10) return dateStr;
    if (dateStr.length === 8) {
      const day = dateStr.substring(0, 2);
      const month = dateStr.substring(2, 4);
      const year = dateStr.substring(4, 8);
      return `${year}-${month}-${day}`;
    }
    return dateStr;
  };

  // Consultar SERPRO
  const consultarSerpro = async () => {
    const cpf = unformatCPF(formData.cpf);
    if (cpf.length !== 11) {
      setMessage({ type: 'error', text: 'CPF deve ter 11 dígitos' });
      return;
    }
    
    setSerproLoading(true);
    setCaepfData(null);
    setMessage({ type: '', text: '' });
    
    try {
      // 1. Consultar dados básicos do CPF
      const resp = await axios.get(`${API_URL}/api/serpro/cpf/${cpf}`, { headers: getHeaders() });
      const data = resp.data;
      
      setFormData(prev => ({
        ...prev,
        nome: data.nome || prev.nome,
        data_nascimento: formatSerproDate(data.data_nascimento) || prev.data_nascimento
      }));
      
      setMessage({ 
        type: 'success', 
        text: data.from_cache ? '✅ Dados do cache SERPRO' : '✅ Dados obtidos do SERPRO!'
      });
      
      // 2. Consultar CAEPF em paralelo
      try {
        setCaepfLoading(true);
        const caepfResp = await axios.get(`${API_URL}/api/serpro/caepf/${cpf}`, { 
          headers: getHeaders(),
          params: { company_id: selectedCompany?.id }
        });
        setCaepfData(caepfResp.data);
      } catch (caepfErr) {
        console.warn('Erro ao consultar CAEPF:', caepfErr);
        // Não bloqueia o fluxo principal
      } finally {
        setCaepfLoading(false);
      }
      
    } catch (err) {
      if (err?.response?.status === 404) {
        setMessage({ type: 'warning', text: '⚠️ CPF não encontrado no SERPRO. Preencha manualmente.' });
      } else {
        setMessage({ type: 'error', text: err?.response?.data?.detail || 'Erro ao consultar SERPRO' });
      }
    } finally {
      setSerproLoading(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    if (name === 'cpf') {
      setFormData(prev => ({ ...prev, [name]: formatCPF(value) }));
    } else {
      setFormData(prev => ({ ...prev, [name]: value }));
    }
  };

  const resetForm = () => {
    setFormData({ cpf: '', nome: '', data_nascimento: '' });
    setCaepfData(null);
    setEditingEmployee(null);
    setShowForm(false);
  };

  // Salvar funcionário
  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage({ type: '', text: '' });
    
    const payload = {
      cpf: unformatCPF(formData.cpf),
      nome: formData.nome,
      data_nascimento: formData.data_nascimento || null,
      company_id: selectedCompany.id,
      // Incluir dados do CAEPF se foram consultados
      tem_caepf: caepfData?.tem_inscricao ?? null,
      caepf_numero: caepfData?.inscricoes?.[0]?.numeroInscricao ?? null,
      caepf_tipo: caepfData?.inscricoes?.[0]?.tipoInscricao ?? null
    };
    
    try {
      if (editingEmployee) {
        await axios.put(`${API_URL}/api/employees/${editingEmployee.id}`, payload, { headers: getHeaders() });
        setMessage({ type: 'success', text: '✅ Funcionário atualizado!' });
      } else {
        await axios.post(`${API_URL}/api/employees`, payload, { headers: getHeaders() });
        setMessage({ type: 'success', text: '✅ Funcionário cadastrado!' });
      }
      resetForm();
      loadEmployees(selectedCompany.id);
    } catch (err) {
      setMessage({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar funcionário' });
    }
  };

  const handleEdit = (emp) => {
    setEditingEmployee(emp);
    setFormData({
      cpf: formatCPF(emp.cpf),
      nome: emp.nome || '',
      data_nascimento: emp.data_nascimento || ''
    });
    setShowForm(true);
  };

  const handleDelete = async (emp) => {
    if (!window.confirm(`Excluir funcionário ${emp.nome}?`)) return;
    
    try {
      await axios.delete(`${API_URL}/api/employees/${emp.id}`, { headers: getHeaders() });
      setMessage({ type: 'success', text: '✅ Funcionário excluído!' });
      loadEmployees(selectedCompany.id);
    } catch (err) {
      setMessage({ type: 'error', text: err?.response?.data?.detail || 'Erro ao excluir' });
    }
  };

  // Carregar rascunhos S-2500 de um funcionário (usado pelo S-2501 que precisa do modal)
  const loadDraftsForEmployee = async (emp, type) => {
    setLoadingDrafts(true);
    setSelectedEmployeeForDraft(emp);
    setDraftsModalType(type);
    setShowDraftsModal(true);
    
    try {
      // Filtrar por company_id E employee_id para garantir isolamento por empresa
      const resp = await axios.get(`${API_URL}/api/s2500/drafts`, { 
        headers: getHeaders(),
        params: { 
          company_id: selectedCompany.id,
          employee_id: emp.id
        }
      });
      setDrafts(resp.data.drafts || []);
    } catch (err) {
      console.error('Erro ao carregar rascunhos:', err);
      setDrafts([]);
    } finally {
      setLoadingDrafts(false);
    }
  };

  // Iniciar processo S-2500 - VAI DIRETO para o wizard (último rascunho ou novo)
  const handleStartS2500 = async (emp) => {
    // Ir direto para o wizard - busca rápida para ver se tem rascunho DESTA EMPRESA
    try {
      const resp = await axios.get(`${API_URL}/api/s2500/drafts`, { 
        headers: getHeaders(),
        params: { 
          company_id: selectedCompany.id,
          employee_id: emp.id
        },
        timeout: 3000 // Timeout de 3 segundos
      });
      const drafts = resp.data.drafts || [];
      
      if (drafts.length > 0) {
        // Tem rascunho desta empresa - abre o mais recente direto
        const lastDraft = drafts[0]; // Já vem ordenado por data desc
        navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${emp.id}/draft/${lastDraft.id}`);
      } else {
        // Não tem rascunho - cria novo
        navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${emp.id}`);
      }
    } catch (err) {
      // Se der erro na busca, cria novo
      console.warn('Erro ao buscar rascunhos, criando novo:', err);
      navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${emp.id}`);
    }
  };

  // Iniciar processo S-2501 - mostra modal com S-2500 completos para converter
  const handleStartS2501 = (emp) => {
    loadDraftsForEmployee(emp, 's2501');
  };

  // Criar novo rascunho S-2500
  const handleCreateNewDraft = () => {
    setShowDraftsModal(false);
    navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${selectedEmployeeForDraft.id}`);
  };

  // Abrir rascunho existente
  const handleOpenDraft = (draft) => {
    setShowDraftsModal(false);
    if (draftsModalType === 's2500') {
      navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${selectedEmployeeForDraft.id}/draft/${draft.id}`);
    } else {
      // S-2501 - navegar para conversão
      navigate(`/s2501/company/${selectedCompany.id}/employee/${selectedEmployeeForDraft.id}/from-s2500/${draft.id}`);
    }
  };

  // Fechar modal de rascunhos
  const closeDraftsModal = () => {
    setShowDraftsModal(false);
    setDrafts([]);
    setSelectedEmployeeForDraft(null);
  };

  // ============== ESTILOS ==============
  const styles = {
    container: { 
      padding: '30px', 
      maxWidth: '1400px', 
      margin: '0 auto',
      fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif"
    },
    header: { 
      display: 'flex', 
      justifyContent: 'space-between', 
      alignItems: 'center', 
      marginBottom: '25px',
      borderBottom: '2px solid #e0e0e0',
      paddingBottom: '15px'
    },
    title: { 
      fontSize: '24px', 
      fontWeight: '600', 
      color: '#2c3e50',
      margin: 0 
    },
    subtitle: {
      fontSize: '14px',
      color: '#666',
      marginTop: '5px'
    },
    backBtn: {
      padding: '10px 20px',
      background: '#6c757d',
      color: 'white',
      border: 'none',
      borderRadius: '6px',
      cursor: 'pointer',
      fontSize: '14px'
    },
    addBtn: {
      padding: '10px 20px',
      background: 'linear-gradient(135deg, #28a745, #20c997)',
      color: 'white',
      border: 'none',
      borderRadius: '6px',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '500'
    },
    message: { 
      padding: '12px 15px', 
      borderRadius: '6px', 
      marginBottom: '20px',
      fontSize: '14px'
    },
    messageSuccess: { backgroundColor: '#d4edda', color: '#155724' },
    messageError: { backgroundColor: '#f8d7da', color: '#721c24' },
    messageWarning: { backgroundColor: '#fff3cd', color: '#856404' },
    
    // Cards de Empresa
    companyGrid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))',
      gap: '20px'
    },
    companyCard: {
      background: 'white',
      borderRadius: '10px',
      padding: '20px',
      boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
      cursor: 'pointer',
      transition: 'all 0.2s',
      border: '2px solid transparent'
    },
    companyName: {
      fontSize: '16px',
      fontWeight: '600',
      color: '#2c3e50',
      marginBottom: '5px'
    },
    companyFantasia: {
      fontSize: '13px',
      color: '#666',
      marginBottom: '10px'
    },
    companyCnpj: {
      fontSize: '13px',
      fontFamily: 'monospace',
      color: '#495057',
      background: '#f8f9fa',
      padding: '4px 8px',
      borderRadius: '4px',
      display: 'inline-block'
    },
    companyInfo: {
      fontSize: '12px',
      color: '#888',
      marginTop: '10px'
    },
    
    // Tabela de Funcionários
    table: { 
      width: '100%', 
      borderCollapse: 'collapse', 
      background: 'white',
      borderRadius: '10px',
      overflow: 'hidden',
      boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
    },
    th: { 
      padding: '15px', 
      backgroundColor: '#f8f9fa', 
      borderBottom: '2px solid #dee2e6', 
      textAlign: 'left',
      fontSize: '13px',
      fontWeight: '600',
      color: '#495057'
    },
    td: { 
      padding: '12px 15px', 
      borderBottom: '1px solid #eee',
      fontSize: '14px',
      color: '#333'
    },
    
    // Botões de ação
    btnGroup: {
      display: 'flex',
      gap: '8px',
      flexWrap: 'wrap'
    },
    btn2500: {
      padding: '6px 12px',
      background: 'linear-gradient(135deg, #667eea, #764ba2)',
      color: 'white',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '12px',
      fontWeight: '500'
    },
    btn2501: {
      padding: '6px 12px',
      background: 'linear-gradient(135deg, #17a2b8, #138496)',
      color: 'white',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '12px',
      fontWeight: '500'
    },
    btnEdit: {
      padding: '6px 12px',
      background: '#ffc107',
      color: '#000',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '12px'
    },
    btnDelete: {
      padding: '6px 12px',
      background: '#dc3545',
      color: 'white',
      border: 'none',
      borderRadius: '4px',
      cursor: 'pointer',
      fontSize: '12px'
    },
    
    // Modal
    modal: { 
      position: 'fixed', 
      top: 0, left: 0, right: 0, bottom: 0, 
      backgroundColor: 'rgba(0,0,0,0.5)', 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center', 
      zIndex: 1000 
    },
    modalContent: { 
      backgroundColor: 'white', 
      padding: '30px', 
      borderRadius: '10px', 
      width: '500px',
      maxWidth: '90%'
    },
    formGroup: {
      marginBottom: '15px'
    },
    label: {
      display: 'block',
      marginBottom: '5px',
      fontWeight: '500',
      color: '#333',
      fontSize: '14px'
    },
    input: {
      width: '100%',
      padding: '10px',
      border: '1px solid #ddd',
      borderRadius: '6px',
      fontSize: '14px',
      boxSizing: 'border-box'
    },
    serproBtn: {
      padding: '10px 15px',
      background: '#17a2b8',
      color: 'white',
      border: 'none',
      borderRadius: '6px',
      cursor: 'pointer',
      marginLeft: '10px'
    },
    submitBtn: {
      padding: '12px 25px',
      background: 'linear-gradient(135deg, #28a745, #20c997)',
      color: 'white',
      border: 'none',
      borderRadius: '6px',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '500',
      marginRight: '10px'
    },
    cancelBtn: {
      padding: '12px 25px',
      background: '#6c757d',
      color: 'white',
      border: 'none',
      borderRadius: '6px',
      cursor: 'pointer',
      fontSize: '14px'
    },
    
    // Info da empresa selecionada
    selectedCompanyInfo: {
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      color: 'white',
      padding: '20px',
      borderRadius: '10px',
      marginBottom: '20px'
    },
    selectedCompanyName: {
      fontSize: '20px',
      fontWeight: '600',
      marginBottom: '5px'
    },
    selectedCompanyDetails: {
      display: 'flex',
      gap: '20px',
      flexWrap: 'wrap',
      marginTop: '10px',
      fontSize: '13px',
      opacity: 0.9
    }
  };

  // ============== RENDER ==============
  
  // Se nenhuma empresa selecionada, mostra lista de empresas
  if (!selectedCompany) {
    return (
      <div style={styles.container}>
        <div style={styles.header}>
          <div>
            <h1 style={styles.title}>🏢 Empresas e Funcionários</h1>
            <p style={styles.subtitle}>Selecione uma empresa para ver seus funcionários</p>
          </div>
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

        {loading ? (
          <p style={{ textAlign: 'center', padding: '40px' }}>⏳ Carregando empresas...</p>
        ) : (
          <div style={styles.companyGrid}>
            {companies.map(company => (
              <div 
                key={company.id} 
                style={styles.companyCard}
                onClick={() => handleSelectCompany(company)}
                onMouseEnter={(e) => {
                  e.currentTarget.style.borderColor = '#667eea';
                  e.currentTarget.style.transform = 'translateY(-2px)';
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.borderColor = 'transparent';
                  e.currentTarget.style.transform = 'none';
                }}
              >
                <div style={styles.companyName}>
                  {company.razao_social || company.nome_fantasia || 'Empresa sem nome'}
                </div>
                {company.nome_fantasia && company.razao_social && (
                  <div style={styles.companyFantasia}>📌 {company.nome_fantasia}</div>
                )}
                <div style={styles.companyCnpj}>{formatCNPJ(company.cnpj)}</div>
                <div style={styles.companyInfo}>
                  {company.municipio && <span>📍 {company.municipio}/{company.uf}</span>}
                  {company.cod_cnae && <span style={{marginLeft: '15px'}}>📋 CNAE: {company.cod_cnae}</span>}
                </div>
              </div>
            ))}
            {companies.length === 0 && (
              <p style={{ gridColumn: '1/-1', textAlign: 'center', color: '#666' }}>
                Nenhuma empresa cadastrada. Cadastre empresas primeiro.
              </p>
            )}
          </div>
        )}
      </div>
    );
  }

  // Se empresa selecionada, mostra funcionários dela
  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div>
          <button style={styles.backBtn} onClick={handleBackToCompanies}>
            ← Voltar para Empresas
          </button>
        </div>
        <button style={styles.addBtn} onClick={() => { resetForm(); setShowForm(true); }}>
          + Novo Funcionário
        </button>
      </div>

      {/* Info da empresa selecionada */}
      <div style={styles.selectedCompanyInfo}>
        <div style={styles.selectedCompanyName}>
          🏢 {selectedCompany.razao_social || selectedCompany.nome_fantasia}
        </div>
        {selectedCompany.nome_fantasia && selectedCompany.razao_social && (
          <div style={{ opacity: 0.9, fontSize: '14px' }}>📌 {selectedCompany.nome_fantasia}</div>
        )}
        <div style={styles.selectedCompanyDetails}>
          <span>📄 CNPJ: {formatCNPJ(selectedCompany.cnpj)}</span>
          {selectedCompany.municipio && <span>📍 {selectedCompany.municipio}/{selectedCompany.uf}</span>}
          {selectedCompany.cod_cnae && <span>📋 CNAE: {selectedCompany.cod_cnae}</span>}
          {selectedCompany.nat_jur && <span>⚖️ Nat. Jur: {selectedCompany.nat_jur}</span>}
        </div>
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

      {loading ? (
        <p style={{ textAlign: 'center', padding: '40px' }}>⏳ Carregando funcionários...</p>
      ) : (
        <table style={styles.table}>
          <thead>
            <tr>
              <th style={styles.th}>CPF</th>
              <th style={styles.th}>Nome</th>
              <th style={styles.th}>Data Nasc.</th>
              <th style={styles.th} title={"CAEPF - Cadastro de Atividade Econômica da Pessoa Física\n\n🌾 SIM = Tem inscrição (produtor rural, empregador doméstico, etc)\n❌ NÃO = Não possui inscrição CAEPF\n⏳ NC = Não Consultado (clique em Editar → SERPRO)"}>
                CAEPF <span style={{ fontSize: '10px', cursor: 'help' }}>ℹ️</span>
              </th>
              <th style={styles.th}>Processos</th>
              <th style={styles.th}>Ações</th>
            </tr>
          </thead>
          <tbody>
            {employees.map(emp => (
              <tr key={emp.id}>
                <td style={styles.td}>
                  <span style={{ fontFamily: 'monospace' }}>{formatCPF(emp.cpf)}</span>
                </td>
                <td style={styles.td}>
                  <strong>{emp.nome}</strong>
                  {emp.serpro_data && <span style={{ marginLeft: '8px', color: '#28a745', fontSize: '12px' }}>✓ SERPRO</span>}
                </td>
                <td style={styles.td}>{emp.data_nascimento || '-'}</td>
                <td style={styles.td}>
                  {emp.tem_caepf === true ? (
                    <span 
                      title={`Inscrição CAEPF: ${emp.caepf_numero || 'N/A'}${emp.caepf_tipo ? ` (${emp.caepf_tipo})` : ''}`}
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '4px',
                        padding: '4px 10px',
                        borderRadius: '12px',
                        fontSize: '11px',
                        fontWeight: '700',
                        backgroundColor: '#f59e0b',
                        color: 'white',
                        cursor: 'help'
                      }}>
                      🌾 SIM
                    </span>
                  ) : emp.tem_caepf === false ? (
                    <span 
                      title="CPF não possui inscrição CAEPF"
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '4px',
                        padding: '4px 10px',
                        borderRadius: '12px',
                        fontSize: '11px',
                        fontWeight: '700',
                        backgroundColor: '#6b7280',
                        color: 'white',
                        cursor: 'help'
                      }}>
                      ❌ NÃO
                    </span>
                  ) : (
                    <span 
                      title="Não consultado ainda. Clique em Editar → SERPRO para consultar."
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '4px',
                        padding: '4px 10px',
                        borderRadius: '12px',
                        fontSize: '11px',
                        fontWeight: '700',
                        backgroundColor: '#e5e7eb',
                        color: '#6b7280',
                        cursor: 'help'
                      }}>
                      ⏳ NC
                    </span>
                  )}
                </td>
                <td style={styles.td}>
                  <div style={styles.btnGroup}>
                    <button style={styles.btn2500} onClick={() => handleStartS2500(emp)}>
                      📝 S-2500
                    </button>
                    <button style={styles.btn2501} onClick={() => handleStartS2501(emp)}>
                      📋 S-2501
                    </button>
                  </div>
                </td>
                <td style={styles.td}>
                  <div style={styles.btnGroup}>
                    <button style={styles.btnEdit} onClick={() => handleEdit(emp)}>✏️ Editar</button>
                    <button style={styles.btnDelete} onClick={() => handleDelete(emp)}>🗑️</button>
                  </div>
                </td>
              </tr>
            ))}
            {employees.length === 0 && (
              <tr>
                <td colSpan={5} style={{ ...styles.td, textAlign: 'center', padding: '40px', color: '#666' }}>
                  📭 Nenhum funcionário cadastrado nesta empresa.
                  <br />
                  <button 
                    style={{ ...styles.addBtn, marginTop: '15px' }} 
                    onClick={() => { resetForm(); setShowForm(true); }}
                  >
                    + Cadastrar Primeiro Funcionário
                  </button>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      )}

      {/* Modal de Cadastro/Edição */}
      {showForm && (
        <div style={styles.modal} onClick={(e) => { if (e.target === e.currentTarget) resetForm(); }}>
          <div style={styles.modalContent}>
            <h2 style={{ marginBottom: '20px' }}>
              {editingEmployee ? '✏️ Editar Funcionário' : '➕ Novo Funcionário'}
            </h2>
            
            <form onSubmit={handleSubmit}>
              <div style={styles.formGroup}>
                <label style={styles.label}>CPF *</label>
                <div style={{ display: 'flex' }}>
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
                
                {/* Badge de CAEPF */}
                {(caepfData || caepfLoading) && (
                  <div style={{
                    marginTop: '10px',
                    padding: '10px 14px',
                    borderRadius: '8px',
                    backgroundColor: caepfData?.tem_inscricao ? '#fef3c7' : '#f3f4f6',
                    border: `1px solid ${caepfData?.tem_inscricao ? '#fcd34d' : '#e5e7eb'}`
                  }}>
                    {caepfLoading ? (
                      <span style={{ color: '#6b7280', fontSize: '13px' }}>🔄 Consultando CAEPF...</span>
                    ) : caepfData && (
                      <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', alignItems: 'center' }}>
                        {/* Badge CAEPF */}
                        <span style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '5px',
                          padding: '4px 10px',
                          borderRadius: '14px',
                          fontSize: '12px',
                          fontWeight: '600',
                          backgroundColor: caepfData.tem_inscricao ? '#f59e0b' : '#9ca3af',
                          color: 'white'
                        }}>
                          {caepfData.tem_inscricao ? '🌾' : '—'} CAEPF
                        </span>
                        
                        {/* Detalhes se tiver */}
                        {caepfData.tem_inscricao && caepfData.inscricoes?.length > 0 && (
                          <span style={{ fontSize: '12px', color: '#92400e' }}>
                            📋 {caepfData.inscricoes.length} inscrição(ões) - Produtor Rural / Empregador
                          </span>
                        )}
                        
                        {!caepfData.tem_inscricao && (
                          <span style={{ fontSize: '12px', color: '#6b7280' }}>
                            Sem atividade rural/doméstica
                          </span>
                        )}
                        
                        {caepfData.from_cache && (
                          <span style={{ fontSize: '11px', color: '#9ca3af', marginLeft: 'auto' }}>
                            (cache)
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>
              
              <div style={styles.formGroup}>
                <label style={styles.label}>Nome Completo *</label>
                <input 
                  style={styles.input} 
                  name="nome" 
                  value={formData.nome} 
                  onChange={handleInputChange} 
                  required 
                />
              </div>
              
              <div style={styles.formGroup}>
                <label style={styles.label}>Data de Nascimento</label>
                <input 
                  style={styles.input} 
                  type="date" 
                  name="data_nascimento" 
                  value={formData.data_nascimento} 
                  onChange={handleInputChange} 
                />
              </div>

              <div style={{ marginTop: '25px' }}>
                <button type="submit" style={styles.submitBtn}>
                  {editingEmployee ? 'Atualizar' : 'Salvar'}
                </button>
                <button type="button" style={styles.cancelBtn} onClick={resetForm}>
                  Cancelar
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal de Rascunhos S-2500/S-2501 */}
      {showDraftsModal && selectedEmployeeForDraft && (
        <div style={styles.modal}>
          <div style={{ ...styles.modalContent, maxWidth: '700px' }}>
            <h2 style={{ marginBottom: '10px' }}>
              {draftsModalType === 's2500' ? '📝 Processos S-2500' : '📋 Converter para S-2501'}
            </h2>
            <p style={{ color: '#666', marginBottom: '20px', fontSize: '14px' }}>
              Funcionário: <strong>{selectedEmployeeForDraft.nome}</strong> ({formatCPF(selectedEmployeeForDraft.cpf)})
            </p>

            {loadingDrafts ? (
              <p style={{ textAlign: 'center', padding: '30px' }}>⏳ Carregando...</p>
            ) : (
              <>
                {drafts.length > 0 ? (
                  <div style={{ marginBottom: '20px' }}>
                    <h4 style={{ marginBottom: '10px', color: '#333' }}>
                      {draftsModalType === 's2500' ? 'Rascunhos existentes:' : 'Processos S-2500 para converter:'}
                    </h4>
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                      <thead>
                        <tr>
                          <th style={{ ...styles.th, padding: '10px' }}>Nº Processo</th>
                          <th style={{ ...styles.th, padding: '10px' }}>Status</th>
                          <th style={{ ...styles.th, padding: '10px' }}>Períodos</th>
                          <th style={{ ...styles.th, padding: '10px' }}>Data</th>
                          <th style={{ ...styles.th, padding: '10px' }}>Ação</th>
                        </tr>
                      </thead>
                      <tbody>
                        {drafts.map(draft => (
                          <tr key={draft.id}>
                            <td style={{ ...styles.td, padding: '10px', fontFamily: 'monospace' }}>
                              {draft.nrProcTrab || '-'}
                            </td>
                            <td style={{ ...styles.td, padding: '10px' }}>
                              <span style={{
                                padding: '3px 8px',
                                borderRadius: '12px',
                                fontSize: '11px',
                                fontWeight: '600',
                                backgroundColor: draft.status === 'completed' ? '#d4edda' : '#fff3cd',
                                color: draft.status === 'completed' ? '#155724' : '#856404'
                              }}>
                                {draft.status === 'completed' ? '✅ Completo' : '📝 Rascunho'}
                              </span>
                            </td>
                            <td style={{ ...styles.td, padding: '10px', textAlign: 'center' }}>
                              {draft.periodos || 0}
                            </td>
                            <td style={{ ...styles.td, padding: '10px', fontSize: '12px' }}>
                              {draft.createdAt ? new Date(draft.createdAt).toLocaleDateString('pt-BR') : '-'}
                            </td>
                            <td style={{ ...styles.td, padding: '10px' }}>
                              <button 
                                style={{
                                  ...styles.btn2500,
                                  background: draftsModalType === 's2501' ? 
                                    'linear-gradient(135deg, #17a2b8, #138496)' : 
                                    'linear-gradient(135deg, #667eea, #764ba2)'
                                }}
                                onClick={() => handleOpenDraft(draft)}
                              >
                                {draftsModalType === 's2500' ? '📂 Abrir' : '🔄 Converter'}
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div style={{ 
                    padding: '30px', 
                    textAlign: 'center', 
                    backgroundColor: '#f8f9fa', 
                    borderRadius: '8px',
                    marginBottom: '20px'
                  }}>
                    <p style={{ color: '#666', marginBottom: '10px' }}>
                      {draftsModalType === 's2500' 
                        ? '📭 Nenhum processo S-2500 encontrado para este funcionário.'
                        : '📭 Nenhum processo S-2500 completo para converter em S-2501.'}
                    </p>
                    {draftsModalType === 's2501' && (
                      <p style={{ fontSize: '12px', color: '#888' }}>
                        Complete primeiro um processo S-2500 para poder gerar o S-2501.
                      </p>
                    )}
                  </div>
                )}

                <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                  {draftsModalType === 's2500' && (
                    <button style={styles.addBtn} onClick={handleCreateNewDraft}>
                      + Novo Processo S-2500
                    </button>
                  )}
                  <button style={styles.cancelBtn} onClick={closeDraftsModal}>
                    Fechar
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
