import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import './Companies.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

// SVG Icons
const Icons = {
  plus: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>,
  search: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>,
  edit: <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>,
  trash: <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="3,6 5,6 21,6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>,
  close: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>,
  save: <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17,21 17,13 7,13 7,21"/><polyline points="7,3 7,8 15,8"/></svg>,
  building: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 21h18"/><path d="M5 21V7l8-4v18"/><path d="M19 21V11l-6-4"/><path d="M9 9v.01"/><path d="M9 12v.01"/><path d="M9 15v.01"/><path d="M9 18v.01"/></svg>,
  chevronLeft: <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="15,18 9,12 15,6"/></svg>,
  chevronRight: <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="9,18 15,12 9,6"/></svg>,
  api: <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="3"/><path d="M12 1v6m0 6v10"/><path d="m4.93 4.93 4.24 4.24m5.66 5.66 4.24 4.24"/></svg>,
};

// Formatação de CNPJ
const formatCNPJ = (value) => {
  const digits = (value || '').replace(/\D/g, '').slice(0, 14);
  return digits
    .replace(/^(\d{2})(\d)/, '$1.$2')
    .replace(/^(\d{2})\.(\d{3})(\d)/, '$1.$2.$3')
    .replace(/\.(\d{3})(\d)/, '.$1/$2')
    .replace(/(\d{4})(\d)/, '$1-$2');
};

// Formatação de CPF
const formatCPF = (value) => {
  const digits = (value || '').replace(/\D/g, '').slice(0, 11);
  return digits
    .replace(/^(\d{3})(\d)/, '$1.$2')
    .replace(/^(\d{3})\.(\d{3})(\d)/, '$1.$2.$3')
    .replace(/\.(\d{3})(\d)/, '.$1-$2');
};

// Formata CNPJ ou CPF conforme tipo
const formatInscricao = (value, tpInsc) => {
  return tpInsc === 2 ? formatCPF(value) : formatCNPJ(value);
};

const unformatCNPJ = (value) => (value || '').replace(/\D/g, '');

export default function Companies() {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const [showForm, setShowForm] = useState(false);
  const [editingCompany, setEditingCompany] = useState(null);
  const [serproLoading, setSerproLoading] = useState(false);
  
  // Dados do Simples Nacional
  const [simplesData, setSimplesData] = useState(null);
  const [simplesLoading, setSimplesLoading] = useState(false);
  
  // Delete confirmation modal
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [companyToDelete, setCompanyToDelete] = useState(null);
  const [deleteConfirmText, setDeleteConfirmText] = useState('');
  
  // Form state
  const [formData, setFormData] = useState({
    tp_insc: 1, // 1=CNPJ (PJ), 2=CPF (PF)
    cnpj: '', nome: '', razao_social: '', nome_fantasia: '', cod_cnae: '', nat_jur: '',
    ind_coop: '', ind_constr: '', logradouro: '', numero: '', complemento: '',
    bairro: '', cidade: '', uf: '', cep: '', telefone: '', email: ''
  });

  const getHeaders = () => {
    const token = localStorage.getItem('access_token');
    return { Authorization: `Bearer ${token}` };
  };

  const showToast = (text, type = 'success') => {
    setMessage({ type, text });
    setTimeout(() => setMessage({ type: '', text: '' }), 4000);
  };

  const loadCompanies = useCallback(async () => {
    setLoading(true);
    try {
      const params = { page, per_page: 10 };
      if (search) params.search = search;
      
      const resp = await axios.get(`${API_URL}/api/companies`, { headers: getHeaders(), params });
      setCompanies(resp.data.items);
      setTotalPages(Math.ceil(resp.data.total / 10));
      setTotalItems(resp.data.total);
    } catch (err) {
      showToast('Erro ao carregar empresas', 'error');
    } finally {
      setLoading(false);
    }
  }, [page, search]);

  useEffect(() => {
    loadCompanies();
  }, [loadCompanies]);

  const resetForm = () => {
    setFormData({
      tp_insc: 1, cnpj: '', nome: '', razao_social: '', nome_fantasia: '', cod_cnae: '', nat_jur: '',
      ind_coop: '', ind_constr: '', logradouro: '', numero: '', complemento: '',
      bairro: '', cidade: '', uf: '', cep: '', telefone: '', email: ''
    });
    setSimplesData(null);
    setEditingCompany(null);
    setShowForm(false);
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    if (name === 'cnpj') {
      if (formData.tp_insc === 2) {
        setFormData(prev => ({ ...prev, [name]: formatCPF(value) }));
      } else {
        setFormData(prev => ({ ...prev, [name]: formatCNPJ(value) }));
      }
    } else if (name === 'tp_insc') {
      // Ao trocar tipo, limpar campo de inscrição e dados SERPRO
      setFormData(prev => ({ ...prev, tp_insc: parseInt(value), cnpj: '' }));
      setSimplesData(null);
    } else {
      setFormData(prev => ({ ...prev, [name]: value }));
    }
  };

  const consultarSerpro = async () => {
    const digits = unformatCNPJ(formData.cnpj);
    const isPF = formData.tp_insc === 2;
    
    if (isPF && digits.length !== 11) {
      showToast('CPF deve ter 11 dígitos', 'error');
      return;
    }
    if (!isPF && digits.length !== 14) {
      showToast('CNPJ deve ter 14 dígitos', 'error');
      return;
    }
    
    setSerproLoading(true);
    setSimplesData(null);
    
    try {
      if (isPF) {
        // Consultar CPF no SERPRO
        const resp = await axios.get(`${API_URL}/api/serpro/cpf/${digits}`, { headers: getHeaders() });
        const data = resp.data;
        
        setFormData(prev => ({
          ...prev,
          nome: data.nome || prev.nome,
          razao_social: data.nome || prev.razao_social,  // PF: razão social = nome
          nome_fantasia: '',  // PF não tem nome fantasia
          cod_cnae: '',
          nat_jur: ''
        }));
        
        showToast(data.from_cache ? 'Dados carregados do cache SERPRO (CPF)' : `CPF consultado! Nome: ${data.nome}`);
      } else {
        // Consultar CNPJ no SERPRO (fluxo existente)
        const resp = await axios.get(`${API_URL}/api/serpro/cnpj/${digits}`, { headers: getHeaders() });
        const data = resp.data;
        const nomeEmpresa = data.nome_fantasia || data.razao_social || '';
        
        setFormData(prev => ({
          ...prev,
          nome: nomeEmpresa || prev.nome,
          razao_social: data.razao_social || prev.razao_social,
          nome_fantasia: data.nome_fantasia || prev.nome_fantasia,
          cod_cnae: data.cod_cnae || prev.cod_cnae,
          nat_jur: data.nat_jur || prev.nat_jur,
          logradouro: data.logradouro || prev.logradouro,
          numero: data.numero || prev.numero,
          complemento: data.complemento || prev.complemento,
          bairro: data.bairro || prev.bairro,
          cidade: data.cidade || prev.cidade,
          uf: data.uf || prev.uf,
          cep: data.cep || prev.cep
        }));
        
        showToast(data.from_cache ? 'Dados carregados do cache SERPRO' : 'Dados obtidos do SERPRO!');
        
        // Consultar Simples Nacional em paralelo
        try {
          setSimplesLoading(true);
          const simplesResp = await axios.get(`${API_URL}/api/serpro/simples/${digits}`, { headers: getHeaders() });
          setSimplesData(simplesResp.data);
        } catch (simplesErr) {
          console.warn('Erro ao consultar Simples Nacional:', simplesErr);
        } finally {
          setSimplesLoading(false);
        }
      }
    } catch (err) {
      showToast(err?.response?.data?.detail || 'Erro ao consultar SERPRO', 'error');
    } finally {
      setSerproLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const isPF = formData.tp_insc === 2;
    const payload = {
      ...formData,
      tp_insc: formData.tp_insc,
      cnpj: unformatCNPJ(formData.cnpj),
      nrinsc: unformatCNPJ(formData.cnpj),
      ind_coop: !isPF && formData.ind_coop ? parseInt(formData.ind_coop) : null,
      ind_constr: !isPF && formData.ind_constr ? parseInt(formData.ind_constr) : null,
      // Incluir dados do Simples Nacional se foram consultados (só PJ)
      optante_simples: !isPF ? (simplesData?.optante_simples ?? null) : null,
      optante_mei: !isPF ? (simplesData?.optante_mei ?? null) : null,
      data_opcao_simples: !isPF ? (simplesData?.data_opcao_simples ?? null) : null,
      data_opcao_mei: !isPF ? (simplesData?.data_opcao_mei ?? null) : null
    };
    
    try {
      if (editingCompany) {
        await axios.put(`${API_URL}/api/companies/${editingCompany.id}`, payload, { headers: getHeaders() });
        showToast('Empresa atualizada com sucesso!');
      } else {
        await axios.post(`${API_URL}/api/companies`, payload, { headers: getHeaders() });
        showToast('Empresa criada com sucesso!');
      }
      resetForm();
      loadCompanies();
    } catch (err) {
      showToast(err?.response?.data?.detail || 'Erro ao salvar empresa', 'error');
    }
  };

  const handleEdit = (company) => {
    const tpInsc = company.tp_insc || 1;
    setEditingCompany(company);
    setFormData({
      tp_insc: tpInsc,
      cnpj: tpInsc === 2 ? formatCPF(company.cnpj) : formatCNPJ(company.cnpj),
      nome: company.nome || '',
      razao_social: company.razao_social || '',
      nome_fantasia: company.nome_fantasia || '',
      cod_cnae: company.cod_cnae || '',
      nat_jur: company.nat_jur || '',
      ind_coop: company.ind_coop?.toString() || '',
      ind_constr: company.ind_constr?.toString() || '',
      logradouro: company.logradouro || '',
      numero: company.numero || '',
      complemento: company.complemento || '',
      bairro: company.bairro || '',
      cidade: company.cidade || '',
      uf: company.uf || '',
      cep: company.cep || '',
      telefone: company.telefone || '',
      email: company.email || ''
    });
    setShowForm(true);
  };

  const handleDelete = (company) => {
    setCompanyToDelete(company);
    setDeleteConfirmText('');
    setShowDeleteModal(true);
  };

  const confirmDelete = async () => {
    if (deleteConfirmText.toLowerCase() !== 'delete') {
      showToast('Digite "delete" para confirmar', 'error');
      return;
    }
    
    try {
      await axios.delete(`${API_URL}/api/companies/${companyToDelete.id}`, { headers: getHeaders() });
      showToast('Empresa excluída com sucesso!');
      setShowDeleteModal(false);
      setCompanyToDelete(null);
      loadCompanies();
    } catch (err) {
      showToast(err?.response?.data?.detail || 'Erro ao excluir empresa', 'error');
    }
  };

  const criarViaSerpro = async () => {
    const digits = unformatCNPJ(formData.cnpj);
    const isPF = formData.tp_insc === 2;
    
    if (isPF && digits.length !== 11) {
      showToast('CPF deve ter 11 dígitos', 'error');
      return;
    }
    if (!isPF && digits.length !== 14) {
      showToast('CNPJ deve ter 14 dígitos', 'error');
      return;
    }
    
    setSerproLoading(true);
    try {
      const endpoint = isPF 
        ? `${API_URL}/api/companies/from-serpro-cpf/${digits}`
        : `${API_URL}/api/companies/from-serpro/${digits}`;
      
      await axios.post(endpoint, {}, { headers: getHeaders() });
      showToast(isPF ? 'Empregador PF criado via SERPRO!' : 'Empresa criada via SERPRO!');
      resetForm();
      loadCompanies();
    } catch (err) {
      showToast(err?.response?.data?.detail || 'Erro ao criar via SERPRO', 'error');
    } finally {
      setSerproLoading(false);
    }
  };

  const getInitials = (name) => {
    if (!name) return '?';
    return name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();
  };

  const activeCompanies = companies.filter(c => c.nome).length;
  const pendingCompanies = companies.filter(c => !c.nome).length;

  return (
    <div className="companies-page">
      {/* Header */}
      <div className="companies-header">
        <div className="companies-header-content">
          <div className="companies-header-left">
            <div className="companies-icon">🏢</div>
            <div>
              <h1 className="companies-title">Empregadores</h1>
              <p className="companies-subtitle">Gerencie o cadastro de empregadores (PJ e PF)</p>
            </div>
          </div>
          <button className="btn-new-company" onClick={() => { resetForm(); setShowForm(true); }}>
            {Icons.plus}
            Novo Empregador
          </button>
        </div>
      </div>

      {/* Toast */}
      {message.text && (
        <div className={`companies-toast ${message.type}`}>
          {message.type === 'success' ? '✓' : '✕'} {message.text}
        </div>
      )}

      <div className="companies-content">
        {/* Stats */}
        <div className="companies-stats">
          <div className="stat-card">
            <div className="stat-icon total">📊</div>
            <div className="stat-info">
              <h3>{totalItems}</h3>
              <p>Total de Empregadores</p>
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-icon active">✓</div>
            <div className="stat-info">
              <h3>{activeCompanies}</h3>
              <p>Cadastros Completos</p>
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-icon pending">⏳</div>
            <div className="stat-info">
              <h3>{pendingCompanies}</h3>
              <p>Pendentes</p>
            </div>
          </div>
        </div>

        {/* Search */}
        <div className="companies-search-card">
          <div className="search-input-wrapper">
            {Icons.search}
            <input
              className="search-input"
              placeholder="Buscar por CNPJ, CPF, Razão Social ou Nome..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && loadCompanies()}
            />
          </div>
          <button className="btn-search" onClick={() => { setPage(1); loadCompanies(); }}>
            {Icons.search}
            Buscar
          </button>
        </div>

        {/* Table */}
        <div className="companies-table-card">
          <div className="table-header">
            <h2>{Icons.building} Lista de Empregadores <span className="table-header-badge">{companies.length} registros</span></h2>
          </div>

          {loading ? (
            <div className="loading-state">
              <div className="loading-spinner"></div>
              <p>Carregando empresas...</p>
            </div>
          ) : companies.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">📭</div>
              <h3>Nenhum empregador encontrado</h3>
              <p>Clique em "Novo Empregador" para adicionar</p>
            </div>
          ) : (
            <>
              <table className="companies-table">
                <thead>
                  <tr>
                    <th>Empregador</th>
                    <th>CNPJ/CPF</th>
                    <th>Tipo</th>
                    <th>CNAE</th>
                    <th>Localização</th>
                    <th>Simples Nacional</th>
                    <th>Status</th>
                    <th>Ações</th>
                  </tr>
                </thead>
                <tbody>
                  {companies.map((company) => (
                    <tr key={company.id}>
                      <td>
                        <div className="company-cell">
                          <div className="company-avatar">
                            {getInitials(company.nome || company.razao_social)}
                          </div>
                          <div className="company-info">
                            <h4>{company.nome || 'Sem nome'}</h4>
                            <p>{company.razao_social || '—'}</p>
                          </div>
                        </div>
                      </td>
                      <td>
                        <span className="cnpj-cell">{company.tp_insc === 2 ? formatCPF(company.cnpj) : formatCNPJ(company.cnpj)}</span>
                      </td>
                      <td>
                        <span className={`status-badge ${company.tp_insc === 2 ? 'type-pf' : 'type-pj'}`}>
                          {company.tp_insc === 2 ? '👤 PF' : '🏢 PJ'}
                        </span>
                      </td>
                      <td>{company.cod_cnae || '—'}</td>
                      <td>{company.cidade ? `${company.cidade}/${company.uf}` : '—'}</td>
                      <td>
                        {company.optante_simples === true ? (
                          <span className="status-badge simples-sim">✓ Optante</span>
                        ) : company.optante_simples === false ? (
                          <span className="status-badge simples-nao">✗ Não Optante</span>
                        ) : (
                          <span className="status-badge pending">— Não consultado</span>
                        )}
                      </td>
                      <td>
                        {company.nome ? (
                          <span className="status-badge active">✓ Completo</span>
                        ) : (
                          <span className="status-badge pending">⏳ Pendente</span>
                        )}
                      </td>
                      <td>
                        <div className="action-buttons">
                          <button className="btn-action edit" onClick={() => handleEdit(company)} title="Editar">
                            {Icons.edit}
                          </button>
                          <button className="btn-action delete" onClick={() => handleDelete(company)} title="Excluir">
                            {Icons.trash}
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              <div className="pagination">
                <button 
                  className="pagination-btn" 
                  disabled={page <= 1} 
                  onClick={() => setPage(p => p - 1)}
                >
                  {Icons.chevronLeft}
                </button>
                
                {[...Array(Math.min(5, totalPages))].map((_, i) => {
                  const pageNum = i + 1;
                  return (
                    <button
                      key={pageNum}
                      className={`pagination-btn ${page === pageNum ? 'active' : ''}`}
                      onClick={() => setPage(pageNum)}
                    >
                      {pageNum}
                    </button>
                  );
                })}
                
                <span className="pagination-info">de {totalPages}</span>
                
                <button 
                  className="pagination-btn" 
                  disabled={page >= totalPages} 
                  onClick={() => setPage(p => p + 1)}
                >
                  {Icons.chevronRight}
                </button>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Form Modal */}
      {showForm && (
        <div className="modal-overlay" onClick={(e) => e.target === e.currentTarget && resetForm()}>
          <div className="modal-content">
            <div className="modal-header">
              <h2>
                {Icons.building}
                {editingCompany ? 'Editar Empregador' : 'Novo Empregador'}
              </h2>
              <button className="modal-close" onClick={resetForm}>
                {Icons.close}
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="modal-body">
                {/* Tipo de Empregador (PJ/PF) */}
                {!editingCompany && (
                  <div className="form-section">
                    <div className="form-section-title">📋 Tipo de Empregador</div>
                    <div style={{ display: 'flex', gap: '12px', marginTop: '8px' }}>
                      <label style={{
                        display: 'flex', alignItems: 'center', gap: '8px', padding: '12px 20px',
                        borderRadius: '8px', cursor: 'pointer', fontWeight: '600', fontSize: '14px',
                        border: formData.tp_insc === 1 ? '2px solid #3b82f6' : '2px solid #e5e7eb',
                        backgroundColor: formData.tp_insc === 1 ? '#eff6ff' : '#fff',
                        color: formData.tp_insc === 1 ? '#1d4ed8' : '#6b7280',
                        transition: 'all 0.2s'
                      }}>
                        <input type="radio" name="tp_insc" value="1" checked={formData.tp_insc === 1}
                          onChange={handleInputChange} style={{ display: 'none' }} />
                        🏢 Pessoa Jurídica (CNPJ)
                      </label>
                      <label style={{
                        display: 'flex', alignItems: 'center', gap: '8px', padding: '12px 20px',
                        borderRadius: '8px', cursor: 'pointer', fontWeight: '600', fontSize: '14px',
                        border: formData.tp_insc === 2 ? '2px solid #8b5cf6' : '2px solid #e5e7eb',
                        backgroundColor: formData.tp_insc === 2 ? '#f5f3ff' : '#fff',
                        color: formData.tp_insc === 2 ? '#6d28d9' : '#6b7280',
                        transition: 'all 0.2s'
                      }}>
                        <input type="radio" name="tp_insc" value="2" checked={formData.tp_insc === 2}
                          onChange={handleInputChange} style={{ display: 'none' }} />
                        👤 Pessoa Física (CPF)
                      </label>
                    </div>
                  </div>
                )}

                {/* CNPJ/CPF + SERPRO */}
                <div className="form-section">
                  <div className="form-section-title">
                    {Icons.api} {formData.tp_insc === 2 ? 'Dados do CPF' : 'Dados do CNPJ'}
                  </div>
                  <div className="serpro-row">
                    <div className="form-group">
                      <label className="form-label">{formData.tp_insc === 2 ? 'CPF *' : 'CNPJ *'}</label>
                      <input
                        className="form-input"
                        name="cnpj"
                        value={formData.cnpj}
                        onChange={handleInputChange}
                        placeholder={formData.tp_insc === 2 ? '000.000.000-00' : '00.000.000/0000-00'}
                        disabled={!!editingCompany}
                        required
                      />
                    </div>
                    {!editingCompany && (
                      <>
                        <button type="button" className={`btn-serpro ${formData.tp_insc === 2 ? 'btn-serpro-cpf' : ''}`} onClick={consultarSerpro} disabled={serproLoading}>
                          {serproLoading ? '...' : formData.tp_insc === 2 ? '🔍 Consultar SERPRO CPF' : '🔍 Consultar SERPRO'}
                        </button>
                        <button type="button" className={`btn-serpro btn-serpro-create ${formData.tp_insc === 2 ? 'btn-serpro-create-cpf' : ''}`} onClick={criarViaSerpro} disabled={serproLoading}>
                          {serproLoading ? '...' : formData.tp_insc === 2 ? '⚡ Criar via SERPRO' : '⚡ Criar via SERPRO'}
                        </button>
                      </>
                    )}
                  </div>
                  
                  {/* Badge de Simples Nacional / MEI */}
                  {(simplesData || simplesLoading) && (
                    <div className="simples-status-card" style={{
                      marginTop: '12px',
                      padding: '12px 16px',
                      borderRadius: '8px',
                      backgroundColor: simplesData?.optante_simples ? '#dcfce7' : simplesData?.optante_mei ? '#dbeafe' : '#f3f4f6',
                      border: `1px solid ${simplesData?.optante_simples ? '#86efac' : simplesData?.optante_mei ? '#93c5fd' : '#e5e7eb'}`
                    }}>
                      {simplesLoading ? (
                        <span style={{ color: '#6b7280', fontSize: '14px' }}>🔄 Consultando Simples Nacional...</span>
                      ) : simplesData && (
                        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', alignItems: 'center' }}>
                          {/* Simples Nacional */}
                          <span style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '6px',
                            padding: '4px 12px',
                            borderRadius: '16px',
                            fontSize: '13px',
                            fontWeight: '600',
                            backgroundColor: simplesData.optante_simples ? '#22c55e' : '#ef4444',
                            color: 'white'
                          }}>
                            {simplesData.optante_simples ? '✓' : '✕'} Simples Nacional
                          </span>
                          
                          {/* MEI */}
                          <span style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '6px',
                            padding: '4px 12px',
                            borderRadius: '16px',
                            fontSize: '13px',
                            fontWeight: '600',
                            backgroundColor: simplesData.optante_mei ? '#3b82f6' : '#9ca3af',
                            color: 'white'
                          }}>
                            {simplesData.optante_mei ? '✓' : '—'} MEI
                          </span>
                          
                          {/* Datas */}
                          {simplesData.data_opcao_simples && (
                            <span style={{ fontSize: '12px', color: '#6b7280' }}>
                              📅 Opção: {simplesData.data_opcao_simples}
                            </span>
                          )}
                          
                          {simplesData.from_cache && (
                            <span style={{ fontSize: '11px', color: '#9ca3af', marginLeft: 'auto' }}>
                              (cache)
                            </span>
                          )}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {/* Dados do Empregador */}
                <div className="form-section">
                  <div className="form-section-title">{formData.tp_insc === 2 ? '👤 Dados da Pessoa Física' : '🏢 Dados da Empresa'}</div>
                  <div className="form-grid">
                    <div className="form-group full-width">
                      <label className="form-label">{formData.tp_insc === 2 ? 'Nome Completo *' : 'Nome da Empresa *'}</label>
                      <input className="form-input" name="nome" value={formData.nome} onChange={handleInputChange} placeholder={formData.tp_insc === 2 ? 'Nome completo da pessoa física' : 'Nome para exibição'} required />
                    </div>
                    {formData.tp_insc === 1 && (
                      <>
                        <div className="form-group">
                          <label className="form-label">Razão Social</label>
                          <input className="form-input" name="razao_social" value={formData.razao_social} onChange={handleInputChange} />
                        </div>
                        <div className="form-group">
                          <label className="form-label">Nome Fantasia</label>
                          <input className="form-input" name="nome_fantasia" value={formData.nome_fantasia} onChange={handleInputChange} />
                        </div>
                        <div className="form-group">
                          <label className="form-label">CNAE</label>
                          <input className="form-input" name="cod_cnae" value={formData.cod_cnae} onChange={handleInputChange} maxLength={7} />
                        </div>
                        <div className="form-group">
                          <label className="form-label">Natureza Jurídica</label>
                          <input className="form-input" name="nat_jur" value={formData.nat_jur} onChange={handleInputChange} maxLength={4} />
                        </div>
                        <div className="form-group">
                          <label className="form-label">Ind. Cooperativa</label>
                          <select className="form-select" name="ind_coop" value={formData.ind_coop} onChange={handleInputChange}>
                            <option value="">Selecione...</option>
                            <option value="0">0 - Não é cooperativa</option>
                            <option value="1">1 - Cooperativa central</option>
                            <option value="2">2 - Cooperativa singular</option>
                            <option value="3">3 - Cooperativa de produção</option>
                          </select>
                        </div>
                        <div className="form-group">
                          <label className="form-label">Ind. Construtora</label>
                          <select className="form-select" name="ind_constr" value={formData.ind_constr} onChange={handleInputChange}>
                            <option value="">Selecione...</option>
                            <option value="0">0 - Não é construtora</option>
                            <option value="1">1 - Empresa construtora</option>
                          </select>
                        </div>
                      </>
                    )}
                  </div>
                </div>

                {/* Endereço */}
                <div className="form-section">
                  <div className="form-section-title">📍 Endereço</div>
                  <div className="form-grid">
                    <div className="form-group" style={{gridColumn: 'span 2'}}>
                      <label className="form-label">Logradouro</label>
                      <input className="form-input" name="logradouro" value={formData.logradouro} onChange={handleInputChange} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Número</label>
                      <input className="form-input" name="numero" value={formData.numero} onChange={handleInputChange} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Complemento</label>
                      <input className="form-input" name="complemento" value={formData.complemento} onChange={handleInputChange} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Bairro</label>
                      <input className="form-input" name="bairro" value={formData.bairro} onChange={handleInputChange} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Cidade</label>
                      <input className="form-input" name="cidade" value={formData.cidade} onChange={handleInputChange} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">UF</label>
                      <input className="form-input" name="uf" value={formData.uf} onChange={handleInputChange} maxLength={2} style={{textTransform: 'uppercase'}} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">CEP</label>
                      <input className="form-input" name="cep" value={formData.cep} onChange={handleInputChange} maxLength={8} />
                    </div>
                  </div>
                </div>

                {/* Contato */}
                <div className="form-section">
                  <div className="form-section-title">📞 Contato</div>
                  <div className="form-grid form-grid-2">
                    <div className="form-group">
                      <label className="form-label">Telefone</label>
                      <input className="form-input" name="telefone" value={formData.telefone} onChange={handleInputChange} />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Email</label>
                      <input className="form-input" name="email" type="email" value={formData.email} onChange={handleInputChange} />
                    </div>
                  </div>
                </div>
              </div>

              <div className="modal-footer">
                <button type="button" className="btn-cancel" onClick={resetForm}>Cancelar</button>
                <button type="submit" className="btn-save">
                  {Icons.save}
                  {editingCompany ? 'Atualizar' : 'Salvar'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Modal */}
      {showDeleteModal && (
        <div className="modal-overlay" onClick={() => setShowDeleteModal(false)}>
          <div className="modal-content delete-modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-body">
              <div className="delete-icon">⚠️</div>
              <h3>Excluir Empregador</h3>
              <p>
                Você está prestes a excluir <strong>{companyToDelete?.nome || (companyToDelete?.tp_insc === 2 ? `CPF ${formatCPF(companyToDelete?.cnpj)}` : `CNPJ ${formatCNPJ(companyToDelete?.cnpj)}`)}</strong>.
                Esta ação é <strong style={{color: '#ef4444'}}>irreversível</strong>.
              </p>
              <input
                type="text"
                className="delete-confirm-input"
                value={deleteConfirmText}
                onChange={(e) => setDeleteConfirmText(e.target.value)}
                placeholder='Digite "delete" para confirmar'
                autoFocus
              />
              <div className="delete-modal-footer">
                <button className="btn-cancel" onClick={() => setShowDeleteModal(false)}>Cancelar</button>
                <button 
                  className="btn-delete-confirm" 
                  onClick={confirmDelete}
                  disabled={deleteConfirmText.toLowerCase() !== 'delete'}
                  style={{ opacity: deleteConfirmText.toLowerCase() === 'delete' ? 1 : 0.5 }}
                >
                  🗑️ Excluir
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
