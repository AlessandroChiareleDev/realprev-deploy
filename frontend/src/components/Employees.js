import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import axios from 'axios';
import './Employees.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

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
  const { companyId } = useParams();
  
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
  const [draftsModalType, setDraftsModalType] = useState('');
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
      navigate(`/employees/company/${selectedCompany.id}`, { replace: true });
    }
  }, [selectedCompany, loadEmployees, navigate]);

  const handleSelectCompany = (company) => {
    setSelectedCompany(company);
    setEmployees([]);
    setMessage({ type: '', text: '' });
  };

  const handleBackToCompanies = () => {
    setSelectedCompany(null);
    setEmployees([]);
    navigate('/employees', { replace: true });
  };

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
      
      try {
        setCaepfLoading(true);
        const caepfResp = await axios.get(`${API_URL}/api/serpro/caepf/${cpf}`, { 
          headers: getHeaders(),
          params: { company_id: selectedCompany?.id }
        });
        setCaepfData(caepfResp.data);
      } catch (caepfErr) {
        console.warn('Erro ao consultar CAEPF:', caepfErr);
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

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage({ type: '', text: '' });
    
    const payload = {
      cpf: unformatCPF(formData.cpf),
      nome: formData.nome,
      data_nascimento: formData.data_nascimento || null,
      company_id: selectedCompany.id,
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

  const loadDraftsForEmployee = async (emp, type) => {
    setLoadingDrafts(true);
    setSelectedEmployeeForDraft(emp);
    setDraftsModalType(type);
    setShowDraftsModal(true);
    
    try {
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

  const handleStartS2500 = async (emp) => {
    try {
      const resp = await axios.get(`${API_URL}/api/s2500/drafts`, { 
        headers: getHeaders(),
        params: { 
          company_id: selectedCompany.id,
          employee_id: emp.id
        },
        timeout: 3000
      });
      const drafts = resp.data.drafts || [];
      
      if (drafts.length > 0) {
        const lastDraft = drafts[0];
        navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${emp.id}/draft/${lastDraft.id}`);
      } else {
        navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${emp.id}`);
      }
    } catch (err) {
      console.warn('Erro ao buscar rascunhos, criando novo:', err);
      navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${emp.id}`);
    }
  };

  const handleStartS2501 = (emp) => {
    loadDraftsForEmployee(emp, 's2501');
  };

  const handleCreateNewDraft = () => {
    setShowDraftsModal(false);
    navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${selectedEmployeeForDraft.id}`);
  };

  const handleOpenDraft = (draft) => {
    setShowDraftsModal(false);
    if (draftsModalType === 's2500') {
      navigate(`/wizard-s2500/company/${selectedCompany.id}/employee/${selectedEmployeeForDraft.id}/draft/${draft.id}`);
    } else {
      navigate(`/s2501/company/${selectedCompany.id}/employee/${selectedEmployeeForDraft.id}/from-s2500/${draft.id}`);
    }
  };

  const closeDraftsModal = () => {
    setShowDraftsModal(false);
    setDrafts([]);
    setSelectedEmployeeForDraft(null);
  };

  // ============== RENDER: COMPANY SELECTION ==============
  if (!selectedCompany) {
    return (
      <div className="employees-page">
        {/* Header */}
        <div className="employees-header">
          <div className="employees-header-content">
            <div className="employees-header-left">
              <div className="employees-icon">🏢</div>
              <div>
                <h1 className="employees-title">Empresas e Funcionários</h1>
                <p className="employees-subtitle">Selecione uma empresa para gerenciar seus funcionários</p>
              </div>
            </div>
          </div>
        </div>

        <div className="employees-content">
          {/* Toast Message */}
          {message.text && (
            <div className={`emp-toast ${message.type}`}>
              {message.text}
              <button className="emp-toast-close" onClick={() => setMessage({ type: '', text: '' })}>×</button>
            </div>
          )}

          {loading ? (
            <div className="emp-loading">
              <div className="emp-loading-spinner">⏳</div>
              <p>Carregando empresas...</p>
            </div>
          ) : (
            <div className="company-grid">
              {companies.map(company => (
                <div 
                  key={company.id} 
                  className="company-card"
                  onClick={() => handleSelectCompany(company)}
                >
                  <div className="company-card-name">
                    {company.razao_social || company.nome_fantasia || 'Empresa sem nome'}
                  </div>
                  {company.nome_fantasia && company.razao_social && (
                    <div className="company-card-fantasia">📌 {company.nome_fantasia}</div>
                  )}
                  <div className="company-card-cnpj">{formatCNPJ(company.cnpj)}</div>
                  <div className="company-card-info">
                    {company.municipio && <span>📍 {company.municipio}/{company.uf}</span>}
                    {company.cod_cnae && <span>📋 CNAE: {company.cod_cnae}</span>}
                  </div>
                </div>
              ))}
              {companies.length === 0 && (
                <div className="emp-empty-state">
                  <div className="emp-empty-state-icon">🏢</div>
                  <p className="emp-empty-state-text">Nenhuma empresa cadastrada. Cadastre empresas primeiro.</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    );
  }

  // ============== RENDER: EMPLOYEES VIEW ==============
  return (
    <div className="employees-page">
      {/* Header */}
      <div className="employees-header">
        <div className="employees-header-content">
          <div className="employees-header-left">
            <div className="employees-icon">👥</div>
            <div>
              <h1 className="employees-title">Funcionários</h1>
              <p className="employees-subtitle">Gestão de funcionários e processos eSocial</p>
            </div>
          </div>
          <div style={{ display: 'flex', gap: '12px' }}>
            <button className="emp-btn emp-btn-secondary" onClick={handleBackToCompanies}>
              ← Voltar
            </button>
            <button className="emp-btn emp-btn-success" onClick={() => { resetForm(); setShowForm(true); }}>
              + Novo Funcionário
            </button>
          </div>
        </div>
      </div>

      <div className="employees-content">
        {/* Toast Message */}
        {message.text && (
          <div className={`emp-toast ${message.type}`}>
            {message.text}
            <button className="emp-toast-close" onClick={() => setMessage({ type: '', text: '' })}>×</button>
          </div>
        )}

        {/* Selected Company Banner */}
        <div className="selected-company-banner">
          <div className="selected-company-name">
            🏢 {selectedCompany.razao_social || selectedCompany.nome_fantasia}
          </div>
          {selectedCompany.nome_fantasia && selectedCompany.razao_social && (
            <div className="selected-company-fantasia">📌 {selectedCompany.nome_fantasia}</div>
          )}
          <div className="selected-company-details">
            <span>📄 CNPJ: {formatCNPJ(selectedCompany.cnpj)}</span>
            {selectedCompany.municipio && <span>📍 {selectedCompany.municipio}/{selectedCompany.uf}</span>}
            {selectedCompany.cod_cnae && <span>📋 CNAE: {selectedCompany.cod_cnae}</span>}
            {selectedCompany.nat_jur && <span>⚖️ Nat. Jur: {selectedCompany.nat_jur}</span>}
          </div>
        </div>

        {/* Employees Table */}
        <div className="employees-card">
          <h2 className="employees-card-title">
            <span className="employees-card-title-icon">👥</span>
            Lista de Funcionários
          </h2>

          {loading ? (
            <div className="emp-loading">
              <div className="emp-loading-spinner">⏳</div>
              <p>Carregando funcionários...</p>
            </div>
          ) : (
            <div className="employees-table-container">
              <table className="employees-table">
                <thead>
                  <tr>
                    <th>CPF</th>
                    <th>Nome</th>
                    <th>Data Nasc.</th>
                    <th title="CAEPF - Cadastro de Atividade Econômica da Pessoa Física">CAEPF ℹ️</th>
                    <th>Processos</th>
                    <th>Ações</th>
                  </tr>
                </thead>
                <tbody>
                  {employees.map(emp => (
                    <tr key={emp.id}>
                      <td>
                        <span className="emp-cpf">{formatCPF(emp.cpf)}</span>
                      </td>
                      <td>
                        <strong>{emp.nome}</strong>
                        {emp.serpro_data && <span className="emp-serpro-badge">✓ SERPRO</span>}
                      </td>
                      <td>{emp.data_nascimento || '-'}</td>
                      <td>
                        {emp.tem_caepf === true ? (
                          <span 
                            className="emp-caepf-badge sim"
                            title={`Inscrição CAEPF: ${emp.caepf_numero || 'N/A'}${emp.caepf_tipo ? ` (${emp.caepf_tipo})` : ''}`}
                          >
                            🌾 SIM
                          </span>
                        ) : emp.tem_caepf === false ? (
                          <span className="emp-caepf-badge nao" title="CPF não possui inscrição CAEPF">
                            ❌ NÃO
                          </span>
                        ) : (
                          <span className="emp-caepf-badge nc" title="Não consultado ainda. Clique em Editar → SERPRO para consultar.">
                            ⏳ NC
                          </span>
                        )}
                      </td>
                      <td>
                        <div className="emp-process-btns">
                          <button className="emp-btn emp-btn-primary emp-btn-sm" onClick={() => handleStartS2500(emp)}>
                            📝 S-2500
                          </button>
                          <button className="emp-btn emp-btn-info emp-btn-sm" onClick={() => handleStartS2501(emp)}>
                            📋 S-2501
                          </button>
                        </div>
                      </td>
                      <td>
                        <div className="emp-actions">
                          <button className="emp-btn-icon warning" onClick={() => handleEdit(emp)} title="Editar">
                            ✏️
                          </button>
                          <button className="emp-btn-icon danger" onClick={() => handleDelete(emp)} title="Excluir">
                            🗑️
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                  {employees.length === 0 && (
                    <tr>
                      <td colSpan={6}>
                        <div className="emp-empty-state">
                          <div className="emp-empty-state-icon">📭</div>
                          <p className="emp-empty-state-text">Nenhum funcionário cadastrado nesta empresa.</p>
                          <button 
                            className="emp-btn emp-btn-success"
                            onClick={() => { resetForm(); setShowForm(true); }}
                          >
                            + Cadastrar Primeiro Funcionário
                          </button>
                        </div>
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Modal de Cadastro/Edição */}
      {showForm && (
        <div className="emp-modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) resetForm(); }}>
          <div className="emp-modal">
            <div className="emp-modal-header">
              <div className="emp-modal-icon">
                {editingEmployee ? '✏️' : '➕'}
              </div>
              <div>
                <h2 className="emp-modal-title">
                  {editingEmployee ? 'Editar Funcionário' : 'Novo Funcionário'}
                </h2>
                <p className="emp-modal-subtitle">Preencha os dados do funcionário</p>
              </div>
            </div>
            
            <form onSubmit={handleSubmit}>
              <div className="emp-modal-body">
                <div className="emp-form-group">
                  <label>CPF *</label>
                  <div className="emp-form-row">
                    <input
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
                        className="emp-btn emp-btn-info"
                        onClick={consultarSerpro}
                        disabled={serproLoading}
                      >
                        {serproLoading ? '...' : '🔍 SERPRO'}
                      </button>
                    )}
                  </div>
                  
                  {/* Badge de CAEPF */}
                  {(caepfData || caepfLoading) && (
                    <div className={`emp-caepf-info ${caepfLoading ? 'loading' : caepfData?.tem_inscricao ? 'has-caepf' : 'no-caepf'}`}>
                      {caepfLoading ? (
                        <span>🔄 Consultando CAEPF...</span>
                      ) : caepfData && (
                        <>
                          <span className={`emp-caepf-badge ${caepfData.tem_inscricao ? 'sim' : 'nao'}`}>
                            {caepfData.tem_inscricao ? '🌾' : '—'} CAEPF
                          </span>
                          {caepfData.tem_inscricao && caepfData.inscricoes?.length > 0 ? (
                            <span style={{ fontSize: '12px', color: '#92400e' }}>
                              📋 {caepfData.inscricoes.length} inscrição(ões) - Produtor Rural / Empregador
                            </span>
                          ) : (
                            <span style={{ fontSize: '12px', color: '#6b7280' }}>
                              Sem atividade rural/doméstica
                            </span>
                          )}
                          {caepfData.from_cache && (
                            <span style={{ fontSize: '11px', color: '#9ca3af', marginLeft: 'auto' }}>(cache)</span>
                          )}
                        </>
                      )}
                    </div>
                  )}
                </div>
                
                <div className="emp-form-group">
                  <label>Nome Completo *</label>
                  <input 
                    name="nome" 
                    value={formData.nome} 
                    onChange={handleInputChange} 
                    required 
                  />
                </div>
                
                <div className="emp-form-group">
                  <label>Data de Nascimento</label>
                  <input 
                    type="date" 
                    name="data_nascimento" 
                    value={formData.data_nascimento} 
                    onChange={handleInputChange} 
                  />
                </div>
              </div>

              <div className="emp-modal-footer">
                <button type="button" className="emp-btn emp-btn-secondary" onClick={resetForm}>
                  Cancelar
                </button>
                <button type="submit" className="emp-btn emp-btn-success">
                  {editingEmployee ? 'Atualizar' : 'Salvar'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal de Rascunhos S-2500/S-2501 */}
      {showDraftsModal && selectedEmployeeForDraft && (
        <div className="emp-modal-overlay">
          <div className="emp-modal wide">
            <div className="emp-modal-header">
              <div className="emp-modal-icon">
                {draftsModalType === 's2500' ? '📝' : '📋'}
              </div>
              <div>
                <h2 className="emp-modal-title">
                  {draftsModalType === 's2500' ? 'Processos S-2500' : 'Converter para S-2501'}
                </h2>
                <p className="emp-modal-subtitle">
                  Funcionário: <strong>{selectedEmployeeForDraft.nome}</strong> ({formatCPF(selectedEmployeeForDraft.cpf)})
                </p>
              </div>
            </div>

            <div className="emp-modal-body">
              {loadingDrafts ? (
                <div className="emp-loading">
                  <div className="emp-loading-spinner">⏳</div>
                  <p>Carregando...</p>
                </div>
              ) : (
                <>
                  {drafts.length > 0 ? (
                    <div className="employees-table-container">
                      <table className="employees-table">
                        <thead>
                          <tr>
                            <th>Nº Processo</th>
                            <th>Status</th>
                            <th>Períodos</th>
                            <th>Data</th>
                            <th>Ação</th>
                          </tr>
                        </thead>
                        <tbody>
                          {drafts.map(draft => (
                            <tr key={draft.id}>
                              <td>
                                <span className="emp-cpf">{draft.nrProcTrab || '-'}</span>
                              </td>
                              <td>
                                <span className={`emp-caepf-badge ${draft.status === 'completed' ? 'sim' : 'nc'}`}>
                                  {draft.status === 'completed' ? '✅ Completo' : '📝 Rascunho'}
                                </span>
                              </td>
                              <td>{draft.periodos || 0}</td>
                              <td style={{ fontSize: '12px' }}>
                                {draft.createdAt ? new Date(draft.createdAt).toLocaleDateString('pt-BR') : '-'}
                              </td>
                              <td>
                                <button 
                                  className={`emp-btn ${draftsModalType === 's2501' ? 'emp-btn-info' : 'emp-btn-primary'} emp-btn-sm`}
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
                    <div className="emp-empty-state">
                      <div className="emp-empty-state-icon">📭</div>
                      <p className="emp-empty-state-text">
                        {draftsModalType === 's2500' 
                          ? 'Nenhum processo S-2500 encontrado para este funcionário.'
                          : 'Nenhum processo S-2500 completo para converter em S-2501.'}
                      </p>
                      {draftsModalType === 's2501' && (
                        <p style={{ fontSize: '12px', color: '#888' }}>
                          Complete primeiro um processo S-2500 para poder gerar o S-2501.
                        </p>
                      )}
                    </div>
                  )}
                </>
              )}
            </div>

            <div className="emp-modal-footer">
              {draftsModalType === 's2500' && (
                <button className="emp-btn emp-btn-success" onClick={handleCreateNewDraft}>
                  + Novo Processo S-2500
                </button>
              )}
              <button className="emp-btn emp-btn-secondary" onClick={closeDraftsModal}>
                Fechar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
