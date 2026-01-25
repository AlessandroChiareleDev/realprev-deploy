import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './CertificadoManager.css';

const CertificadoManager = () => {
    const [certificado, setCertificado] = useState(null);
    const [loading, setLoading] = useState(false);
    const [showUploadModal, setShowUploadModal] = useState(false);
    const [uploadForm, setUploadForm] = useState({
        file: null,
        senha: ''
    });
    const [message, setMessage] = useState({ type: '', text: '' });

    useEffect(() => {
        loadCertificado();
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
                                    <span>🏢</span> CNPJ
                                </div>
                                <div className="cert-detail-value">{certificado.cnpj}</div>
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
        </div>
    );
};

export default CertificadoManager;
