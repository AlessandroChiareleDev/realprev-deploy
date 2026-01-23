import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './DashboardLayout.css';

const Tabelas = () => {
  const [activeTab, setActiveTab] = useState('cnae');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ text: '', type: '' });
  const [isAdmin, setIsAdmin] = useState(false);
  
  // CNAE state
  const [cnaeRegistros, setCnaeRegistros] = useState([]);
  const [cnaeTotal, setCnaeTotal] = useState(0);
  const [cnaeFiltro, setCnaeFiltro] = useState({ codcnae: '', codfpas: '' });
  const [cnaePagina, setCnaePagina] = useState(0);
  const [cnaeEditando, setCnaeEditando] = useState(null);
  const [cnaeCriando, setCnaeCriando] = useState(false);
  const [cnaeForm, setCnaeForm] = useState({
    codcnae: '', cnae_org: '', codfpas: '', rat: '', descr_ativ: '',
    cod_terc: '', op_simples: '', mei: '', tipo: '', dtinicio: ''
  });
  
  // FPAS state
  const [fpasRegistros, setFpasRegistros] = useState([]);
  const [fpasTotal, setFpasTotal] = useState(0);
  const [fpasFiltro, setFpasFiltro] = useState({ codfpas: '', tipo_contribuicao: '' });
  const [fpasPagina, setFpasPagina] = useState(0);
  const [fpasEditando, setFpasEditando] = useState(null);
  const [fpasCriando, setFpasCriando] = useState(false);
  const [fpasForm, setFpasForm] = useState({
    codfpas: '', tipo_contribuicao: '', percentual: '', cod_receita: '',
    cod_terc: '', ini_per: '', fim_per: '', coop: '', ccp: '', agro: '', dtinicio: ''
  });

  const REGISTROS_POR_PAGINA = 100;

  const token = localStorage.getItem('access_token');

  // Verificar se o usuário é admin
  useEffect(() => {
    try {
      if (token) {
        const parts = token.split('.');
        if (parts.length === 3) {
          const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
          const jsonPayload = decodeURIComponent(atob(base64).split('').map(function(c) {
            return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
          }).join(''));
          const payload = JSON.parse(jsonPayload);
          setIsAdmin(payload.role === 'admin');
        }
      }
    } catch (e) {
      setIsAdmin(false);
    }
  }, [token]);

  // Carregar registros ao montar
  useEffect(() => {
    if (activeTab === 'cnae') {
      buscarCnae();
    } else {
      buscarFpas();
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTab]);

  const showMessage = (text, type = 'info') => {
    setMessage({ text, type });
    setTimeout(() => setMessage({ text: '', type: '' }), 5000);
  };

  // Função para formatar CNAE Organizado no padrão 0000-0/00
  const formatCnaeOrg = (value) => {
    // Remove tudo que não é dígito
    const cleaned = ('' + value).replace(/\D/g, '');
    
    // Aplica a máscara 0000-0/00
    let formatted = '';
    for (let i = 0; i < cleaned.length && i < 7; i++) {
      if (i === 4) formatted += '-';
      if (i === 5) formatted += '/';
      formatted += cleaned[i];
    }
    
    return formatted;
  };

  // ==================== CNAE ====================
  
  const buscarCnae = async (pagina = 0) => {
    setLoading(true);
    try {
      const params = {};
      if (cnaeFiltro.codcnae) params.codcnae = cnaeFiltro.codcnae;
      if (cnaeFiltro.codfpas) params.codfpas = cnaeFiltro.codfpas;
      params.limit = REGISTROS_POR_PAGINA;
      params.skip = pagina * REGISTROS_POR_PAGINA;

      const response = await axios.get('http://localhost:8001/tabelas/cnae/', {
        params,
        headers: { Authorization: `Bearer ${token}` }
      });

      setCnaeRegistros(response.data.registros || []);
      setCnaeTotal(response.data.total || 0);
      setCnaePagina(pagina);
    } catch (error) {
      showMessage(`Erro ao buscar CNAE: ${error.response?.data?.detail || error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const cnaeProximaPagina = () => {
    const totalPaginas = Math.ceil(cnaeTotal / REGISTROS_POR_PAGINA);
    if (cnaePagina < totalPaginas - 1) {
      buscarCnae(cnaePagina + 1);
    }
  };

  const cnaeAnteriorPagina = () => {
    if (cnaePagina > 0) {
      buscarCnae(cnaePagina - 1);
    }
  };

  const iniciarCriacaoCnae = () => {
    setCnaeForm({
      codcnae: '', cnae_org: '', codfpas: '', rat: '', descr_ativ: '',
      cod_terc: '', op_simples: '', mei: '', tipo: '', dtinicio: new Date().toISOString().split('T')[0]
    });
    setCnaeCriando(true);
    setCnaeEditando(null);
  };

  const iniciarEdicaoCnae = (registro) => {
    setCnaeForm({
      codcnae: registro.codcnae,
      cnae_org: registro.cnae_org || '',
      codfpas: registro.codfpas,
      rat: registro.rat?.toString() || '',
      descr_ativ: registro.descr_ativ || '',
      cod_terc: registro.cod_terc,
      op_simples: registro.op_simples || '',
      mei: registro.mei || '',
      tipo: registro.tipo || '',
      dtinicio: new Date().toISOString().split('T')[0]  // Nova data de início
    });
    setCnaeEditando(registro);
    setCnaeCriando(false);
  };

  const salvarCnae = async () => {
    if (!cnaeForm.codcnae || !cnaeForm.codfpas || !cnaeForm.cod_terc || !cnaeForm.rat || !cnaeForm.dtinicio) {
      showMessage('Preencha todos os campos obrigatórios: Código CNAE, FPAS, Cód. Terceiros, RAT e Data Início.', 'error');
      return;
    }

    setLoading(true);
    try {
      if (cnaeCriando) {
        await axios.post('http://localhost:8001/tabelas/cnae/', cnaeForm, {
          headers: { Authorization: `Bearer ${token}` }
        });
        showMessage('CNAE criado com sucesso!', 'success');
      } else if (cnaeEditando) {
        await axios.put(
          `http://localhost:8001/tabelas/cnae/${cnaeEditando.codcnae}/${cnaeEditando.codfpas}/${cnaeEditando.cod_terc}`,
          cnaeForm,
          { headers: { Authorization: `Bearer ${token}` } }
        );
        showMessage('CNAE alterado com sucesso!', 'success');
      }
      
      setCnaeCriando(false);
      setCnaeEditando(null);
      buscarCnae();
    } catch (error) {
      showMessage(`Erro ao salvar CNAE: ${error.response?.data?.detail || error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const cancelarEdicaoCnae = () => {
    setCnaeCriando(false);
    setCnaeEditando(null);
  };

  // ==================== FPAS ====================
  
  const buscarFpas = async (pagina = 0) => {
    setLoading(true);
    try {
      const params = {};
      if (fpasFiltro.codfpas) params.codfpas = fpasFiltro.codfpas;
      if (fpasFiltro.tipo_contribuicao) params.tipo_contribuicao = fpasFiltro.tipo_contribuicao;
      params.limit = REGISTROS_POR_PAGINA;
      params.skip = pagina * REGISTROS_POR_PAGINA;

      const response = await axios.get('http://localhost:8001/tabelas/fpas/', {
        params,
        headers: { Authorization: `Bearer ${token}` }
      });

      setFpasRegistros(response.data.registros || []);
      setFpasTotal(response.data.total || 0);
      setFpasPagina(pagina);
    } catch (error) {
      showMessage(`Erro ao buscar FPAS: ${error.response?.data?.detail || error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const fpasProximaPagina = () => {
    const totalPaginas = Math.ceil(fpasTotal / REGISTROS_POR_PAGINA);
    if (fpasPagina < totalPaginas - 1) {
      buscarFpas(fpasPagina + 1);
    }
  };

  const fpasAnteriorPagina = () => {
    if (fpasPagina > 0) {
      buscarFpas(fpasPagina - 1);
    }
  };

  const iniciarCriacaoFpas = () => {
    setFpasForm({
      codfpas: '', tipo_contribuicao: '', percentual: '', cod_receita: '',
      cod_terc: '', ini_per: '', fim_per: '', coop: '', ccp: '',
      agro: '', dtinicio: new Date().toISOString().split('T')[0]
    });
    setFpasCriando(true);
    setFpasEditando(null);
  };

  const iniciarEdicaoFpas = (registro) => {
    setFpasForm({
      codfpas: registro.codfpas,
      tipo_contribuicao: registro.tipo_contribuicao || '',
      percentual: registro.percentual?.toString() || '',
      cod_receita: registro.cod_receita || '',
      cod_terc: registro.cod_terc || '',
      ini_per: registro.ini_per || '',
      fim_per: registro.fim_per || '',
      coop: registro.coop || '',
      ccp: registro.ccp || '',
      agro: registro.agro || '',
      dtinicio: new Date().toISOString().split('T')[0]  // Nova data de início
    });
    setFpasEditando(registro);
    setFpasCriando(false);
  };

  const salvarFpas = async () => {
    const requiredFields = ['codfpas', 'tipo_contribuicao', 'percentual', 'cod_receita', 'coop', 'ccp', 'agro', 'dtinicio'];
    const missing = requiredFields.filter(f => !fpasForm[f]);
    
    if (missing.length > 0) {
      showMessage(`Preencha todos os campos obrigatórios: ${missing.join(', ')}`, 'error');
      return;
    }

    setLoading(true);
    try {
      if (fpasCriando) {
        await axios.post('http://localhost:8001/tabelas/fpas/', fpasForm, {
          headers: { Authorization: `Bearer ${token}` }
        });
        showMessage('FPAS criado com sucesso!', 'success');
      } else if (fpasEditando) {
        await axios.put(
          `http://localhost:8001/tabelas/fpas/${fpasEditando.id}`,
          fpasForm,
          { headers: { Authorization: `Bearer ${token}` } }
        );
        showMessage('FPAS alterado com sucesso!', 'success');
      }
      
      setFpasCriando(false);
      setFpasEditando(null);
      buscarFpas();
    } catch (error) {
      showMessage(`Erro ao salvar FPAS: ${error.response?.data?.detail || error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const cancelarEdicaoFpas = () => {
    setFpasCriando(false);
    setFpasEditando(null);
  };

  const formatDate = (dateStr) => {
    if (!dateStr) return '-';
    // Evitar problema de fuso horário parseando a data como local
    const parts = dateStr.split('-');
    if (parts.length === 3) {
      return `${parts[2]}/${parts[1]}/${parts[0]}`;
    }
    return new Date(dateStr).toLocaleDateString('pt-BR');
  };

  // ==================== RENDER ====================

  return (
    <div className="settings-container">
      <h2 className="form-title">Tabelas de Referência</h2>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
        <button
          className={`gradient-button ${activeTab === 'cnae' ? '' : 'secondary'}`}
          onClick={() => setActiveTab('cnae')}
          style={{ 
            backgroundColor: activeTab === 'cnae' ? '#007bff' : '#6c757d',
            flex: 1
          }}
        >
          📋 CNAE
        </button>
        <button
          className={`gradient-button ${activeTab === 'fpas' ? '' : 'secondary'}`}
          onClick={() => setActiveTab('fpas')}
          style={{ 
            backgroundColor: activeTab === 'fpas' ? '#007bff' : '#6c757d',
            flex: 1
          }}
        >
          📑 FPAS
        </button>
      </div>

      {/* Mensagem */}
      {message.text && (
        <div 
          className="card" 
          style={{ 
            marginBottom: '20px', 
            padding: '10px', 
            backgroundColor: message.type === 'error' ? '#ffebee' : message.type === 'success' ? '#e8f5e9' : '#e3f2fd',
            color: message.type === 'error' ? '#c62828' : message.type === 'success' ? '#2e7d32' : '#1565c0'
          }}
        >
          <p style={{ margin: 0, fontWeight: 'bold' }}>{message.text}</p>
        </div>
      )}

      {/* ==================== TAB CNAE ==================== */}
      {activeTab === 'cnae' && (
        <>
          {/* Filtros CNAE */}
          <div className="card" style={{ marginBottom: '20px' }}>
            <h3 className="card-title">Filtrar CNAE</h3>
            <div className="form-row">
              <div className="form-group">
                <label>Código CNAE</label>
                <input
                  type="text"
                  value={cnaeFiltro.codcnae}
                  onChange={(e) => setCnaeFiltro({ ...cnaeFiltro, codcnae: e.target.value })}
                  placeholder="Ex: 0111301"
                  maxLength={7}
                />
              </div>
              <div className="form-group">
                <label>Código FPAS</label>
                <input
                  type="text"
                  value={cnaeFiltro.codfpas}
                  onChange={(e) => setCnaeFiltro({ ...cnaeFiltro, codfpas: e.target.value })}
                  placeholder="Ex: 787"
                  maxLength={3}
                />
              </div>
            </div>
            <div className="button-group" style={{ marginTop: '1rem' }}>
              <button className="gradient-button" onClick={() => { setCnaePagina(0); buscarCnae(0); }} disabled={loading}>
                {loading ? 'Buscando...' : '🔍 Buscar'}
              </button>
              {isAdmin && (
                <button 
                  className="gradient-button" 
                  onClick={iniciarCriacaoCnae}
                  style={{ marginLeft: '10px', backgroundColor: '#28a745' }}
                >
                  ➕ Novo CNAE
                </button>
              )}
            </div>
          </div>

          {/* Formulário de Criação/Edição CNAE */}
          {(cnaeCriando || cnaeEditando) && isAdmin && (
            <div className="card" style={{ marginBottom: '20px', border: '2px solid #007bff' }}>
              <h3 className="card-title">
                {cnaeCriando ? '➕ Novo CNAE' : `✏️ Editar CNAE ${cnaeEditando.codcnae}`}
              </h3>
              
              <div className="form-row">
                <div className="form-group">
                  <label>Código CNAE *</label>
                  <input
                    type="text"
                    value={cnaeForm.codcnae}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, codcnae: e.target.value })}
                    maxLength={7}
                    disabled={!!cnaeEditando}
                  />
                </div>
                <div className="form-group">
                  <label>CNAE Organizado</label>
                  <input
                    type="text"
                    value={cnaeForm.cnae_org}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, cnae_org: formatCnaeOrg(e.target.value) })}
                    maxLength={9}
                    placeholder="0000-0/00"
                  />
                </div>
                <div className="form-group">
                  <label>Código FPAS *</label>
                  <input
                    type="text"
                    value={cnaeForm.codfpas}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, codfpas: e.target.value })}
                    maxLength={3}
                    disabled={!!cnaeEditando}
                  />
                </div>
                <div className="form-group">
                  <label>Cód. Terceiros *</label>
                  <input
                    type="text"
                    value={cnaeForm.cod_terc}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, cod_terc: e.target.value })}
                    maxLength={4}
                    disabled={!!cnaeEditando}
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>RAT *</label>
                  <input
                    type="text"
                    value={cnaeForm.rat}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, rat: e.target.value })}
                    placeholder="Ex: 0.0200"
                  />
                </div>
                <div className="form-group">
                  <label>Opção Simples</label>
                  <select
                    value={cnaeForm.op_simples}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, op_simples: e.target.value })}
                  >
                    <option value="">Selecione</option>
                    <option value="Sim">Sim</option>
                    <option value="Não">Não</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>MEI</label>
                  <select
                    value={cnaeForm.mei}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, mei: e.target.value })}
                  >
                    <option value="">Selecione</option>
                    <option value="Sim">Sim</option>
                    <option value="Não">Não</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Tipo</label>
                  <select
                    value={cnaeForm.tipo}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, tipo: e.target.value })}
                  >
                    <option value="">Selecione</option>
                    <option value="Outros">Outros</option>
                    <option value="Cooperativa">Cooperativa</option>
                    <option value="Rural (Folha de Pagamento)">Rural (Folha de Pagamento)</option>
                    <option value="Agroindústria">Agroindústria</option>
                  </select>
                </div>
              </div>

              <div className="form-row">
                <div className="form-group" style={{ flex: 2 }}>
                  <label>Descrição Atividade</label>
                  <input
                    type="text"
                    value={cnaeForm.descr_ativ}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, descr_ativ: e.target.value })}
                    maxLength={200}
                  />
                </div>
                <div className="form-group">
                  <label>Data Início Vigência *</label>
                  <input
                    type="date"
                    value={cnaeForm.dtinicio}
                    onChange={(e) => setCnaeForm({ ...cnaeForm, dtinicio: e.target.value })}
                  />
                </div>
              </div>

              {cnaeEditando && (
                <p style={{ fontSize: '0.85em', color: '#666', marginTop: '10px' }}>
                  ⚠️ Ao salvar, o registro atual terá sua data fim definida como o dia anterior à nova data de início.
                  Um novo registro será criado com os dados informados.
                </p>
              )}

              <div className="button-group" style={{ marginTop: '1rem' }}>
                <button className="gradient-button" onClick={salvarCnae} disabled={loading}>
                  {loading ? 'Salvando...' : '💾 Salvar'}
                </button>
                <button 
                  className="gradient-button" 
                  onClick={cancelarEdicaoCnae}
                  style={{ marginLeft: '10px', backgroundColor: '#6c757d' }}
                >
                  ❌ Cancelar
                </button>
              </div>
            </div>
          )}

          {/* Tabela CNAE */}
          {cnaeRegistros.length > 0 && (
            <div className="card">
              <h3 className="card-title">Registros CNAE ({cnaeTotal} encontrados)</h3>
              <div style={{ overflow: 'auto', maxHeight: '500px' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85em' }}>
                  <thead style={{ position: 'sticky', top: 0, zIndex: 1 }}>
                    <tr style={{ backgroundColor: '#f5f5f5' }}>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>CNAE</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>FPAS</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>RAT</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>Cód.Terc</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>Op.Simples</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>MEI</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>Tipo</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>Descrição</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>Início</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>Fim</th>
                      {isAdmin && <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>Ações</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {cnaeRegistros.map((reg, idx) => {
                      const isInativo = reg.dtfim && new Date(reg.dtfim) < new Date();
                      return (
                        <tr key={idx} style={{ 
                          backgroundColor: isInativo ? '#f8d7da' : (idx % 2 === 0 ? 'white' : '#fafafa'),
                          opacity: isInativo ? 0.7 : 1
                        }}>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.codcnae}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.codfpas}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.rat}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.cod_terc}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.op_simples || '-'}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.mei || '-'}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.tipo || '-'}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', maxWidth: '200px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={reg.descr_ativ}>
                            {reg.descr_ativ || '-'}
                          </td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{formatDate(reg.dtinicio)}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{formatDate(reg.dtfim)}</td>
                          {isAdmin && (
                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>
                              {!isInativo ? (
                                <button 
                                  onClick={() => iniciarEdicaoCnae(reg)}
                                  style={{ 
                                    padding: '4px 8px', 
                                    cursor: 'pointer',
                                    backgroundColor: '#007bff',
                                    color: 'white',
                                    border: 'none',
                                    borderRadius: '4px'
                                  }}
                                >
                                  ✏️
                                </button>
                              ) : (
                                <span style={{ color: '#999', fontSize: '0.8em' }}>Histórico</span>
                              )}
                            </td>
                          )}
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              
              {/* Controles de Paginação CNAE */}
              {cnaeTotal > REGISTROS_POR_PAGINA && (
                <div style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center', 
                  marginTop: '15px',
                  padding: '10px',
                  backgroundColor: '#f5f5f5',
                  borderRadius: '4px'
                }}>
                  <span style={{ fontSize: '0.9em', color: '#666' }}>
                    Mostrando {cnaePagina * REGISTROS_POR_PAGINA + 1} - {Math.min((cnaePagina + 1) * REGISTROS_POR_PAGINA, cnaeTotal)} de {cnaeTotal}
                  </span>
                  <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                    <button
                      onClick={cnaeAnteriorPagina}
                      disabled={cnaePagina === 0 || loading}
                      style={{
                        padding: '6px 12px',
                        cursor: cnaePagina === 0 ? 'not-allowed' : 'pointer',
                        backgroundColor: cnaePagina === 0 ? '#ccc' : '#007bff',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px'
                      }}
                    >
                      ◀ Anterior
                    </button>
                    <span style={{ fontSize: '0.9em', fontWeight: 'bold' }}>
                      Página {cnaePagina + 1} de {Math.ceil(cnaeTotal / REGISTROS_POR_PAGINA)}
                    </span>
                    <button
                      onClick={cnaeProximaPagina}
                      disabled={cnaePagina >= Math.ceil(cnaeTotal / REGISTROS_POR_PAGINA) - 1 || loading}
                      style={{
                        padding: '6px 12px',
                        cursor: cnaePagina >= Math.ceil(cnaeTotal / REGISTROS_POR_PAGINA) - 1 ? 'not-allowed' : 'pointer',
                        backgroundColor: cnaePagina >= Math.ceil(cnaeTotal / REGISTROS_POR_PAGINA) - 1 ? '#ccc' : '#007bff',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px'
                      }}
                    >
                      Próxima ▶
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}

          {cnaeRegistros.length === 0 && !loading && (
            <div className="card">
              <p style={{ textAlign: 'center', color: '#666' }}>
                Nenhum registro CNAE encontrado. Use os filtros acima ou clique em "Buscar".
              </p>
            </div>
          )}
        </>
      )}

      {/* ==================== TAB FPAS ==================== */}
      {activeTab === 'fpas' && (
        <>
          {/* Filtros FPAS */}
          <div className="card" style={{ marginBottom: '20px' }}>
            <h3 className="card-title">Filtrar FPAS</h3>
            <div className="form-row">
              <div className="form-group">
                <label>Código FPAS</label>
                <input
                  type="text"
                  value={fpasFiltro.codfpas}
                  onChange={(e) => setFpasFiltro({ ...fpasFiltro, codfpas: e.target.value })}
                  placeholder="Ex: 787"
                  maxLength={3}
                />
              </div>
              <div className="form-group">
                <label>Tipo de Contribuição</label>
                <input
                  type="text"
                  value={fpasFiltro.tipo_contribuicao}
                  onChange={(e) => setFpasFiltro({ ...fpasFiltro, tipo_contribuicao: e.target.value })}
                  placeholder="Ex: Empresa"
                />
              </div>
            </div>
            <div className="button-group" style={{ marginTop: '1rem' }}>
              <button className="gradient-button" onClick={() => { setFpasPagina(0); buscarFpas(0); }} disabled={loading}>
                {loading ? 'Buscando...' : '🔍 Buscar'}
              </button>
              {isAdmin && (
                <button 
                  className="gradient-button" 
                  onClick={iniciarCriacaoFpas}
                  style={{ marginLeft: '10px', backgroundColor: '#28a745' }}
                >
                  ➕ Novo FPAS
                </button>
              )}
            </div>
          </div>

          {/* Formulário de Criação/Edição FPAS */}
          {(fpasCriando || fpasEditando) && isAdmin && (
            <div className="card" style={{ marginBottom: '20px', border: '2px solid #007bff' }}>
              <h3 className="card-title">
                {fpasCriando ? '➕ Novo FPAS' : `✏️ Editar FPAS ID ${fpasEditando.id}`}
              </h3>
              
              <div className="form-row">
                <div className="form-group">
                  <label>Código FPAS *</label>
                  <input
                    type="text"
                    value={fpasForm.codfpas}
                    onChange={(e) => setFpasForm({ ...fpasForm, codfpas: e.target.value })}
                    maxLength={3}
                  />
                </div>
                <div className="form-group" style={{ flex: 2 }}>
                  <label>Tipo de Contribuição *</label>
                  <input
                    type="text"
                    value={fpasForm.tipo_contribuicao}
                    onChange={(e) => setFpasForm({ ...fpasForm, tipo_contribuicao: e.target.value })}
                    maxLength={70}
                  />
                </div>
                <div className="form-group">
                  <label>Percentual *</label>
                  <input
                    type="text"
                    value={fpasForm.percentual}
                    onChange={(e) => setFpasForm({ ...fpasForm, percentual: e.target.value })}
                    placeholder="Ex: 0.2000"
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Código Receita *</label>
                  <input
                    type="text"
                    value={fpasForm.cod_receita}
                    onChange={(e) => setFpasForm({ ...fpasForm, cod_receita: e.target.value })}
                    maxLength={6}
                  />
                </div>
                <div className="form-group">
                  <label>Cód. Terceiros</label>
                  <input
                    type="text"
                    value={fpasForm.cod_terc}
                    onChange={(e) => setFpasForm({ ...fpasForm, cod_terc: e.target.value })}
                    maxLength={4}
                  />
                </div>
                <div className="form-group">
                  <label>Início Período</label>
                  <input
                    type="date"
                    value={fpasForm.ini_per}
                    onChange={(e) => setFpasForm({ ...fpasForm, ini_per: e.target.value })}
                  />
                </div>
                <div className="form-group">
                  <label>Fim Período</label>
                  <input
                    type="date"
                    value={fpasForm.fim_per}
                    onChange={(e) => setFpasForm({ ...fpasForm, fim_per: e.target.value })}
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Coop *</label>
                  <select
                    value={fpasForm.coop}
                    onChange={(e) => setFpasForm({ ...fpasForm, coop: e.target.value })}
                  >
                    <option value="">Selecione</option>
                    <option value="S">S</option>
                    <option value="N">N</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>CCP *</label>
                  <select
                    value={fpasForm.ccp}
                    onChange={(e) => setFpasForm({ ...fpasForm, ccp: e.target.value })}
                  >
                    <option value="">Selecione</option>
                    <option value="S">S</option>
                    <option value="N">N</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Agro *</label>
                  <select
                    value={fpasForm.agro}
                    onChange={(e) => setFpasForm({ ...fpasForm, agro: e.target.value })}
                  >
                    <option value="">Selecione</option>
                    <option value="S">S</option>
                    <option value="N">N</option>
                  </select>
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Data Início Vigência *</label>
                  <input
                    type="date"
                    value={fpasForm.dtinicio}
                    onChange={(e) => setFpasForm({ ...fpasForm, dtinicio: e.target.value })}
                  />
                </div>
              </div>

              {fpasEditando && (
                <p style={{ fontSize: '0.85em', color: '#666', marginTop: '10px' }}>
                  ⚠️ Ao salvar, o registro atual terá sua data fim definida como o dia anterior à nova data de início.
                  Um novo registro será criado com os dados informados.
                </p>
              )}

              <div className="button-group" style={{ marginTop: '1rem' }}>
                <button className="gradient-button" onClick={salvarFpas} disabled={loading}>
                  {loading ? 'Salvando...' : '💾 Salvar'}
                </button>
                <button 
                  className="gradient-button" 
                  onClick={cancelarEdicaoFpas}
                  style={{ marginLeft: '10px', backgroundColor: '#6c757d' }}
                >
                  ❌ Cancelar
                </button>
              </div>
            </div>
          )}

          {/* Tabela FPAS */}
          {fpasRegistros.length > 0 && (
            <div className="card">
              <h3 className="card-title">Registros FPAS ({fpasTotal} encontrados)</h3>
              <div style={{ overflow: 'auto', maxHeight: '500px' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85em' }}>
                  <thead style={{ position: 'sticky', top: 0, zIndex: 1 }}>
                    <tr style={{ backgroundColor: '#f5f5f5' }}>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>ID</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>FPAS</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>Tipo Contribuição</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right', backgroundColor: '#f5f5f5' }}>Percentual</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left', backgroundColor: '#f5f5f5' }}>Cód.Receita</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>Coop</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>CCP</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>Agro</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>Início</th>
                      <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>Fim</th>
                      {isAdmin && <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', backgroundColor: '#f5f5f5' }}>Ações</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {fpasRegistros.map((reg, idx) => {
                      const isInativo = reg.dtfim && new Date(reg.dtfim) < new Date();
                      return (
                        <tr key={reg.id} style={{ 
                          backgroundColor: isInativo ? '#f8d7da' : (idx % 2 === 0 ? 'white' : '#fafafa'),
                          opacity: isInativo ? 0.7 : 1
                        }}>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.id}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.codfpas}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', maxWidth: '150px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={reg.tipo_contribuicao}>
                            {reg.tipo_contribuicao}
                          </td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{reg.percentual}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd' }}>{reg.cod_receita}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{reg.coop}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{reg.ccp}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{reg.agro}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{formatDate(reg.dtinicio)}</td>
                          <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{formatDate(reg.dtfim)}</td>
                          {isAdmin && (
                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>
                              {!isInativo ? (
                                <button 
                                  onClick={() => iniciarEdicaoFpas(reg)}
                                  style={{ 
                                    padding: '4px 8px', 
                                    cursor: 'pointer',
                                    backgroundColor: '#007bff',
                                    color: 'white',
                                    border: 'none',
                                    borderRadius: '4px'
                                  }}
                                >
                                  ✏️
                                </button>
                              ) : (
                                <span style={{ color: '#999', fontSize: '0.8em' }}>Histórico</span>
                              )}
                            </td>
                          )}
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              
              {/* Controles de Paginação FPAS */}
              {fpasTotal > REGISTROS_POR_PAGINA && (
                <div style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center', 
                  marginTop: '15px',
                  padding: '10px',
                  backgroundColor: '#f5f5f5',
                  borderRadius: '4px'
                }}>
                  <span style={{ fontSize: '0.9em', color: '#666' }}>
                    Mostrando {fpasPagina * REGISTROS_POR_PAGINA + 1} - {Math.min((fpasPagina + 1) * REGISTROS_POR_PAGINA, fpasTotal)} de {fpasTotal}
                  </span>
                  <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                    <button
                      onClick={fpasAnteriorPagina}
                      disabled={fpasPagina === 0 || loading}
                      style={{
                        padding: '6px 12px',
                        cursor: fpasPagina === 0 ? 'not-allowed' : 'pointer',
                        backgroundColor: fpasPagina === 0 ? '#ccc' : '#007bff',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px'
                      }}
                    >
                      ◀ Anterior
                    </button>
                    <span style={{ fontSize: '0.9em', fontWeight: 'bold' }}>
                      Página {fpasPagina + 1} de {Math.ceil(fpasTotal / REGISTROS_POR_PAGINA)}
                    </span>
                    <button
                      onClick={fpasProximaPagina}
                      disabled={fpasPagina >= Math.ceil(fpasTotal / REGISTROS_POR_PAGINA) - 1 || loading}
                      style={{
                        padding: '6px 12px',
                        cursor: fpasPagina >= Math.ceil(fpasTotal / REGISTROS_POR_PAGINA) - 1 ? 'not-allowed' : 'pointer',
                        backgroundColor: fpasPagina >= Math.ceil(fpasTotal / REGISTROS_POR_PAGINA) - 1 ? '#ccc' : '#007bff',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px'
                      }}
                    >
                      Próxima ▶
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}

          {fpasRegistros.length === 0 && !loading && (
            <div className="card">
              <p style={{ textAlign: 'center', color: '#666' }}>
                Nenhum registro FPAS encontrado. Use os filtros acima ou clique em "Buscar".
              </p>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default Tabelas;
