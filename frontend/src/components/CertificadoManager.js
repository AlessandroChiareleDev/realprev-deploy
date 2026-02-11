import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './CertificadoManager.css';

const CertificadoManager = () => {
    const [certificado, setCertificado] = useState(null);
    const [procuracoes, setProcuracoes] = useState([]);
    const [loading, setLoading] = useState(false);
    const [syncingProcuracoes, setSyncingProcuracoes] = useState(false);
    const [showUploadModal, setShowUploadModal] = useState(false);
    const [uploadForm, setUploadForm] = useState({
        file: null,
        senha: ''
    });
    const [message, setMessage] = useState({ type: '', text: '' });
    const [showAddProcModal, setShowAddProcModal] = useState(false);
    const [editingProcId, setEditingProcId] = useState(null);
    const [addProcForm, setAddProcForm] = useState({
        cnpj_cpf_outorgante: '',
        nome_outorgante: '',
        data_inicio: '',
        data_fim: '',
        tipos_eventos: 'S-1000,S-2200,S-2500,S-2501'
    });

    useEffect(() => {
        loadCertificado();
        loadProcuracoes();
    }, []);

    const loadCertificado = async () => {
        try {
            const token = localStorage.getItem('access_token');
            
            if (!token) {
                setCertificado(null);
                return;
            }
            
            const response = await axios.get('http://localhost:8001/api/certificado/ativo', {
                headers: { Authorization: `Bearer ${token}` }
            });

            if (response.data.success) {
                setCertificado(response.data.certificado);
            } else {
                setCertificado(null);
            }
        } catch (error) {
            if (error.response?.status !== 401 && error.response?.status !== 404) {
                console.error('Erro ao carregar certificado:', error);
            }
            setCertificado(null);
        }
    };

    const loadProcuracoes = async () => {
        try {
            const token = localStorage.getItem('access_token');
            if (!token) return;
            
            const response = await axios.get('http://localhost:8001/api/certificado/procuracoes', {
                headers: { Authorization: `Bearer ${token}` }
            });

            if (response.data.success) {
                setProcuracoes(response.data.procuracoes || []);
            }
        } catch (error) {
            console.error('Erro ao carregar procurações:', error);
        }
    };

    const sincronizarProcuracoes = async () => {
        console.log('=== INÍCIO SINCRONIZAÇÃO PROCURAÇÕES ===');
        setSyncingProcuracoes(true);
        setMessage({ type: '', text: '' });

        try {
            const token = localStorage.getItem('access_token');
            console.log('Token:', token ? 'Presente' : 'Ausente');
            
            const url = 'http://localhost:8001/api/certificado/sincronizar-procuracoes';
            const payload = { ambiente: 'producao-restrita' };
            
            console.log('URL:', url);
            console.log('Payload:', payload);
            console.log('Enviando requisição...');
            
            const response = await axios.post(url, payload, {
                headers: { Authorization: `Bearer ${token}` }
            });

            console.log('Resposta recebida:', response);
            console.log('Response.data:', response.data);
            console.log('Response.status:', response.status);

            if (response.data.sucesso) {
                console.log('✅ Sincronização bem-sucedida!');
                console.log('Novas:', response.data.novas);
                console.log('Atualizadas:', response.data.atualizadas);
                console.log('Total:', response.data.total_procuracoes);
                
                setMessage({ 
                    type: 'success', 
                    text: `Sincronização concluída! ${response.data.novas} nova(s), ${response.data.atualizadas} atualizada(s)` 
                });
                loadProcuracoes();
            } else {
                console.log('❌ Sincronização falhou:', response.data);
                setMessage({ 
                    type: 'warning', 
                    text: response.data.mensagem || response.data.erro || 'API automática indisponível. Use o cadastro manual.' 
                });
            }
        } catch (error) {
            console.error('❌ ERRO AO SINCRONIZAR:', error);
            console.error('Error completo:', error);
            console.error('Error.response:', error.response);
            console.error('Error.response.data:', error.response?.data);
            console.error('Error.response.status:', error.response?.status);
            console.error('Error.message:', error.message);
            
            const errorMsg = error.response?.data?.detail || 'Erro ao sincronizar procurações com eSocial';
            setMessage({ type: 'error', text: errorMsg });
        } finally {
            setSyncingProcuracoes(false);
            console.log('=== FIM SINCRONIZAÇÃO PROCURAÇÕES ===');
        }
    };

    const handleAddProcuracao = async (e) => {
        e.preventDefault();
        setLoading(true);
        setMessage({ type: '', text: '' });

        try {
            const token = localStorage.getItem('access_token');
            const formData = new FormData();
            formData.append('cnpj_cpf_outorgante', addProcForm.cnpj_cpf_outorgante);
            formData.append('nome_outorgante', addProcForm.nome_outorgante);
            formData.append('data_inicio', addProcForm.data_inicio);
            formData.append('data_fim', addProcForm.data_fim);
            formData.append('tipos_eventos', addProcForm.tipos_eventos);

            const response = await axios.post(
                'http://localhost:8001/api/certificado/procuracoes/manual',
                formData,
                { headers: { Authorization: `Bearer ${token}` } }
            );

            if (response.data.success) {
                setMessage({ type: 'success', text: response.data.message });
                setShowAddProcModal(false);
                setEditingProcId(null);
                setAddProcForm({
                    cnpj_cpf_outorgante: '',
                    nome_outorgante: '',
                    data_inicio: '',
                    data_fim: '',
                    tipos_eventos: 'S-1000,S-2200,S-2500,S-2501'
                });
                loadProcuracoes();
            } else {
                setMessage({ type: 'error', text: response.data.message || 'Erro ao adicionar procuração' });
            }
        } catch (error) {
            console.error('Erro ao adicionar procuração:', error);
            setMessage({ type: 'error', text: error.response?.data?.detail || 'Erro ao adicionar procuração' });
        } finally {
            setLoading(false);
        }
    };

    const consultarCNPJCPF = async () => {
        const doc = addProcForm.cnpj_cpf_outorgante.replace(/\D/g, '');
        
        if (!doc) {
            setMessage({ type: 'error', text: 'Digite um CNPJ ou CPF primeiro' });
            return;
        }

        setLoading(true);
        setMessage({ type: '', text: '' });

        try {
            const token = localStorage.getItem('access_token');
            let endpoint = '';
            
            if (doc.length === 14) {
                endpoint = `http://localhost:8001/api/serpro/cnpj/${doc}`;
            } else if (doc.length === 11) {
                endpoint = `http://localhost:8001/api/serpro/cpf/${doc}`;
            } else {
                setMessage({ type: 'error', text: 'CNPJ deve ter 14 dígitos ou CPF 11 dígitos' });
                setLoading(false);
                return;
            }

            const response = await axios.get(endpoint, {
                headers: { Authorization: `Bearer ${token}` }
            });

            if (response.data) {
                const nome = doc.length === 14 
                    ? response.data.razao_social || response.data.nome_empresarial || 'Não encontrado'
                    : response.data.nome || 'Não encontrado';
                
                setAddProcForm(prev => ({ ...prev, nome_outorgante: nome }));
                setMessage({ type: 'success', text: '✅ Dados consultados com sucesso!' });
            } else {
                setMessage({ type: 'error', text: 'Dados não encontrados' });
            }
        } catch (error) {
            console.error('Erro ao consultar:', error);
            setMessage({ type: 'error', text: 'Erro ao consultar. Preencha manualmente.' });
        } finally {
            setLoading(false);
        }
    };

    const editarProcuracao = (proc) => {
        setEditingProcId(proc.id);
        setAddProcForm({
            cnpj_cpf_outorgante: proc.cnpj_cpf_outorgante,
            nome_outorgante: proc.nome_outorgante,
            data_inicio: proc.data_inicio || '',
            data_fim: proc.data_fim || '',
            tipos_eventos: Array.isArray(proc.tipos_eventos_autorizados) 
                ? proc.tipos_eventos_autorizados.join(',')
                : proc.tipos_eventos_autorizados || 'S-1000,S-2200,S-2500,S-2501'
        });
        setShowAddProcModal(true);
    };

    const excluirProcuracao = async (procId) => {
        if (!window.confirm('Tem certeza que deseja excluir esta procuração?')) {
            return;
        }

        setLoading(true);
        setMessage({ type: '', text: '' });

        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.delete(
                `http://localhost:8001/api/certificado/procuracoes/${procId}`,
                { headers: { Authorization: `Bearer ${token}` } }
            );

            if (response.data.success) {
                setMessage({ type: 'success', text: 'Procuração excluída com sucesso' });
                loadProcuracoes();
            } else {
                setMessage({ type: 'error', text: 'Erro ao excluir procuração' });
            }
        } catch (error) {
            console.error('Erro ao excluir:', error);
            setMessage({ type: 'error', text: error.response?.data?.detail || 'Erro ao excluir procuração' });
        } finally {
            setLoading(false);
        }
    };

    const handleFileChange = (e) => {
        const file = e.target.files[0];
        if (file && !file.name.endsWith('.pfx')) {
            setMessage({ type: 'error', text: 'Apenas arquivos .pfx são aceitos' });
            e.target.value = '';
            return;
        }
        setUploadForm(prev => ({ ...prev, file }));
        setMessage({ type: '', text: '' });
    };

    const handleUpload = async (e) => {
        e.preventDefault();
        
        if (!uploadForm.file || !uploadForm.senha) {
            setMessage({ type: 'error', text: 'Selecione um arquivo e informe a senha' });
            return;
        }

        setLoading(true);
        setMessage({ type: '', text: '' });

        try {
            const token = localStorage.getItem('access_token');
            const formData = new FormData();
            formData.append('file', uploadForm.file);
            formData.append('senha', uploadForm.senha);

            const response = await axios.post(
                'http://localhost:8001/api/certificado/upload',
                formData,
                {
                    headers: {
                        Authorization: `Bearer ${token}`,
                        'Content-Type': 'multipart/form-data'
                    }
                }
            );

            if (response.data.success) {
                setMessage({ type: 'success', text: response.data.message });
                setUploadForm({ file: null, senha: '' });
                setShowUploadModal(false);
                loadCertificado();
            }
        } catch (error) {
            const errorMsg = error.response?.data?.detail || 'Erro ao fazer upload do certificado';
            setMessage({ type: 'error', text: errorMsg });
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async () => {
        if (!window.confirm('Deseja realmente remover este certificado?')) {
            return;
        }

        setLoading(true);

        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.delete(
                `http://localhost:8001/api/certificado/${certificado.id}`,
                {
                    headers: { Authorization: `Bearer ${token}` }
                }
            );

            if (response.data.success) {
                setMessage({ type: 'success', text: 'Certificado removido com sucesso' });
                loadCertificado();
            }
        } catch (error) {
            const errorMsg = error.response?.data?.detail || 'Erro ao remover certificado';
            setMessage({ type: 'error', text: errorMsg });
        } finally {
            setLoading(false);
        }
    };

    const getValidityStatus = () => {
        if (!certificado) return null;
        if (certificado.vencido) return 'expired';
        if (certificado.dias_restantes < 30) return 'warning';
        return 'valid';
    };

    const getValidityText = () => {
        if (!certificado) return '';
        if (certificado.vencido) return '⚠️ Vencido';
        if (certificado.dias_restantes < 30) return '⏳ Expirando';
        return '✅ Válido';
    };

    return (
        <div className="cert-container">
            {/* Header */}
            <div className="cert-header">
                <h1 className="cert-title">🔐 Certificado Digital A1</h1>
                <p className="cert-subtitle">Gerencie seu certificado para assinatura de eventos eSocial</p>
            </div>

            {/* Message */}
            {message.text && (
                <div className={`cert-message ${message.type}`}>
                    <span className="cert-message-icon">
                        {message.type === 'error' ? '❌' : '✅'}
                    </span>
                    <span>{message.text}</span>
                </div>
            )}

            {/* Certificado Card */}
            {certificado ? (
                <>
                    <div className="cert-card">
                        <div className="cert-card-header">
                            <div className="cert-icon-wrapper">
                                📜
                            </div>
                            <div className="cert-titular">
                                <h2 className="cert-titular-name">{certificado.nome_titular}</h2>
                                <div className="cert-titular-type">
                                    <span className="cert-type-badge">A1</span>
                                    <span>Certificado Digital ICP-Brasil</span>
                                </div>
                            </div>
                        </div>

                        <div className="cert-details">
                            <div className="cert-detail-item">
                                <div className="cert-detail-label">
                                    <span>👤</span> CPF do Titular
                                </div>
                                <div className="cert-detail-value">
                                    {certificado.cpf_titular ? 
                                        `${certificado.cpf_titular.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4')}` : 
                                        'Não extraído'}
                                    {certificado.tipo_titular && (
                                        <span className="cert-type-badge" style={{marginLeft: '10px'}}>
                                            {certificado.tipo_titular}
                                        </span>
                                    )}
                                </div>
                            </div>

                            <div className="cert-detail-item">
                                <div className="cert-detail-label">
                                    <span>🏢</span> CNPJ
                                </div>
                                <div className="cert-detail-value">{certificado.cnpj || 'N/A'}</div>
                            </div>

                            <div className="cert-detail-item">
                                <div className="cert-detail-label">
                                    <span>📅</span> Validade
                                </div>
                                <div className="cert-detail-value">
                                    <div className="cert-validity">
                                        <span className={`cert-validity-badge ${getValidityStatus()}`}>
                                            {getValidityText()}
                                        </span>
                                    </div>
                                    <div className="cert-days-left">
                                        {certificado.validade}
                                        {!certificado.vencido && ` • ${certificado.dias_restantes} dias restantes`}
                                    </div>
                                </div>
                            </div>

                            <div className="cert-detail-item">
                                <div className="cert-detail-label">
                                    <span>🏛️</span> Autoridade Certificadora
                                </div>
                                <div className="cert-detail-value">{certificado.emissor}</div>
                            </div>

                            <div className="cert-detail-item">
                                <div className="cert-detail-label">
                                    <span>📤</span> Upload
                                </div>
                                <div className="cert-detail-value">
                                    {certificado.upload_em}
                                    <div className="cert-days-left">por {certificado.upload_por}</div>
                                </div>
                            </div>
                        </div>

                        <div className="cert-actions">
                            <button
                                onClick={handleDelete}
                                className="cert-btn cert-btn-danger"
                                disabled={loading}
                            >
                                <span className="cert-btn-icon">🗑️</span>
                                Remover
                            </button>
                            <button
                                onClick={() => setShowUploadModal(true)}
                                className="cert-btn cert-btn-primary"
                                disabled={loading}
                            >
                                <span className="cert-btn-icon">🔄</span>
                                Atualizar Certificado
                            </button>
                        </div>
                    </div>

                    {/* Seção de Procurações Eletrônicas */}
                    <div className="cert-card" style={{marginTop: '20px'}}>
                        <div className="cert-card-header">
                            <div className="cert-icon-wrapper">
                                🔐
                            </div>
                            <div className="cert-titular">
                                <h2 className="cert-titular-name">Procurações Eletrônicas</h2>
                                <div className="cert-titular-type">
                                    <span>Empresas que você pode representar no eSocial</span>
                                </div>
                            </div>
                        </div>

                        <div className="cert-details">
                            {procuracoes.length === 0 ? (
                                <div className="cert-empty" style={{padding: '20px', marginTop: 0}}>
                                    <div className="cert-empty-icon">📋</div>
                                    <p className="cert-empty-text">
                                        Nenhuma procuração encontrada. Clique em "Sincronizar" para buscar do eSocial.
                                    </p>
                                </div>
                            ) : (
                                <div style={{padding: '20px'}}>
                                    {procuracoes.map((proc, index) => (
                                        <div key={proc.id} style={{
                                            padding: '15px',
                                            marginBottom: '10px',
                                            border: '1px solid #e0e0e0',
                                            borderRadius: '8px',
                                            backgroundColor: proc.status === 'ativa' ? '#f0f9ff' : '#fef3c7'
                                        }}>
                                            <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: '8px'}}>
                                                <strong>🏢 {proc.nome_outorgante}</strong>
                                                <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                                                    <span className="cert-validity-badge" style={{
                                                        backgroundColor: proc.status === 'ativa' ? '#10b981' : '#f59e0b'
                                                    }}>
                                                        {proc.status === 'ativa' ? '✅ Ativa' : '⏳ ' + proc.status}
                                                    </span>
                                                    <button
                                                        onClick={() => editarProcuracao(proc)}
                                                        style={{
                                                            background: '#3b82f6',
                                                            color: 'white',
                                                            border: 'none',
                                                            padding: '6px 12px',
                                                            borderRadius: '6px',
                                                            cursor: 'pointer',
                                                            fontSize: '0.85em'
                                                        }}
                                                        title="Editar procuração"
                                                    >
                                                        ✏️ Editar
                                                    </button>
                                                    <button
                                                        onClick={() => excluirProcuracao(proc.id)}
                                                        style={{
                                                            background: '#ef4444',
                                                            color: 'white',
                                                            border: 'none',
                                                            padding: '6px 12px',
                                                            borderRadius: '6px',
                                                            cursor: 'pointer',
                                                            fontSize: '0.85em'
                                                        }}
                                                        title="Excluir procuração"
                                                    >
                                                        🗑️ Excluir
                                                    </button>
                                                </div>
                                            </div>
                                            <div style={{fontSize: '0.9em', color: '#666'}}>
                                                <div>🆔 {proc.tipo_outorgante}: {proc.cnpj_cpf_outorgante}</div>
                                                <div>📅 Validade: {proc.data_inicio || 'Não definida'} até {proc.data_fim || 'Indeterminada'}</div>
                                                {proc.tipos_eventos_autorizados && proc.tipos_eventos_autorizados.length > 0 && (
                                                    <div>📜 Eventos: {proc.tipos_eventos_autorizados.join(', ')}</div>
                                                )}
                                                {proc.validada_em && (
                                                    <div style={{marginTop: '5px', fontSize: '0.85em', color: '#999'}}>
                                                        🔄 Última validação: {proc.validada_em}
                                                    </div>
                                                )}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>

                        <div className="cert-actions">
                            <button
                                onClick={() => setShowAddProcModal(true)}
                                className="cert-btn cert-btn-success"
                                style={{marginRight: '10px'}}
                            >
                                <span className="cert-btn-icon">➕</span>
                                Adicionar Procuração Manual
                            </button>
                            <button
                                onClick={sincronizarProcuracoes}
                                className="cert-btn cert-btn-primary"
                                disabled={syncingProcuracoes}
                                title="API automática temporariamente indisponível"
                            >
                                {syncingProcuracoes ? (
                                    <>
                                        <span className="cert-btn-icon cert-loading-icon">⏳</span>
                                        Sincronizando...
                                    </>
                                ) : (
                                    <>
                                        <span className="cert-btn-icon">🔄</span>
                                        Sincronizar com eSocial (Automático)
                                    </>
                                )}
                            </button>
                        </div>
                    </div>
                </>
            ) : (
                <div className="cert-empty">
                    <div className="cert-empty-icon">🔒</div>
                    <h2 className="cert-empty-title">Nenhum certificado cadastrado</h2>
                    <p className="cert-empty-text">
                        Para assinar e enviar eventos ao eSocial, você precisa cadastrar um certificado digital A1 válido.
                    </p>
                    
                    <div className="cert-empty-features">
                        <div className="cert-feature">
                            <span className="cert-feature-icon">✍️</span>
                            <span>Assinar XMLs</span>
                        </div>
                        <div className="cert-feature">
                            <span className="cert-feature-icon">📤</span>
                            <span>Enviar ao eSocial</span>
                        </div>
                        <div className="cert-feature">
                            <span className="cert-feature-icon">🔐</span>
                            <span>Autenticação segura</span>
                        </div>
                    </div>

                    <button
                        onClick={() => setShowUploadModal(true)}
                        className="cert-btn cert-btn-success"
                    >
                        <span className="cert-btn-icon">📤</span>
                        Fazer Upload de Certificado
                    </button>
                </div>
            )}

            {/* Modal de Upload */}
            {showUploadModal && (
                <div className="cert-modal-overlay" onClick={(e) => {
                    if (e.target === e.currentTarget) {
                        setShowUploadModal(false);
                        setUploadForm({ file: null, senha: '' });
                        setMessage({ type: '', text: '' });
                    }
                }}>
                    <div className="cert-modal">
                        <div className="cert-modal-header">
                            <div className="cert-modal-icon">📤</div>
                            <div>
                                <h2 className="cert-modal-title">Upload de Certificado</h2>
                                <p className="cert-modal-subtitle">Arquivo .pfx do seu certificado digital A1</p>
                            </div>
                        </div>

                        <form onSubmit={handleUpload}>
                            <div className="cert-form-group">
                                <label className="cert-form-label">
                                    Arquivo do Certificado <span>*</span>
                                </label>
                                <input
                                    type="file"
                                    accept=".pfx"
                                    onChange={handleFileChange}
                                    required
                                    className="cert-file-input"
                                />
                                <div className="cert-form-hint">
                                    <span>ℹ️</span> Selecione o arquivo .pfx do seu certificado A1
                                </div>
                            </div>

                            <div className="cert-form-group">
                                <label className="cert-form-label">
                                    Senha do Certificado <span>*</span>
                                </label>
                                <input
                                    type="password"
                                    value={uploadForm.senha}
                                    onChange={(e) => setUploadForm(prev => ({ ...prev, senha: e.target.value }))}
                                    placeholder="Digite a senha do certificado"
                                    required
                                    className="cert-text-input"
                                />
                                <div className="cert-form-hint">
                                    <span>🔒</span> A senha é armazenada de forma segura (criptografada)
                                </div>
                            </div>

                            <div className="cert-modal-actions">
                                <button
                                    type="button"
                                    onClick={() => {
                                        setShowUploadModal(false);
                                        setUploadForm({ file: null, senha: '' });
                                        setMessage({ type: '', text: '' });
                                    }}
                                    className="cert-btn cert-btn-danger"
                                    disabled={loading}
                                >
                                    <span className="cert-btn-icon">✖️</span>
                                    Cancelar
                                </button>
                                <button
                                    type="submit"
                                    className="cert-btn cert-btn-success"
                                    disabled={loading}
                                >
                                    {loading ? (
                                        <>
                                            <span className="cert-btn-icon cert-loading-icon">⏳</span>
                                            Validando...
                                        </>
                                    ) : (
                                        <>
                                            <span className="cert-btn-icon">✅</span>
                                            Enviar Certificado
                                        </>
                                    )}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Modal de Adicionar Procuração Manual */}
            {showAddProcModal && (
                <div className="cert-modal-overlay" onClick={(e) => {
                    if (e.target === e.currentTarget) {
                        setShowAddProcModal(false);
                        setEditingProcId(null);
                        setAddProcForm({
                            cnpj_cpf_outorgante: '',
                            nome_outorgante: '',
                            data_inicio: '',
                            data_fim: '',
                            tipos_eventos: 'S-1000,S-2200,S-2500,S-2501'
                        });
                    }
                }}>
                    <div className="cert-modal">
                        <div className="cert-modal-header">
                            <div className="cert-modal-icon">➕</div>
                            <div>
                                <h2 className="cert-modal-title">
                                    {editingProcId ? 'Editar Procuração' : 'Adicionar Procuração Eletrônica'}
                                </h2>
                                <p className="cert-modal-subtitle">
                                    {editingProcId ? 'Atualizar dados da empresa representada' : 'Cadastro manual de empresa representada'}
                                </p>
                            </div>
                        </div>

                        <form onSubmit={handleAddProcuracao}>
                            <div className="cert-form-group">
                                <label className="cert-form-label">
                                    CNPJ ou CPF da Empresa/Pessoa <span>*</span>
                                </label>
                                <div style={{ display: 'flex', gap: '10px' }}>
                                    <input
                                        type="text"
                                        value={addProcForm.cnpj_cpf_outorgante}
                                        onChange={(e) => setAddProcForm(prev => ({ ...prev, cnpj_cpf_outorgante: e.target.value }))}
                                        placeholder="00.000.000/0000-00 ou 000.000.000-00"
                                        required
                                        className="cert-text-input"
                                        maxLength={18}
                                        style={{ flex: 1 }}
                                    />
                                    <button
                                        type="button"
                                        onClick={consultarCNPJCPF}
                                        className="cert-btn cert-btn-primary"
                                        disabled={loading}
                                        style={{ whiteSpace: 'nowrap' }}
                                    >
                                        {loading ? '⏳' : '🔍'} Consultar
                                    </button>
                                </div>
                                <div className="cert-form-hint">
                                    <span>ℹ️</span> Digite o documento e clique em "Consultar" para buscar o nome automaticamente
                                </div>
                            </div>

                            <div className="cert-form-group">
                                <label className="cert-form-label">
                                    Razão Social / Nome <span>*</span>
                                </label>
                                <input
                                    type="text"
                                    value={addProcForm.nome_outorgante}
                                    onChange={(e) => setAddProcForm(prev => ({ ...prev, nome_outorgante: e.target.value }))}
                                    placeholder="Nome da empresa ou pessoa representada"
                                    required
                                    className="cert-text-input"
                                />
                            </div>

                            <div className="cert-form-group">
                                <label className="cert-form-label">
                                    Data de Início da Procuração
                                </label>
                                <input
                                    type="date"
                                    value={addProcForm.data_inicio}
                                    onChange={(e) => setAddProcForm(prev => ({ ...prev, data_inicio: e.target.value }))}
                                    className="cert-text-input"
                                />
                            </div>

                            <div className="cert-form-group">
                                <label className="cert-form-label">
                                    Data de Fim da Procuração
                                </label>
                                <input
                                    type="date"
                                    value={addProcForm.data_fim}
                                    onChange={(e) => setAddProcForm(prev => ({ ...prev, data_fim: e.target.value }))}
                                    className="cert-text-input"
                                />
                            </div>

                            <div className="cert-form-group">
                                <label className="cert-form-label">
                                    Tipos de Eventos Autorizados
                                </label>
                                <input
                                    type="text"
                                    value={addProcForm.tipos_eventos}
                                    onChange={(e) => setAddProcForm(prev => ({ ...prev, tipos_eventos: e.target.value }))}
                                    placeholder="S-1000,S-2200,S-2500,S-2501"
                                    className="cert-text-input"
                                />
                                <div className="cert-form-hint">
                                    <span>📜</span> Separe os códigos dos eventos por vírgula
                                </div>
                            </div>

                            <div className="cert-modal-actions">
                                <button
                                    type="button"
                                    onClick={() => {
                                        setShowAddProcModal(false);
                                        setEditingProcId(null);
                                        setAddProcForm({
                                            cnpj_cpf_outorgante: '',
                                            nome_outorgante: '',
                                            data_inicio: '',
                                            data_fim: '',
                                            tipos_eventos: 'S-1000,S-2200,S-2500,S-2501'
                                        });
                                    }}
                                    className="cert-btn cert-btn-danger"
                                    disabled={loading}
                                >
                                    <span className="cert-btn-icon">✖️</span>
                                    Cancelar
                                </button>
                                <button
                                    type="submit"
                                    className="cert-btn cert-btn-success"
                                    disabled={loading}
                                >
                                    {loading ? (
                                        <>
                                            <span className="cert-btn-icon cert-loading-icon">⏳</span>
                                            Salvando...
                                        </>
                                    ) : (
                                        <>
                                            {editingProcId ? 'Atualizar Procuração' : 'Salvar Procuração'}
                                        </>
                                    )}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
};

export default CertificadoManager;
