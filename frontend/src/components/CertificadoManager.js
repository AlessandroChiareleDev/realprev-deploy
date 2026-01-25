import React, { useState, useEffect } from 'react';
import axios from 'axios';
import '../App.css';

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
            
            // Se não houver token, não tentar buscar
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
            // Silenciar erro 401 (não autenticado) e 404 (sem certificado)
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

    return (
        <div className="form-container">
            <h2 className="form-title">🔐 Certificado Digital A1</h2>
            
            {message.text && (
                <div style={{
                    padding: '10px',
                    marginBottom: '15px',
                    borderRadius: '4px',
                    backgroundColor: message.type === 'error' ? '#ffebee' : '#e8f5e9',
                    color: message.type === 'error' ? '#c62828' : '#2e7d32',
                    border: `1px solid ${message.type === 'error' ? '#ef5350' : '#66bb6a'}`
                }}>
                    {message.text}
                </div>
            )}

            {certificado ? (
                <div style={{
                    border: '1px solid #ddd',
                    borderRadius: '8px',
                    padding: '20px',
                    backgroundColor: '#f9f9f9'
                }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                        <div>
                            <h3 style={{ margin: '0 0 15px 0', color: '#2196F3' }}>
                                📜 {certificado.nome_titular}
                            </h3>
                            
                            <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', gap: '10px', fontSize: '14px' }}>
                                <strong>CNPJ:</strong>
                                <span>{certificado.cnpj}</span>
                                
                                <strong>Validade:</strong>
                                <span style={{ 
                                    color: certificado.vencido ? '#f44336' : certificado.dias_restantes < 30 ? '#ff9800' : '#4caf50' 
                                }}>
                                    {certificado.validade} 
                                    {!certificado.vencido && ` (${certificado.dias_restantes} dias restantes)`}
                                    {certificado.vencido && ' ⚠️ VENCIDO'}
                                </span>
                                
                                <strong>Emissor:</strong>
                                <span>{certificado.emissor}</span>
                                
                                <strong>Upload em:</strong>
                                <span>{certificado.upload_em} por {certificado.upload_por}</span>
                            </div>
                        </div>
                        
                        <button
                            onClick={handleDelete}
                            className="gradient-button delete-button"
                            disabled={loading}
                            style={{ background: 'linear-gradient(135deg, #f44336 0%, #d32f2f 100%)' }}
                        >
                            🗑️ Remover
                        </button>
                    </div>
                </div>
            ) : (
                <div style={{ textAlign: 'center', padding: '40px', color: '#666' }}>
                    <p style={{ fontSize: '16px', marginBottom: '20px' }}>
                        ℹ️ Nenhum certificado digital cadastrado
                    </p>
                    <p style={{ fontSize: '14px', marginBottom: '20px' }}>
                        Para assinar e enviar XMLs ao eSocial, você precisa cadastrar um certificado digital A1.
                    </p>
                    <button
                        onClick={() => setShowUploadModal(true)}
                        className="gradient-button"
                        style={{ background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
                    >
                        📤 Fazer Upload de Certificado
                    </button>
                </div>
            )}

            {certificado && (
                <button
                    onClick={() => setShowUploadModal(true)}
                    className="gradient-button"
                    style={{ marginTop: '15px' }}
                >
                    🔄 Atualizar Certificado
                </button>
            )}

            {/* Modal de Upload */}
            {showUploadModal && (
                <div style={{
                    position: 'fixed',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    backgroundColor: 'rgba(0,0,0,0.5)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    zIndex: 1000
                }}>
                    <div style={{
                        backgroundColor: 'white',
                        padding: '30px',
                        borderRadius: '8px',
                        width: '500px',
                        maxWidth: '90%'
                    }}>
                        <h3>📤 Upload de Certificado Digital</h3>
                        <p style={{ color: '#666', fontSize: '14px', marginBottom: '20px' }}>
                            Selecione o arquivo .pfx do seu certificado digital A1 e informe a senha.
                        </p>

                        <form onSubmit={handleUpload}>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Arquivo .pfx: *
                                </label>
                                <input
                                    type="file"
                                    accept=".pfx"
                                    onChange={handleFileChange}
                                    required
                                    style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                />
                            </div>

                            <div style={{ marginBottom: '20px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Senha do Certificado: *
                                </label>
                                <input
                                    type="password"
                                    value={uploadForm.senha}
                                    onChange={(e) => setUploadForm(prev => ({ ...prev, senha: e.target.value }))}
                                    placeholder="Digite a senha do certificado"
                                    required
                                    style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                />
                                <small style={{ color: '#666' }}>
                                    A senha será armazenada de forma segura (hash)
                                </small>
                            </div>

                            <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                                <button
                                    type="button"
                                    onClick={() => {
                                        setShowUploadModal(false);
                                        setUploadForm({ file: null, senha: '' });
                                        setMessage({ type: '', text: '' });
                                    }}
                                    className="gradient-button delete-button"
                                    disabled={loading}
                                >
                                    Cancelar
                                </button>
                                <button
                                    type="submit"
                                    className="gradient-button"
                                    disabled={loading}
                                    style={{ background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
                                >
                                    {loading ? 'Validando...' : '✅ Enviar'}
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
