import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

// Formatação de CNPJ
const formatCNPJ = (value) => {
  const digits = value.replace(/\D/g, '').slice(0, 14);
  return digits
    .replace(/^(\d{2})(\d)/, '$1.$2')
    .replace(/^(\d{2})\.(\d{3})(\d)/, '$1.$2.$3')
    .replace(/\.(\d{3})(\d)/, '.$1/$2')
    .replace(/(\d{4})(\d)/, '$1-$2');
};

const unformatCNPJ = (value) => value.replace(/\D/g, '');

export default function Companies() {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [editingCompany, setEditingCompany] = useState(null);
  const [serproLoading, setSerproLoading] = useState(false);
  
  // Delete confirmation modal
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [companyToDelete, setCompanyToDelete] = useState(null);
  const [deleteConfirmText, setDeleteConfirmText] = useState('');
  
  // Form state
  const [formData, setFormData] = useState({
    cnpj: '',
    nome: '',
    razao_social: '',
    nome_fantasia: '',
    cod_cnae: '',
    nat_jur: '',
    ind_coop: '',
    ind_constr: '',
    logradouro: '',
    numero: '',
    complemento: '',
    bairro: '',
    cidade: '',
    uf: '',
    cep: '',
    telefone: '',
    email: ''
  });

  // Função para obter headers com token atualizado
  const getHeaders = () => {
    const token = localStorage.getItem('access_token');
    return { Authorization: `Bearer ${token}` };
  };

  const loadCompanies = useCallback(async () => {
    setLoading(true);
    try {
      const params = { page, per_page: 10 };
      if (search) params.search = search;
      
      const resp = await axios.get(`${API_URL}/api/companies`, { headers: getHeaders(), params });
      setCompanies(resp.data.items);
      setTotalPages(Math.ceil(resp.data.total / 10));
    } catch (err) {
      setMessage({ type: 'error', text: 'Erro ao carregar empresas' });
    } finally {
      setLoading(false);
    }
  }, [page, search]);

  useEffect(() => {
    loadCompanies();
  }, [loadCompanies]);

  const resetForm = () => {
    setFormData({
      cnpj: '', nome: '', razao_social: '', nome_fantasia: '', cod_cnae: '', nat_jur: '',
      ind_coop: '', ind_constr: '', logradouro: '', numero: '', complemento: '',
      bairro: '', cidade: '', uf: '', cep: '', telefone: '', email: ''
    });
    setEditingCompany(null);
    setShowForm(false);
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    if (name === 'cnpj') {
      setFormData(prev => ({ ...prev, [name]: formatCNPJ(value) }));
    } else {
      setFormData(prev => ({ ...prev, [name]: value }));
    }
  };

  const consultarSerpro = async () => {
    const cnpj = unformatCNPJ(formData.cnpj);
    if (cnpj.length !== 14) {
      setMessage({ type: 'error', text: 'CNPJ deve ter 14 dígitos' });
      return;
    }
    
    setSerproLoading(true);
    setMessage({ type: '', text: '' });
    
    try {
      const resp = await axios.get(`${API_URL}/api/serpro/cnpj/${cnpj}`, { headers: getHeaders() });
      const data = resp.data;
      
      // Nome: prioridade nome_fantasia > razao_social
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
      
      setMessage({ 
        type: 'success', 
        text: data.from_cache ? 'Dados carregados do cache SERPRO' : 'Dados obtidos do SERPRO com sucesso!'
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
    
    const payload = {
      ...formData,
      cnpj: unformatCNPJ(formData.cnpj),
      ind_coop: formData.ind_coop ? parseInt(formData.ind_coop) : null,
      ind_constr: formData.ind_constr ? parseInt(formData.ind_constr) : null
    };
    
    try {
      if (editingCompany) {
        await axios.put(`${API_URL}/api/companies/${editingCompany.id}`, payload, { headers: getHeaders() });
        setMessage({ type: 'success', text: 'Empresa atualizada com sucesso!' });
      } else {
        await axios.post(`${API_URL}/api/companies`, payload, { headers: getHeaders() });
        setMessage({ type: 'success', text: 'Empresa criada com sucesso!' });
      }
      resetForm();
      loadCompanies();
    } catch (err) {
      const detail = err?.response?.data?.detail || 'Erro ao salvar empresa';
      setMessage({ type: 'error', text: detail });
    }
  };

  const handleEdit = (company) => {
    setEditingCompany(company);
    setFormData({
      cnpj: formatCNPJ(company.cnpj),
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
      setMessage({ type: 'error', text: 'Digite "delete" para confirmar a exclusão' });
      return;
    }
    
    try {
      await axios.delete(`${API_URL}/api/companies/${companyToDelete.id}`, { headers: getHeaders() });
      setMessage({ type: 'success', text: 'Empresa excluída com sucesso!' });
      setShowDeleteModal(false);
      setCompanyToDelete(null);
      setDeleteConfirmText('');
      loadCompanies();
    } catch (err) {
      const detail = err?.response?.data?.detail || 'Erro ao excluir empresa';
      setMessage({ type: 'error', text: detail });
    }
  };

  const cancelDelete = () => {
    setShowDeleteModal(false);
    setCompanyToDelete(null);
    setDeleteConfirmText('');
  };

  const criarViaSerpro = async () => {
    const cnpj = unformatCNPJ(formData.cnpj);
    if (cnpj.length !== 14) {
      setMessage({ type: 'error', text: 'CNPJ deve ter 14 dígitos' });
      return;
    }
    
    setSerproLoading(true);
    try {
      await axios.post(`${API_URL}/api/companies/from-serpro/${cnpj}`, {}, { headers: getHeaders() });
      setMessage({ type: 'success', text: 'Empresa criada via SERPRO com sucesso!' });
      resetForm();
      loadCompanies();
    } catch (err) {
      const detail = err?.response?.data?.detail || 'Erro ao criar empresa via SERPRO';
      setMessage({ type: 'error', text: detail });
    } finally {
      setSerproLoading(false);
    }
  };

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
      paddingBottom: '15px',
      borderBottom: '2px solid #e0e0e0'
    },
    title: { 
      fontSize: '28px', 
      fontWeight: '600', 
      color: '#2c3e50',
      margin: 0,
      display: 'flex',
      alignItems: 'center',
      gap: '10px'
    },
    button: { 
      padding: '12px 24px', 
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', 
      color: 'white', 
      border: 'none', 
      borderRadius: '8px', 
      cursor: 'pointer',
      fontWeight: '500',
      fontSize: '14px',
      transition: 'transform 0.2s, box-shadow 0.2s',
      boxShadow: '0 2px 8px rgba(102, 126, 234, 0.3)'
    },
    buttonSecondary: { 
      padding: '12px 24px', 
      backgroundColor: '#6c757d', 
      color: 'white', 
      border: 'none', 
      borderRadius: '8px', 
      cursor: 'pointer', 
      marginLeft: '10px',
      fontWeight: '500'
    },
    buttonSuccess: { 
      padding: '12px 24px', 
      background: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)', 
      color: 'white', 
      border: 'none', 
      borderRadius: '8px', 
      cursor: 'pointer',
      fontWeight: '500'
    },
    buttonDanger: { 
      padding: '8px 14px', 
      background: 'linear-gradient(135deg, #eb3349 0%, #f45c43 100%)', 
      color: 'white', 
      border: 'none', 
      borderRadius: '6px', 
      cursor: 'pointer', 
      marginLeft: '8px',
      fontSize: '13px',
      fontWeight: '500'
    },
    buttonSmall: { 
      padding: '8px 14px', 
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', 
      color: 'white', 
      border: 'none', 
      borderRadius: '6px', 
      cursor: 'pointer',
      fontSize: '13px',
      fontWeight: '500'
    },
    searchBox: { 
      display: 'flex', 
      gap: '12px', 
      marginBottom: '25px',
      padding: '20px',
      backgroundColor: '#f8f9fa',
      borderRadius: '12px',
      boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
    },
    input: { 
      padding: '12px 16px', 
      border: '2px solid #e0e0e0', 
      borderRadius: '8px', 
      fontSize: '14px',
      transition: 'border-color 0.2s',
      outline: 'none'
    },
    inputFull: { 
      padding: '12px 16px', 
      border: '2px solid #e0e0e0', 
      borderRadius: '8px', 
      fontSize: '14px', 
      width: '100%',
      outline: 'none'
    },
    table: { 
      width: '100%', 
      borderCollapse: 'separate', 
      borderSpacing: '0',
      marginTop: '10px',
      borderRadius: '12px',
      overflow: 'hidden',
      boxShadow: '0 4px 16px rgba(0,0,0,0.08)'
    },
    th: { 
      padding: '16px', 
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', 
      color: 'white',
      textAlign: 'left',
      fontWeight: '600',
      fontSize: '14px',
      textTransform: 'uppercase',
      letterSpacing: '0.5px'
    },
    td: { 
      padding: '14px 16px', 
      borderBottom: '1px solid #eee',
      backgroundColor: 'white',
      fontSize: '14px'
    },
    message: { 
      padding: '14px 20px', 
      borderRadius: '8px', 
      marginBottom: '20px',
      fontWeight: '500'
    },
    messageSuccess: { 
      backgroundColor: '#d4edda', 
      color: '#155724',
      border: '1px solid #c3e6cb'
    },
    messageError: { 
      backgroundColor: '#f8d7da', 
      color: '#721c24',
      border: '1px solid #f5c6cb'
    },
    formGrid: { 
      display: 'grid', 
      gridTemplateColumns: 'repeat(3, 1fr)', 
      gap: '20px', 
      marginBottom: '25px' 
    },
    formGroup: { 
      display: 'flex', 
      flexDirection: 'column' 
    },
    label: { 
      marginBottom: '8px', 
      fontWeight: '600', 
      color: '#495057',
      fontSize: '13px',
      textTransform: 'uppercase',
      letterSpacing: '0.3px'
    },
    pagination: { 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center',
      gap: '15px', 
      marginTop: '25px',
      padding: '15px',
      backgroundColor: '#f8f9fa',
      borderRadius: '8px'
    },
    modal: { 
      position: 'fixed', 
      top: 0, 
      left: 0, 
      right: 0, 
      bottom: 0, 
      backgroundColor: 'rgba(0,0,0,0.6)', 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center', 
      zIndex: 1000,
      backdropFilter: 'blur(4px)'
    },
    modalContent: { 
      backgroundColor: 'white', 
      padding: '35px', 
      borderRadius: '16px', 
      width: '90%', 
      maxWidth: '900px', 
      maxHeight: '90vh', 
      overflow: 'auto',
      boxShadow: '0 20px 60px rgba(0,0,0,0.3)'
    },
    serproBtn: { 
      padding: '12px 20px', 
      background: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)', 
      color: 'white', 
      border: 'none', 
      borderRadius: '8px', 
      cursor: 'pointer',
      fontWeight: '500',
      fontSize: '13px'
    },
    badge: { 
      padding: '6px 12px', 
      borderRadius: '20px', 
      fontSize: '11px', 
      background: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)', 
      color: 'white',
      fontWeight: '600',
      textTransform: 'uppercase',
      letterSpacing: '0.5px'
    },
    companyName: {
      fontWeight: '600',
      color: '#2c3e50',
      fontSize: '14px'
    },
    companyFantasia: {
      color: '#6c757d',
      fontSize: '12px',
      marginTop: '2px'
    }
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h1 style={styles.title}>
          🏢 Cadastro de Empresas
        </h1>
        <button style={styles.button} onClick={() => { resetForm(); setShowForm(true); }}>
          ➕ Nova Empresa
        </button>
      </div>

      {message.text && (
        <div style={{ ...styles.message, ...(message.type === 'success' ? styles.messageSuccess : styles.messageError) }}>
          {message.type === 'success' ? '✅ ' : '❌ '}{message.text}
        </div>
      )}

      <div style={styles.searchBox}>
        <input
          style={{ ...styles.input, flex: 1 }}
          placeholder="🔍 Buscar por CNPJ, Razão Social ou Nome Fantasia..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && loadCompanies()}
        />
        <button style={styles.button} onClick={() => { setPage(1); loadCompanies(); }}>
          Buscar
        </button>
      </div>

      {loading ? (
        <p style={{ textAlign: 'center', padding: '40px', color: '#666' }}>⏳ Carregando...</p>
      ) : (
        <>
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>CNPJ</th>
                <th style={styles.th}>Empresa</th>
                <th style={styles.th}>CNAE</th>
                <th style={styles.th}>Nat. Jurídica</th>
                <th style={styles.th}>Cidade/UF</th>
                <th style={styles.th}>Status</th>
                <th style={styles.th}>Ações</th>
              </tr>
            </thead>
            <tbody>
              {companies.map((company, idx) => (
                <tr key={company.id} style={{ backgroundColor: idx % 2 === 0 ? '#fff' : '#f8f9fa' }}>
                  <td style={styles.td}>
                    <span style={{ fontFamily: 'monospace', fontWeight: '500' }}>{formatCNPJ(company.cnpj)}</span>
                  </td>
                  <td style={styles.td}>
                    <div style={styles.companyName}>
                      {company.nome || `Empresa CNPJ ${formatCNPJ(company.cnpj)}`}
                    </div>
                  </td>
                  <td style={styles.td}>{company.cod_cnae || '—'}</td>
                  <td style={styles.td}>{company.nat_jur || '—'}</td>
                  <td style={styles.td}>{company.cidade ? `${company.cidade}/${company.uf}` : '—'}</td>
                  <td style={styles.td}>
                    {company.nome ? (
                      <span style={styles.badge}>✓ OK</span>
                    ) : (
                      <span style={{ ...styles.badge, background: '#ffc107', color: '#000' }}>PENDENTE</span>
                    )}
                  </td>
                  <td style={styles.td}>
                    <button style={styles.buttonSmall} onClick={() => handleEdit(company)}>✏️ Editar</button>
                    <button style={styles.buttonDanger} onClick={() => handleDelete(company)}>🗑️</button>
                  </td>
                </tr>
              ))}
              {companies.length === 0 && (
                <tr>
                  <td colSpan={7} style={{ ...styles.td, textAlign: 'center', padding: '40px', color: '#666' }}>
                    📭 Nenhuma empresa encontrada
                  </td>
                </tr>
              )}
            </tbody>
          </table>

          <div style={styles.pagination}>
            <button style={styles.buttonSmall} disabled={page <= 1} onClick={() => setPage(p => p - 1)}>
              ← Anterior
            </button>
            <span style={{ fontWeight: '500', color: '#495057' }}>Página {page} de {totalPages}</span>
            <button style={styles.buttonSmall} disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}>
              Próxima →
            </button>
          </div>
        </>
      )}

      {/* Modal de Formulário */}
      {showForm && (
        <div style={styles.modal} onClick={(e) => { if (e.target === e.currentTarget) resetForm(); }}>
          <div style={styles.modalContent}>
            <h2>{editingCompany ? 'Editar Empresa' : 'Nova Empresa'}</h2>
            
            <form onSubmit={handleSubmit}>
              <div style={styles.formGrid}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>CNPJ *</label>
                  <div style={{ display: 'flex', gap: '10px' }}>
                    <input
                      style={{ ...styles.input, flex: 1 }}
                      name="cnpj"
                      value={formData.cnpj}
                      onChange={handleInputChange}
                      placeholder="00.000.000/0000-00"
                      disabled={!!editingCompany}
                      required
                    />
                    {!editingCompany && (
                      <button 
                        type="button" 
                        style={styles.serproBtn} 
                        onClick={consultarSerpro}
                        disabled={serproLoading}
                      >
                        {serproLoading ? '...' : 'SERPRO'}
                      </button>
                    )}
                  </div>
                </div>
                
                <div style={{ ...styles.formGroup, gridColumn: 'span 2' }}>
                  <label style={styles.label}>Nome da Empresa (para exibição) *</label>
                  <input 
                    style={styles.inputFull} 
                    name="nome" 
                    value={formData.nome} 
                    onChange={handleInputChange} 
                    placeholder="Ex: Construtora ABC Ltda"
                    required 
                  />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Razão Social</label>
                  <input style={styles.inputFull} name="razao_social" value={formData.razao_social} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Nome Fantasia</label>
                  <input style={styles.inputFull} name="nome_fantasia" value={formData.nome_fantasia} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>CNAE</label>
                  <input style={styles.inputFull} name="cod_cnae" value={formData.cod_cnae} onChange={handleInputChange} maxLength={7} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Natureza Jurídica</label>
                  <input style={styles.inputFull} name="nat_jur" value={formData.nat_jur} onChange={handleInputChange} maxLength={4} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Indicador Cooperativa</label>
                  <select style={styles.inputFull} name="ind_coop" value={formData.ind_coop} onChange={handleInputChange}>
                    <option value="">Selecione...</option>
                    <option value="0">0 - Não é cooperativa</option>
                    <option value="1">1 - Cooperativa central</option>
                    <option value="2">2 - Cooperativa singular</option>
                    <option value="3">3 - Cooperativa de produção</option>
                  </select>
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Indicador Construtora</label>
                  <select style={styles.inputFull} name="ind_constr" value={formData.ind_constr} onChange={handleInputChange}>
                    <option value="">Selecione...</option>
                    <option value="0">0 - Não é construtora</option>
                    <option value="1">1 - Empresa construtora</option>
                  </select>
                </div>
              </div>

              <h3 style={{ marginTop: '20px', marginBottom: '15px' }}>Endereço</h3>
              <div style={styles.formGrid}>
                <div style={{ ...styles.formGroup, gridColumn: 'span 2' }}>
                  <label style={styles.label}>Logradouro</label>
                  <input style={styles.inputFull} name="logradouro" value={formData.logradouro} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Número</label>
                  <input style={styles.inputFull} name="numero" value={formData.numero} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Complemento</label>
                  <input style={styles.inputFull} name="complemento" value={formData.complemento} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Bairro</label>
                  <input style={styles.inputFull} name="bairro" value={formData.bairro} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>Cidade</label>
                  <input style={styles.inputFull} name="cidade" value={formData.cidade} onChange={handleInputChange} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>UF</label>
                  <input style={styles.inputFull} name="uf" value={formData.uf} onChange={handleInputChange} maxLength={2} />
                </div>
                
                <div style={styles.formGroup}>
                  <label style={styles.label}>CEP</label>
                  <input style={styles.inputFull} name="cep" value={formData.cep} onChange={handleInputChange} maxLength={8} />
                </div>
              </div>

              <h3 style={{ marginTop: '20px', marginBottom: '15px' }}>Contato</h3>
              <div style={styles.formGrid}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>Telefone</label>
                  <input style={styles.inputFull} name="telefone" value={formData.telefone} onChange={handleInputChange} />
                </div>
                
                <div style={{ ...styles.formGroup, gridColumn: 'span 2' }}>
                  <label style={styles.label}>Email</label>
                  <input style={styles.inputFull} name="email" type="email" value={formData.email} onChange={handleInputChange} />
                </div>
              </div>

              <div style={{ marginTop: '30px', display: 'flex', gap: '10px' }}>
                <button type="submit" style={styles.buttonSuccess}>
                  {editingCompany ? 'Atualizar' : 'Salvar'}
                </button>
                {!editingCompany && (
                  <button type="button" style={styles.serproBtn} onClick={criarViaSerpro} disabled={serproLoading}>
                    {serproLoading ? 'Criando...' : 'Criar via SERPRO'}
                  </button>
                )}
                <button type="button" style={styles.buttonSecondary} onClick={resetForm}>
                  Cancelar
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal de confirmação de exclusão */}
      {showDeleteModal && (
        <div 
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0,0,0,0.6)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 9999
          }} 
          onClick={cancelDelete}
        >
          <div 
            style={{
              background: '#fff',
              borderRadius: '12px',
              padding: '30px',
              width: '90%',
              maxWidth: '450px',
              boxShadow: '0 10px 40px rgba(0,0,0,0.3)'
            }} 
            onClick={e => e.stopPropagation()}
          >
            <h2 style={{ color: '#dc3545', marginBottom: '20px', fontSize: '20px' }}>
              ⚠️ Excluir Empresa
            </h2>
            
            <p style={{ marginBottom: '15px', color: '#333' }}>
              Você está prestes a excluir a empresa:
            </p>
            <div style={{ 
              fontWeight: 'bold', 
              background: '#f8f9fa', 
              padding: '15px', 
              borderRadius: '8px',
              marginBottom: '20px',
              border: '1px solid #dee2e6',
              textAlign: 'center'
            }}>
              {companyToDelete?.nome || `CNPJ ${formatCNPJ(companyToDelete?.cnpj || '')}`}
            </div>
            
            <p style={{ marginBottom: '15px', color: '#666' }}>
              Esta ação é <strong style={{ color: '#dc3545' }}>irreversível</strong>. 
              Para confirmar, digite <strong>"delete"</strong> abaixo:
            </p>
            
            <input
              type="text"
              value={deleteConfirmText}
              onChange={(e) => setDeleteConfirmText(e.target.value)}
              placeholder='Digite "delete" para confirmar'
              style={{
                width: '100%',
                padding: '12px',
                border: '2px solid #ddd',
                borderRadius: '8px',
                marginBottom: '25px',
                textAlign: 'center',
                fontSize: '16px',
                boxSizing: 'border-box'
              }}
              autoFocus
            />
            
            <div style={{ display: 'flex', gap: '15px', justifyContent: 'flex-end' }}>
              <button 
                style={{
                  padding: '12px 24px',
                  border: 'none',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  background: '#6c757d',
                  color: '#fff',
                  fontSize: '14px'
                }} 
                onClick={cancelDelete}
              >
                Cancelar
              </button>
              <button 
                style={{
                  padding: '12px 24px',
                  border: 'none',
                  borderRadius: '8px',
                  cursor: deleteConfirmText.toLowerCase() === 'delete' ? 'pointer' : 'not-allowed',
                  background: deleteConfirmText.toLowerCase() === 'delete' ? '#dc3545' : '#ccc',
                  color: '#fff',
                  fontSize: '14px'
                }}
                onClick={confirmDelete}
                disabled={deleteConfirmText.toLowerCase() !== 'delete'}
              >
                🗑️ Excluir
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
