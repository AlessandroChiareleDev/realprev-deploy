import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import '../App.css';

// Função para formatar CPF
const formatCPF = (cpf) => {
    if (!cpf) return '-';
    const cleaned = cpf.replace(/\D/g, '');
    if (cleaned.length !== 11) return cpf;
    return `${cleaned.slice(0, 3)}.${cleaned.slice(3, 6)}.${cleaned.slice(6, 9)}-${cleaned.slice(9)}`;
};

// Função para formatar data
const formatDate = (dateStr) => {
    if (!dateStr) return '-';
    try {
        const date = new Date(dateStr);
        return date.toLocaleString('pt-BR');
    } catch {
        return dateStr;
    }
};

// Status badges para S-2500
const getStatusBadge = (status) => {
    const statusMap = {
        'draft': { label: 'Rascunho', color: '#9e9e9e', bg: '#f5f5f5' },
        'generated': { label: 'XML Gerado', color: '#1976d2', bg: '#e3f2fd' },
        'signed': { label: 'Assinado', color: '#388e3c', bg: '#e8f5e9' },
        'sent': { label: 'Enviado', color: '#f57c00', bg: '#fff3e0' },
        'processed': { label: 'Processado', color: '#2e7d32', bg: '#c8e6c9' },
        'rejected': { label: 'Rejeitado', color: '#c62828', bg: '#ffebee' },
        'error': { label: 'Erro', color: '#d32f2f', bg: '#ffcdd2' }
    };
    const s = statusMap[status] || { label: status || 'N/A', color: '#666', bg: '#eee' };
    return (
        <span style={{
            padding: '3px 8px',
            borderRadius: '12px',
            backgroundColor: s.bg,
            color: s.color,
            fontWeight: 500,
            fontSize: '11px',
            display: 'inline-block'
        }}>
            {s.label}
        </span>
    );
};

const ReposWebServiceS2500 = () => {
    const [drafts, setDrafts] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [filterCpf, setFilterCpf] = useState('');
    const [currentPage, setCurrentPage] = useState(1);
    const [itemsPerPage] = useState(10);
    
    // Modals - mesma estrutura do S-2501
    const [showXmlModal, setShowXmlModal] = useState(false);
    const [xmlContent, setXmlContent] = useState('');
    const [selectedDraft, setSelectedDraft] = useState(null);
    
    // Modal de Assinatura (padrão S-2501)
    const [showSignModal, setShowSignModal] = useState(false);
    const [signDraftId, setSignDraftId] = useState(null);
    
    // Modal de Envio (padrão S-2501)
    const [showSendModal, setShowSendModal] = useState(false);
    const [sendDraftId, setSendDraftId] = useState(null);
    const [sendAmbiente, setSendAmbiente] = useState('homologacao');
    
    const [actionLoading, setActionLoading] = useState(null); // ID do draft sendo processado

    const loadDrafts = useCallback(async () => {
        setLoading(true);
        setError('');
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/s2500/drafts', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            // API retorna {drafts: [...], total: n}
            const allDrafts = response.data.drafts || response.data || [];
            
            // Filtrar apenas drafts com XML gerado (status != 'draft')
            let filteredDrafts = allDrafts.filter(d => 
                d.formData?.xmlGerado || d.status !== 'draft'
            );
            
            // Aplicar filtro de CPF se existir
            if (filterCpf) {
                const cpfClean = filterCpf.replace(/\D/g, '');
                filteredDrafts = filteredDrafts.filter(d => {
                    const draftCpf = d.formData?.ideTrab?.cpfTrab || d.cpfTrab || '';
                    return draftCpf.includes(cpfClean);
                });
            }
            
            setDrafts(filteredDrafts);
        } catch (err) {
            console.error('Erro ao carregar drafts:', err);
            setError('Erro ao carregar registros: ' + (err.response?.data?.detail || err.message));
        } finally {
            setLoading(false);
        }
    }, [filterCpf]);

    useEffect(() => {
        loadDrafts();
    }, [loadDrafts]);

    // Visualizar XML
    const handleViewXml = (draft) => {
        let xml = draft.formData?.xmlGerado;
        if (typeof xml === 'object' && !Array.isArray(xml)) {
            // Reconstruir string se vier como objeto char-by-char
            const chars = Array(Math.max(...Object.keys(xml).map(Number)) + 1).fill('');
            Object.entries(xml).forEach(([k, v]) => chars[parseInt(k)] = v);
            xml = chars.join('');
        }
        setXmlContent(xml || 'XML não disponível');
        setSelectedDraft(draft);
        setShowXmlModal(true);
    };

    // Baixar XML
    const handleDownloadXml = (draft) => {
        let xml = draft.formData?.xmlGerado;
        if (typeof xml === 'object' && !Array.isArray(xml)) {
            const chars = Array(Math.max(...Object.keys(xml).map(Number)) + 1).fill('');
            Object.entries(xml).forEach(([k, v]) => chars[parseInt(k)] = v);
            xml = chars.join('');
        }
        if (!xml) {
            alert('XML não disponível');
            return;
        }
        
        const cpf = draft.formData?.ideTrab?.cpfTrab || 'unknown';
        const processo = (draft.formData?.infoProcesso?.nrProcTrab || 'processo').replace(/\//g, '-');
        const filename = `S2500_${cpf}_${processo}.xml`;
        
        const blob = new Blob([xml], { type: 'application/xml' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
    };

    // Abrir modal de assinatura (padrão S-2501)
    const handleSignXml = (draftId) => {
        setSignDraftId(draftId);
        setShowSignModal(true);
    };
    
    // Executar assinatura (chamado pelo modal)
    const handleSignSubmit = async () => {
        setShowSignModal(false);
        setActionLoading(signDraftId);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.post(
                `http://localhost:8001/api/s2500/sign/${signDraftId}`,
                {},
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            alert(`✅ XML assinado com sucesso!\n\nArquivo: ${response.data.xml_assinado_path || 'Salvo'}`);
            loadDrafts();
        } catch (err) {
            console.error('Erro ao assinar:', err);
            alert('❌ Erro ao assinar XML: ' + (err.response?.data?.detail || err.message));
        } finally {
            setActionLoading(null);
            setSignDraftId(null);
        }
    };

    // Abrir modal de envio (padrão S-2501)
    const handleSendXml = (draftId) => {
        setSendDraftId(draftId);
        setSendAmbiente('homologacao');
        setShowSendModal(true);
    };

    // Executar envio (chamado pelo modal)
    const handleSendSubmit = async () => {
        setShowSendModal(false);
        setActionLoading(sendDraftId);
        try {
            const token = localStorage.getItem('access_token');
            const formData = new FormData();
            formData.append('ambiente', sendAmbiente);
            
            const response = await axios.post(
                `http://localhost:8001/api/s2500/send/${sendDraftId}`,
                formData,
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            alert(`✅ XML enviado para eSocial!\n\nProtocolo: ${response.data.protocolo || 'N/A'}\nData/Hora: ${response.data.dh_recepcao || 'N/A'}\nStatus: ${response.data.descricao || 'Processando'}`);
            loadDrafts();
        } catch (err) {
            console.error('Erro ao enviar:', err);
            alert('❌ Erro ao enviar XML:\n\n' + (err.response?.data?.detail || err.message));
        } finally {
            setActionLoading(null);
            setSendDraftId(null);
        }
    };

    // Consultar status
    const handleConsultar = async (draftId) => {
        setActionLoading(draftId);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(
                `http://localhost:8001/api/s2500/consultar/${draftId}`,
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            const data = response.data;
            
            // Formatar ocorrências se for array
            const formatOcorrencias = (ocorr) => {
                if (!ocorr) return 'Verifique o portal eSocial';
                if (Array.isArray(ocorr)) return ocorr.join('\n\n');
                return ocorr;
            };
            
            if (data.status === 'processed') {
                const recibo = data.recibos?.[0] || data.nrRecArqBase || 'N/A';
                alert(`✅ Evento processado com sucesso!\n\nRecibo: ${recibo}\nData: ${data.dataProcessamento || new Date().toLocaleString()}`);
            } else if (data.status === 'rejected') {
                alert(`❌ Evento REJEITADO pelo eSocial!\n\nMotivo(s):\n${formatOcorrencias(data.ocorrencias)}`);
            } else {
                alert(`⏳ Status: ${data.status || 'undefined'}\n\n${data.descricao || 'Aguardando processamento'}`);
            }
            loadDrafts();
        } catch (err) {
            console.error('Erro ao consultar:', err);
            alert('❌ Erro ao consultar: ' + (err.response?.data?.detail || err.message));
        } finally {
            setActionLoading(null);
        }
    };

    // Paginação
    const totalPages = Math.ceil(drafts.length / itemsPerPage);
    const indexOfLastItem = currentPage * itemsPerPage;
    const indexOfFirstItem = indexOfLastItem - itemsPerPage;
    const currentItems = drafts.slice(indexOfFirstItem, indexOfLastItem);

    // Extrair dados do draft para exibição
    const extractDraftInfo = (draft) => {
        const formData = draft.formData || {};
        return {
            id: draft.id || draft._id,
            cpfTrab: formData.ideTrab?.cpfTrab || draft.cpfTrab || '-',
            nmTrab: formData.ideTrab?.nmTrab || draft.nmTrab || '-',
            nrProcTrab: formData.infoProcesso?.nrProcTrab || draft.nrProcTrab || '-',
            nrInsc: formData.ideEmpregador?.nrInsc || draft.nrInsc || '-',
            status: draft.status || 'draft',
            protocolo: draft.protocolo || '-',
            nrRecArqBase: draft.nrRecArqBase || '-',
            xmlPath: draft.xmlPath || '-',
            createdAt: draft.createdAt,
            updatedAt: draft.updatedAt,
            dtEnvio: draft.dtEnvio,
            hasXml: !!(formData.xmlGerado)
        };
    };

    return (
        <div className="form-container">
            <h2 className="form-title">
                📂 Repositório WebService - S-2500 (Processo Trabalhista)
            </h2>
            
            <p style={{ marginBottom: '20px', fontSize: '14px' }}>
                Gerencie os XMLs S-2500 gerados: visualize, assine digitalmente, envie para o eSocial e consulte o status.
            </p>

            {/* Filtros */}
            <div style={{ 
                display: 'flex', 
                gap: '10px', 
                marginBottom: '20px', 
                alignItems: 'center',
                flexWrap: 'wrap'
            }}>
                <input
                    type="text"
                    placeholder="Filtrar por CPF..."
                    value={filterCpf}
                    onChange={(e) => setFilterCpf(e.target.value)}
                    style={{
                        padding: '8px 12px',
                        borderRadius: '6px',
                        border: '1px solid #ddd',
                        fontSize: '14px',
                        width: '200px'
                    }}
                />
                <button 
                    onClick={loadDrafts} 
                    className="gradient-button"
                    style={{ fontSize: '14px' }}
                    disabled={loading}
                >
                    🔍 Buscar
                </button>
                <button 
                    onClick={() => { setFilterCpf(''); loadDrafts(); }} 
                    className="gradient-button"
                    style={{ fontSize: '14px' }}
                >
                    ✖️ Limpar
                </button>
                <span style={{ marginLeft: 'auto', color: '#666', fontSize: '13px' }}>
                    📊 {drafts.length} registro(s) encontrado(s)
                </span>
            </div>

            {error && <div style={{ color: 'red', marginBottom: '10px', fontSize: '14px' }}>{error}</div>}
            {loading && <div style={{ fontSize: '14px' }}>⏳ Carregando dados...</div>}

            {/* Tabela */}
            <div style={{ 
                overflowX: 'auto',
                maxHeight: '600px',
                overflowY: 'auto',
                border: '1px solid #ddd',
                borderRadius: '8px',
                boxSizing: 'border-box'
            }}>
                <table style={{ 
                    width: '100%',
                    borderCollapse: 'collapse',
                    fontSize: '13px'
                }}>
                    <thead style={{ 
                        position: 'sticky', 
                        top: 0, 
                        backgroundColor: '#f8f9fa',
                        zIndex: 10,
                        boxShadow: '0 2px 2px -1px rgba(0,0,0,0.1)'
                    }}>
                        <tr>
                            <th style={{ padding: '12px 8px', textAlign: 'left', borderBottom: '2px solid #dee2e6', width: '80px' }}>ID</th>
                            <th style={{ padding: '12px 8px', textAlign: 'left', borderBottom: '2px solid #dee2e6', width: '120px' }}>CPF</th>
                            <th style={{ padding: '12px 8px', textAlign: 'left', borderBottom: '2px solid #dee2e6', minWidth: '150px' }}>Trabalhador</th>
                            <th style={{ padding: '12px 8px', textAlign: 'left', borderBottom: '2px solid #dee2e6', width: '150px' }}>Processo</th>
                            <th style={{ padding: '12px 8px', textAlign: 'center', borderBottom: '2px solid #dee2e6', width: '100px' }}>Status</th>
                            <th style={{ padding: '12px 8px', textAlign: 'left', borderBottom: '2px solid #dee2e6', width: '150px' }}>Protocolo</th>
                            <th style={{ padding: '12px 8px', textAlign: 'left', borderBottom: '2px solid #dee2e6', width: '140px' }}>Dt. Atualização</th>
                            <th style={{ padding: '12px 8px', textAlign: 'center', borderBottom: '2px solid #dee2e6', width: '200px' }}>Ações</th>
                        </tr>
                    </thead>
                    <tbody>
                        {currentItems.length === 0 ? (
                            <tr>
                                <td colSpan="8" style={{ padding: '40px', textAlign: 'center', color: '#666' }}>
                                    {loading ? '⏳ Carregando...' : '📭 Nenhum XML S-2500 gerado ainda'}
                                </td>
                            </tr>
                        ) : (
                            currentItems.map((draft) => {
                                const info = extractDraftInfo(draft);
                                const isLoading = actionLoading === info.id;
                                
                                return (
                                    <tr key={info.id} style={{ 
                                        borderBottom: '1px solid #eee',
                                        backgroundColor: isLoading ? '#f5f5f5' : 'white'
                                    }}>
                                        <td style={{ padding: '10px 8px', fontSize: '11px', color: '#666' }}>
                                            {info.id?.slice(-8) || '-'}
                                        </td>
                                        <td style={{ padding: '10px 8px' }}>{formatCPF(info.cpfTrab)}</td>
                                        <td style={{ padding: '10px 8px', maxWidth: '150px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={info.nmTrab}>
                                            {info.nmTrab}
                                        </td>
                                        <td style={{ padding: '10px 8px', fontSize: '12px' }}>{info.nrProcTrab}</td>
                                        <td style={{ padding: '10px 8px', textAlign: 'center' }}>
                                            {getStatusBadge(info.status)}
                                        </td>
                                        <td style={{ padding: '10px 8px', fontSize: '11px', color: '#666' }}>
                                            {info.protocolo !== '-' ? info.protocolo : '-'}
                                        </td>
                                        <td style={{ padding: '10px 8px', fontSize: '11px' }}>
                                            {formatDate(info.updatedAt || info.createdAt)}
                                        </td>
                                        <td style={{ padding: '10px 8px', textAlign: 'center' }}>
                                            <div style={{ display: 'flex', gap: '4px', justifyContent: 'center', flexWrap: 'wrap' }}>
                                                {/* Visualizar XML */}
                                                {info.hasXml && (
                                                    <button
                                                        onClick={() => handleViewXml(draft)}
                                                        className="gradient-button"
                                                        style={{ padding: '4px 8px', fontSize: '11px', background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)' }}
                                                        title="Visualizar XML"
                                                        disabled={isLoading}
                                                    >
                                                        👁️
                                                    </button>
                                                )}
                                                
                                                {/* Download XML */}
                                                {info.hasXml && (
                                                    <button
                                                        onClick={() => handleDownloadXml(draft)}
                                                        className="gradient-button"
                                                        style={{ padding: '4px 8px', fontSize: '11px', background: 'linear-gradient(135deg, #FF9800 0%, #F57C00 100%)' }}
                                                        title="Download XML"
                                                        disabled={isLoading}
                                                    >
                                                        ⬇️
                                                    </button>
                                                )}
                                                
                                                {/* Assinar - apenas se tem XML e não está assinado/enviado */}
                                                {info.hasXml && info.status === 'generated' && (
                                                    <button
                                                        onClick={() => handleSignXml(info.id)}
                                                        className="gradient-button"
                                                        style={{ padding: '4px 8px', fontSize: '11px', background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)' }}
                                                        title="Assinar XML com certificado digital"
                                                        disabled={isLoading}
                                                    >
                                                        {isLoading ? '⏳' : '✍️'}
                                                    </button>
                                                )}
                                                
                                                {/* Enviar - apenas se está assinado */}
                                                {info.status === 'signed' && (
                                                    <button
                                                        onClick={() => handleSendXml(info.id)}
                                                        className="gradient-button"
                                                        style={{ padding: '4px 8px', fontSize: '11px', background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
                                                        title="Enviar para eSocial"
                                                        disabled={isLoading}
                                                    >
                                                        {isLoading ? '⏳' : '📤'}
                                                    </button>
                                                )}
                                                
                                                {/* Consultar - apenas se foi enviado */}
                                                {(info.status === 'sent' || info.protocolo !== '-') && (
                                                    <button
                                                        onClick={() => handleConsultar(info.id)}
                                                        className="gradient-button"
                                                        style={{ padding: '4px 8px', fontSize: '11px', background: 'linear-gradient(135deg, #00BCD4 0%, #0097A7 100%)' }}
                                                        title="Consultar status no eSocial"
                                                        disabled={isLoading}
                                                    >
                                                        {isLoading ? '⏳' : '🔍'}
                                                    </button>
                                                )}
                                            </div>
                                        </td>
                                    </tr>
                                );
                            })
                        )}
                    </tbody>
                </table>
            </div>

            {/* Paginação */}
            {totalPages > 1 && (
                <div style={{ 
                    display: 'flex', 
                    justifyContent: 'center', 
                    gap: '10px', 
                    marginTop: '20px',
                    alignItems: 'center'
                }}>
                    <button
                        onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                        disabled={currentPage === 1}
                        className="gradient-button"
                        style={{ padding: '6px 12px', fontSize: '12px' }}
                    >
                        ◀ Anterior
                    </button>
                    <span style={{ fontSize: '14px', color: '#666' }}>
                        Página {currentPage} de {totalPages}
                    </span>
                    <button
                        onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                        disabled={currentPage === totalPages}
                        className="gradient-button"
                        style={{ padding: '6px 12px', fontSize: '12px' }}
                    >
                        Próximo ▶
                    </button>
                </div>
            )}

            {/* Modal Visualizar XML */}
            {showXmlModal && (
                <div style={{
                    position: 'fixed',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    backgroundColor: 'rgba(0,0,0,0.5)',
                    display: 'flex',
                    justifyContent: 'center',
                    alignItems: 'center',
                    zIndex: 1000
                }}>
                    <div style={{
                        backgroundColor: 'white',
                        borderRadius: '12px',
                        padding: '24px',
                        width: '90%',
                        maxWidth: '900px',
                        maxHeight: '80vh',
                        overflow: 'hidden',
                        display: 'flex',
                        flexDirection: 'column'
                    }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                            <h3 style={{ margin: 0 }}>
                                📄 XML S-2500 - {selectedDraft?.formData?.ideTrab?.nmTrab || 'Visualização'}
                            </h3>
                            <button
                                onClick={() => setShowXmlModal(false)}
                                style={{
                                    background: 'none',
                                    border: 'none',
                                    fontSize: '24px',
                                    cursor: 'pointer',
                                    color: '#666'
                                }}
                            >
                                ✖
                            </button>
                        </div>
                        <pre style={{
                            backgroundColor: '#f5f5f5',
                            padding: '16px',
                            borderRadius: '8px',
                            overflow: 'auto',
                            flex: 1,
                            fontSize: '12px',
                            lineHeight: '1.4',
                            fontFamily: 'Consolas, Monaco, monospace',
                            whiteSpace: 'pre-wrap',
                            wordBreak: 'break-all'
                        }}>
                            {xmlContent}
                        </pre>
                        <div style={{ display: 'flex', gap: '10px', marginTop: '16px', justifyContent: 'flex-end' }}>
                            <button
                                onClick={() => {
                                    navigator.clipboard.writeText(xmlContent);
                                    alert('✅ XML copiado para a área de transferência!');
                                }}
                                className="gradient-button"
                                style={{ fontSize: '14px' }}
                            >
                                📋 Copiar
                            </button>
                            <button
                                onClick={() => handleDownloadXml(selectedDraft)}
                                className="gradient-button"
                                style={{ fontSize: '14px' }}
                            >
                                ⬇️ Download
                            </button>
                            <button
                                onClick={() => setShowXmlModal(false)}
                                className="gradient-button"
                                style={{ fontSize: '14px', background: 'linear-gradient(135deg, #666 0%, #444 100%)' }}
                            >
                                Fechar
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal de Assinatura Digital - Padrão S-2501 */}
            {showSignModal && (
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
                        maxWidth: '500px',
                        width: '90%'
                    }}>
                        <h3>🔏 Assinar XML S-2500 Digitalmente</h3>
                        <p style={{ color: '#666', fontSize: '14px', marginBottom: '20px' }}>
                            O XML será assinado digitalmente usando o certificado importado.
                            A senha já foi validada na importação do certificado.
                        </p>
                        <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                            <button
                                onClick={() => { setShowSignModal(false); setSignDraftId(null); }}
                                className="gradient-button delete-button"
                                style={{ padding: '8px 16px' }}
                            >
                                Cancelar
                            </button>
                            <button
                                onClick={handleSignSubmit}
                                className="gradient-button"
                                style={{ padding: '8px 16px', background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)' }}
                            >
                                ✍️ Assinar com Certificado
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal de Envio para eSocial - Padrão S-2501 */}
            {showSendModal && (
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
                        maxWidth: '500px',
                        width: '90%'
                    }}>
                        <h3>📤 Enviar S-2500 para eSocial</h3>
                        <p style={{ color: '#666', fontSize: '14px', marginBottom: '20px' }}>
                            Enviar XML assinado para o webservice do eSocial via SOAP.
                            A autenticação será feita com o certificado importado.
                        </p>
                        <div style={{ marginBottom: '20px' }}>
                            <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                🌐 Ambiente:
                            </label>
                            <select
                                value={sendAmbiente}
                                onChange={(e) => setSendAmbiente(e.target.value)}
                                style={{
                                    width: '100%',
                                    padding: '8px',
                                    border: '1px solid #ddd',
                                    borderRadius: '4px',
                                    fontSize: '14px'
                                }}
                            >
                                <option value="homologacao">🧪 Homologação</option>
                                <option value="producao_restrita">🏭 Produção Restrita</option>
                            </select>
                        </div>
                        <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                            <button
                                onClick={() => { setShowSendModal(false); setSendDraftId(null); }}
                                className="gradient-button delete-button"
                                style={{ padding: '8px 16px' }}
                            >
                                Cancelar
                            </button>
                            <button
                                onClick={handleSendSubmit}
                                className="gradient-button"
                                style={{ padding: '8px 16px', background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
                            >
                                📤 Enviar para eSocial
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Legenda */}
            <div style={{ 
                marginTop: '24px', 
                padding: '16px', 
                backgroundColor: '#f8f9fa', 
                borderRadius: '8px',
                fontSize: '12px'
            }}>
                <strong>📌 Legenda dos Botões:</strong>
                <div style={{ display: 'flex', gap: '20px', marginTop: '8px', flexWrap: 'wrap' }}>
                    <span>👁️ Visualizar XML</span>
                    <span>⬇️ Download XML</span>
                    <span>✍️ Assinar (certificado digital)</span>
                    <span>📤 Enviar para eSocial</span>
                    <span>🔍 Consultar status</span>
                </div>
                <div style={{ marginTop: '12px' }}>
                    <strong>📊 Status:</strong>
                    <div style={{ display: 'flex', gap: '12px', marginTop: '6px', flexWrap: 'wrap' }}>
                        {getStatusBadge('generated')} → {getStatusBadge('signed')} → {getStatusBadge('sent')} → {getStatusBadge('processed')}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ReposWebServiceS2500;
