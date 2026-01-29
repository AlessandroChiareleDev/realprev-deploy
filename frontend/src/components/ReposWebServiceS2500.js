import React, { useState, useEffect, useCallback, useRef } from 'react';
import axios from 'axios';
import './ReposWebService.css';

// Função para formatar CPF
const formatCPF = (cpf) => {
    if (!cpf) return '-';
    const cleaned = cpf.replace(/\D/g, '');
    if (cleaned.length !== 11) return cpf;
    return `${cleaned.slice(0, 3)}.${cleaned.slice(3, 6)}.${cleaned.slice(6, 9)}-${cleaned.slice(9)}`;
};

// Função para formatar CNPJ
const formatCNPJ = (cnpj) => {
    if (!cnpj) return '-';
    const cleaned = cnpj.replace(/\D/g, '');
    if (cleaned.length !== 14) return cnpj;
    return `${cleaned.slice(0, 2)}.${cleaned.slice(2, 5)}.${cleaned.slice(5, 8)}/${cleaned.slice(8, 12)}-${cleaned.slice(12)}`;
};

// Função para formatar data/hora
const formatDateTime = (dateStr) => {
    if (!dateStr) return '-';
    try {
        const date = new Date(dateStr);
        return date.toLocaleString('pt-BR', { 
            day: '2-digit', 
            month: '2-digit', 
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch {
        return dateStr;
    }
};

// Status abreviados igual S-2501
const getStatusCode = (status) => {
    const statusMap = {
        'draft': 'D',
        'generated': 'G',
        'signed': 'A',
        'sent': 'S',
        'processed': 'PS',
        'rejected': 'RJ',
        'error': 'E'
    };
    return statusMap[status] || status?.toUpperCase()?.slice(0, 2) || '?';
};

const ReposWebServiceS2500 = () => {
    const [drafts, setDrafts] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [filterCpf, setFilterCpf] = useState('');
    const [currentPage, setCurrentPage] = useState(1);
    const [itemsPerPage] = useState(10);
    
    // CPF Dropdown
    const [availableCpfs, setAvailableCpfs] = useState([]);
    const [showCpfDropdown, setShowCpfDropdown] = useState(false);
    
    // Modals
    const [showXmlModal, setShowXmlModal] = useState(false);
    const [xmlContent, setXmlContent] = useState('');
    const [selectedDraft, setSelectedDraft] = useState(null);
    
    // Modal de Assinatura
    const [showSignModal, setShowSignModal] = useState(false);
    const [signDraftId, setSignDraftId] = useState(null);
    
    // Modal de Envio
    const [showSendModal, setShowSendModal] = useState(false);
    const [sendDraftId, setSendDraftId] = useState(null);
    const [sendAmbiente, setSendAmbiente] = useState('homologacao');
    
    const [actionLoading, setActionLoading] = useState(null);
    
    // Auto-refresh
    const refreshInterval = useRef(null);
    
    // Modal Gerar XML S-2500
    const [showGenerateModal, setShowGenerateModal] = useState(false);
    const [generateCpf, setGenerateCpf] = useState('');
    const [generateLoading, setGenerateLoading] = useState(false);
    const [showGenerateCpfDropdown, setShowGenerateCpfDropdown] = useState(false);
    
    // Modal S-3500 Exclusão
    const [showS3500Modal, setShowS3500Modal] = useState(false);
    const [s3500FormData, setS3500FormData] = useState({
        nr_rec_evt: '',
        nr_proc_trab: '',
        cpf_trab: ''
    });
    const [lastRecibo, setLastRecibo] = useState(null);
    
    // Painel de Debug de Ocorrências
    const [showDebugPanel, setShowDebugPanel] = useState(false);
    const [debugOcorrencia, setDebugOcorrencia] = useState(null);

    // Carregar lista de CPFs disponíveis
    const loadAvailableCpfs = useCallback(async () => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/s2500/drafts', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const allDrafts = response.data.drafts || response.data || [];
            const cpfs = [...new Set(allDrafts
                .map(d => d.formData?.ideTrab?.cpfTrab || d.cpfTrab)
                .filter(Boolean)
            )];
            setAvailableCpfs(cpfs);
        } catch (err) {
            console.error('Erro ao carregar CPFs:', err);
        }
    }, []);

    const loadDrafts = useCallback(async (cpfFilter = null) => {
        setLoading(true);
        setError('');
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/s2500/drafts', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const allDrafts = response.data.drafts || response.data || [];
            
            let filteredDrafts = allDrafts.filter(d => 
                d.formData?.xmlGerado || d.status !== 'draft'
            );
            
            const cpfToFilter = cpfFilter !== null ? cpfFilter : filterCpf;
            if (cpfToFilter) {
                const cpfClean = cpfToFilter.replace(/\D/g, '');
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

    // Auto-refresh a cada 5 segundos (igual S-2501)
    useEffect(() => {
        loadDrafts();
        loadAvailableCpfs();
        
        refreshInterval.current = setInterval(() => {
            loadDrafts();
        }, 5000);
        
        return () => {
            if (refreshInterval.current) {
                clearInterval(refreshInterval.current);
            }
        };
    }, [loadDrafts, loadAvailableCpfs]);

    // Reconstruir XML de objeto para string
    const reconstructXml = (xml) => {
        if (typeof xml === 'string') return xml;
        if (typeof xml === 'object' && !Array.isArray(xml)) {
            const chars = Array(Math.max(...Object.keys(xml).map(Number)) + 1).fill('');
            Object.entries(xml).forEach(([k, v]) => chars[parseInt(k)] = v);
            return chars.join('');
        }
        return '';
    };

    // Visualizar XML
    const handleViewXml = (draft) => {
        const xml = reconstructXml(draft.formData?.xmlGerado);
        setXmlContent(xml || 'XML não disponível');
        setSelectedDraft(draft);
        setShowXmlModal(true);
    };

    // Baixar XML
    const handleDownloadXml = (draft) => {
        const xml = reconstructXml(draft.formData?.xmlGerado);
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

    // Abrir modal de assinatura
    const handleSignXml = (draftId) => {
        setSignDraftId(draftId);
        setShowSignModal(true);
    };
    
    // Executar assinatura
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

    // Abrir modal de envio
    const handleSendXml = (draftId) => {
        setSendDraftId(draftId);
        setSendAmbiente('homologacao');
        setShowSendModal(true);
    };

    // Executar envio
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

    // Extrair dados do draft (igual formato S-2501)
    const extractDraftInfo = (draft) => {
        const formData = draft.formData || {};
        return {
            id: draft.id || draft._id,
            cnpj: formData.ideEmpregador?.nrInsc || draft.cnpj || '-',
            cpfTrab: formData.ideTrab?.cpfTrab || draft.cpfTrab || '-',
            nmTrab: formData.ideTrab?.nmTrab || draft.nmTrab || '-',
            nrProcTrab: formData.infoProcesso?.nrProcTrab || draft.nrProcTrab || '-',
            status: draft.status || 'draft',
            recibo: draft.nrRecArqBase || draft.recibo || '-',
            dtEnvio: draft.dtEnvio || draft.createdAt,
            dtRecep: draft.dtRecep || draft.updatedAt,
            ocorrencias: draft.ocorrencias || '-',
            hasXml: !!(formData.xmlGerado)
        };
    };

    // Filtro CPF handlers
    const handleCpfFilterChange = (e) => {
        setFilterCpf(e.target.value);
    };

    const handleFilter = () => {
        loadDrafts();
    };

    const handleClearFilter = () => {
        setFilterCpf('');
        loadDrafts('');
    };

    // ========================================
    // DEBUG DE OCORRÊNCIAS
    // ========================================
    const handleOcorrenciaClick = (draft, info) => {
        // Parsear ocorrências para detalhamento
        const ocorrencias = info.ocorrencias || '-';
        const parsed = parseOcorrencias(ocorrencias, draft, info);
        setDebugOcorrencia(parsed);
        setShowDebugPanel(true);
    };

    const parseOcorrencias = (ocorrencias, draft, info) => {
        // Estrutura do retorno do eSocial
        const result = {
            raw: ocorrencias,
            draft: draft,
            info: info,
            errors: [],
            warnings: [],
            infos: [],
            timestamp: new Date().toISOString()
        };

        if (!ocorrencias || ocorrencias === '-') {
            result.infos.push({
                codigo: '000',
                tipo: 'info',
                mensagem: 'Nenhuma ocorrência registrada para este evento.',
                descricao: 'O evento ainda não foi processado pelo eSocial ou não houve retorno.',
                solucao: 'Aguarde o processamento ou verifique se o evento foi enviado corretamente.'
            });
            return result;
        }

        // Tentar parsear como array de ocorrências
        if (Array.isArray(ocorrencias)) {
            ocorrencias.forEach(oc => {
                const item = parseOcorrenciaItem(oc);
                if (item.tipo === 'erro') result.errors.push(item);
                else if (item.tipo === 'aviso') result.warnings.push(item);
                else result.infos.push(item);
            });
        } else if (typeof ocorrencias === 'string') {
            // Se for string, tentar extrair códigos de erro
            const item = parseOcorrenciaItem(ocorrencias);
            
            if (ocorrencias.toLowerCase().includes('erro') || ocorrencias.toLowerCase().includes('rejeit')) {
                result.errors.push(item);
            } else if (ocorrencias.toLowerCase().includes('aviso') || ocorrencias.toLowerCase().includes('atenção')) {
                result.warnings.push(item);
            } else {
                result.infos.push(item);
            }
        }

        return result;
    };

    const parseOcorrenciaItem = (oc) => {
        const ocString = typeof oc === 'string' ? oc : JSON.stringify(oc);
        
        // Catálogo de códigos de erro conhecidos do eSocial
        const catalogoErros = {
            '201': { desc: 'Registro já existe na base', solucao: 'Verifique se o evento já foi enviado anteriormente. Use retificação se necessário.' },
            '202': { desc: 'Dados obrigatórios não preenchidos', solucao: 'Revise o XML e preencha todos os campos obrigatórios marcados.' },
            '301': { desc: 'CPF inválido ou não encontrado', solucao: 'Verifique se o CPF está correto e se o trabalhador está cadastrado no eSocial.' },
            '302': { desc: 'CNPJ inválido', solucao: 'Verifique se o CNPJ do empregador está correto.' },
            '401': { desc: 'Processo trabalhista não localizado', solucao: 'Confirme o número do processo no sistema judiciário.' },
            '402': { desc: 'Data de sentença inválida', solucao: 'A data da sentença deve ser anterior à data de envio do evento.' },
            '501': { desc: 'Categoria do trabalhador incompatível', solucao: 'Verifique se o código de categoria está correto para o tipo de contrato.' },
            '601': { desc: 'Período de apuração inconsistente', solucao: 'Os períodos informados devem ser válidos e consecutivos.' },
            '701': { desc: 'Certificado digital inválido ou expirado', solucao: 'Renove ou importe um certificado digital válido.' },
            '801': { desc: 'Ambiente incorreto', solucao: 'Verifique se está enviando para o ambiente correto (produção/homologação).' },
        };

        // Extrair código
        const codigoMatch = ocString.match(/(\d{3,4})/);
        const codigo = codigoMatch ? codigoMatch[1] : '999';
        
        // Determinar tipo
        let tipo = 'info';
        if (ocString.toLowerCase().includes('erro') || ocString.toLowerCase().includes('rejeit') || ocString.toLowerCase().includes('inválid')) {
            tipo = 'erro';
        } else if (ocString.toLowerCase().includes('aviso') || ocString.toLowerCase().includes('atenção')) {
            tipo = 'aviso';
        }

        const catalogInfo = catalogoErros[codigo] || { desc: 'Código não catalogado', solucao: 'Consulte a documentação do eSocial para mais informações.' };

        return {
            codigo,
            tipo,
            mensagem: ocString.substring(0, 200),
            descricao: catalogInfo.desc,
            solucao: catalogInfo.solucao,
            raw: ocString
        };
    };

    // ========================================
    // GERAR XML S-2500
    // ========================================
    const handleOpenGenerateModal = () => {
        setGenerateCpf('');
        setShowGenerateModal(true);
    };

    const handleGenerateXml = async () => {
        if (!generateCpf) {
            alert('⚠️ Por favor, selecione um CPF para gerar o XML.');
            return;
        }

        setGenerateLoading(true);
        try {
            const token = localStorage.getItem('access_token');
            const cpfClean = generateCpf.replace(/\D/g, '');

            // Buscar drafts do CPF
            const response = await axios.get('http://localhost:8001/api/s2500/drafts', {
                headers: { Authorization: `Bearer ${token}` }
            });

            const allDrafts = response.data.drafts || response.data || [];
            const draft = allDrafts.find(d => {
                const draftCpf = d.formData?.ideTrab?.cpfTrab || d.cpfTrab || '';
                return draftCpf.replace(/\D/g, '') === cpfClean;
            });

            if (!draft) {
                alert('❌ Nenhum rascunho encontrado para este CPF.\n\nCrie um novo evento S-2500 no Wizard primeiro.');
                return;
            }

            // Gerar XML via endpoint
            const generateResponse = await axios.post(
                `http://localhost:8001/api/s2500/generate/${draft._id || draft.id}`,
                {},
                { headers: { Authorization: `Bearer ${token}` } }
            );

            if (generateResponse.data) {
                const data = generateResponse.data;
                alert(`✅ XML S-2500 gerado com sucesso!\n\nEvento ID: ${data.evento_id || 'N/A'}\nTrabalhador: ${draft.formData?.ideTrab?.nmTrab || cpfClean}\nProcesso: ${draft.formData?.infoProcesso?.nrProcTrab || 'N/A'}`);
                setShowGenerateModal(false);
                loadDrafts();
            }
        } catch (err) {
            console.error('Erro ao gerar XML:', err);
            alert('❌ Erro ao gerar XML: ' + (err.response?.data?.detail || err.message));
        } finally {
            setGenerateLoading(false);
        }
    };

    // ========================================
    // S-3500 - EXCLUSÃO DE EVENTOS
    // ========================================
    const handleOpenS3500Modal = () => {
        setS3500FormData({
            nr_rec_evt: '',
            nr_proc_trab: '',
            cpf_trab: ''
        });
        setLastRecibo(null);
        setShowS3500Modal(true);
    };

    const handleS3500FormChange = (e) => {
        const { name, value } = e.target;
        setS3500FormData(prev => ({ ...prev, [name]: value }));
    };

    const handleBuscarUltimoRecibo = async () => {
        const cpf = s3500FormData.cpf_trab.replace(/\D/g, '');
        
        if (!cpf) {
            alert('Por favor, informe o CPF do trabalhador.');
            return;
        }
        
        setActionLoading('buscar-recibo');
        try {
            const token = localStorage.getItem('access_token');
            
            const response = await axios.get('http://localhost:8001/api/s2500/drafts', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const allDrafts = response.data.drafts || response.data || [];
            
            // Filtrar por CPF e status enviado com recibo
            const registrosComRecibo = allDrafts.filter(d => {
                const draftCpf = d.formData?.ideTrab?.cpfTrab || '';
                return draftCpf.includes(cpf) && 
                       (d.status === 'sent' || d.status === 'processed') && 
                       d.nrRecArqBase;
            });
            
            if (registrosComRecibo.length === 0) {
                alert('Nenhum registro enviado com recibo encontrado para este CPF.');
                return;
            }
            
            // Ordenar por data (mais recente primeiro)
            registrosComRecibo.sort((a, b) => {
                const dateA = new Date(a.updatedAt || a.createdAt);
                const dateB = new Date(b.updatedAt || b.createdAt);
                return dateB - dateA;
            });
            
            const ultimoRegistro = registrosComRecibo[0];
            
            setLastRecibo(ultimoRegistro);
            setS3500FormData(prev => ({
                ...prev,
                nr_rec_evt: ultimoRegistro.nrRecArqBase,
                nr_proc_trab: ultimoRegistro.formData?.infoProcesso?.nrProcTrab || ''
            }));
            
            alert(`✅ Último recibo encontrado!\n\nRecibo: ${ultimoRegistro.nrRecArqBase}\nProcesso: ${ultimoRegistro.formData?.infoProcesso?.nrProcTrab || 'N/A'}`);
            
        } catch (err) {
            alert('❌ Erro ao buscar último recibo: ' + (err.response?.data?.detail || err.message));
        } finally {
            setActionLoading(null);
        }
    };

    const handleS3500Submit = async (e) => {
        e.preventDefault();
        
        if (!s3500FormData.nr_rec_evt) {
            alert('⚠️ Número do recibo é obrigatório para exclusão.');
            return;
        }
        
        setActionLoading('s3500-submit');
        
        try {
            const token = localStorage.getItem('access_token');
            const formDataToSend = new FormData();
            
            formDataToSend.append('tp_evento', 'S-2500');
            formDataToSend.append('nr_rec_evt', s3500FormData.nr_rec_evt);
            formDataToSend.append('nr_proc_trab', s3500FormData.nr_proc_trab);
            
            if (s3500FormData.cpf_trab) {
                formDataToSend.append('cpf_trab', s3500FormData.cpf_trab.replace(/\D/g, ''));
            }

            const response = await axios.post('http://localhost:8001/api/esocial/s3500/generate', formDataToSend, {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            alert(`✅ XML S-3500 (Exclusão) gerado com sucesso!\n\nEvento ID: ${response.data.evento_id || 'N/A'}\nRecibo excluído: ${s3500FormData.nr_rec_evt}\nProcesso: ${s3500FormData.nr_proc_trab}`);
            setShowS3500Modal(false);
            loadDrafts();
        } catch (err) {
            alert('❌ Erro ao gerar XML S-3500: ' + (err.response?.data?.detail || err.message));
        } finally {
            setActionLoading(null);
        }
    };

    return (
        <div className="form-container">
            <h2 className="form-title">📡 Repositório WebService - S-2500</h2>
            
            {/* Legenda igual S-2501 */}
            <div style={{ 
                fontSize: '12px', 
                color: '#666', 
                marginBottom: '15px',
                padding: '8px',
                backgroundColor: '#f5f5f5',
                borderRadius: '4px',
                border: '1px solid #e0e0e0'
            }}>				
                <strong>Legenda Status:</strong> G = Gerado | A = Assinado | S = Enviado com Sucesso | PS = Processado com Sucesso | RJ = Rejeitado | E = Erro<br />
                <strong>Evento:</strong> S-2500 - Processo Trabalhista
            </div>
            
            {/* Filtros e Ações - igual S-2501 */}
            <div className="repos-filters" style={{ 
                marginBottom: '20px', 
                display: 'flex', 
                gap: '10px', 
                alignItems: 'center',
                flexWrap: 'wrap',
                fontSize: '14px'
            }}>
                <div style={{ position: 'relative', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <label style={{ fontWeight: 'bold', color: '#333', fontSize: '14px' }}>CPF:</label>
                    <div style={{ position: 'relative', display: 'inline-block' }}>
                        <input
                            type="text"
                            placeholder="Digite ou selecione CPF"
                            value={filterCpf}
                            onChange={handleCpfFilterChange}
                            onFocus={() => setShowCpfDropdown(true)}
                            onBlur={() => setTimeout(() => setShowCpfDropdown(false), 200)}
                            autoComplete="off"
                            style={{ 
                                padding: '8px', 
                                width: '250px',
                                fontSize: '14px',
                                boxSizing: 'border-box',
                                border: '1px solid #ddd',
                                borderRadius: '4px'
                            }}
                        />
                        {showCpfDropdown && availableCpfs.length > 0 && (
                            <div style={{
                                position: 'absolute',
                                top: '100%',
                                left: 0,
                                width: '250px',
                                maxHeight: '250px',
                                overflowY: 'auto',
                                backgroundColor: 'white',
                                border: '1px solid #ddd',
                                borderRadius: '4px',
                                boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
                                zIndex: 1000,
                                marginTop: '2px'
                            }}>
                                {availableCpfs
                                    .filter(cpf => {
                                        const searchTerm = filterCpf.replace(/\D/g, '');
                                        return searchTerm === '' || cpf.includes(searchTerm);
                                    })
                                    .slice(0, 10)
                                    .map((cpf, idx) => (
                                        <div
                                            key={idx}
                                            onClick={() => {
                                                setFilterCpf(formatCPF(cpf));
                                                setShowCpfDropdown(false);
                                                loadDrafts(cpf);
                                            }}
                                            style={{
                                                padding: '10px',
                                                cursor: 'pointer',
                                                fontSize: '14px',
                                                borderBottom: idx < 9 ? '1px solid #eee' : 'none',
                                                display: 'flex',
                                                justifyContent: 'space-between',
                                                alignItems: 'center'
                                            }}
                                            onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#f0f7ff'}
                                            onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'white'}
                                        >
                                            <span style={{ fontWeight: '500' }}>{formatCPF(cpf)}</span>
                                            <span style={{ color: '#666', fontSize: '12px' }}>{cpf}</span>
                                        </div>
                                    ))
                                }
                                {availableCpfs.filter(cpf => {
                                    const searchTerm = filterCpf.replace(/\D/g, '');
                                    return searchTerm === '' || cpf.includes(searchTerm);
                                }).length === 0 && (
                                    <div style={{ padding: '10px', color: '#999', fontSize: '13px', textAlign: 'center' }}>
                                        Nenhum CPF encontrado
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                </div>
                <button onClick={handleFilter} className="gradient-button" style={{ fontSize: '14px' }}>🔍 Buscar</button>
                <button onClick={handleClearFilter} className="gradient-button" style={{ fontSize: '14px' }}>✖️ Limpar</button>
                <button 
                    onClick={handleOpenGenerateModal} 
                    className="gradient-button" 
                    style={{ 
                        marginLeft: 'auto', 
                        background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)',
                        fontSize: '14px'
                    }}
                    disabled={loading}
                >
                    {loading ? '⏳ Carregando...' : '📄 Gerar XML S-2500'}
                </button>
                <button 
                    onClick={handleOpenS3500Modal} 
                    className="gradient-button" 
                    style={{ 
                        background: 'linear-gradient(135deg, #FF5722 0%, #E64A19 100%)',
                        fontSize: '14px'
                    }}
                    disabled={loading}
                >
                    {loading ? '⏳ Carregando...' : '🗑️ Gerar XML S-3500'}
                </button>
                <div style={{ fontSize: '13px', color: '#666' }}>
                    📊 Total: <strong>{drafts.length}</strong> registros
                </div>
            </div>

            {error && <div style={{ color: 'red', marginBottom: '10px', fontSize: '14px' }}>{error}</div>}
            {loading && <div style={{ fontSize: '14px' }}>Carregando dados...</div>}

            {/* Tabela com scroll vertical - igual S-2501 */}
            <div style={{ 
                overflowX: 'auto',
                maxHeight: '600px',
                overflowY: 'auto',
                border: '1px solid #ddd',
                borderRadius: '8px',
                maxWidth: '100%',
                boxSizing: 'border-box'
            }}>
                <table className="repos-table" style={{ 
                    fontSize: '13px',
                    width: '100%',
                    tableLayout: 'fixed'
                }}>
                    <thead style={{ 
                        position: 'sticky', 
                        top: 0, 
                        backgroundColor: '#fff',
                        zIndex: 10,
                        boxShadow: '0 2px 2px -1px rgba(0,0,0,0.1)',
                        fontSize: '13px'
                    }}>
                        <tr>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '60px' }}>ID</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '130px' }}>CNPJ</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '120px' }}>CPF</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '160px' }}>Processo</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '120px' }}>Recibo</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '110px' }}>Dt Envio</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '110px' }}>Dt Recep</th>
                            <th style={{ textAlign: 'center', fontSize: '12px', padding: '10px 8px', width: '50px' }}>Status</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '150px' }}>Ocorrências</th>
                            <th style={{ textAlign: 'center', fontSize: '12px', padding: '10px 8px', width: '180px' }}>XML</th>
                        </tr>
                    </thead>
                    <tbody style={{ fontSize: '13px' }}>
                        {currentItems.length === 0 ? (
                            <tr>
                                <td colSpan="10" style={{ padding: '20px', textAlign: 'center', color: '#666' }}>
                                    Nenhum registro encontrado
                                </td>
                            </tr>
                        ) : (
                            currentItems.map((draft) => {
                                const info = extractDraftInfo(draft);
                                const isLoading = actionLoading === info.id;
                                const statusCode = getStatusCode(info.status);
                                
                                return (
                                    <tr key={info.id} style={{ fontSize: '13px' }}>
                                        <td style={{ padding: '8px' }}>
                                            <span title={info.id}>{info.id?.slice(-6) || '-'}</span>
                                        </td>
                                        <td style={{ padding: '8px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: '11px' }} title={info.cnpj}>
                                            {formatCNPJ(info.cnpj)}
                                        </td>
                                        <td style={{ padding: '8px', fontSize: '12px' }}>{formatCPF(info.cpfTrab)}</td>
                                        <td style={{ padding: '8px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: '11px' }} title={info.nrProcTrab}>
                                            {info.nrProcTrab}
                                        </td>
                                        <td style={{ padding: '8px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: '11px' }} title={info.recibo}>
                                            {info.recibo}
                                        </td>
                                        <td style={{ padding: '8px', fontSize: '11px' }}>{formatDateTime(info.dtEnvio)}</td>
                                        <td style={{ padding: '8px', fontSize: '11px' }}>{formatDateTime(info.dtRecep)}</td>
                                        <td style={{ textAlign: 'center', padding: '8px' }}>
                                            <span style={{ 
                                                padding: '2px 6px', 
                                                borderRadius: '3px',
                                                backgroundColor: 
                                                    statusCode === 'S' ? '#c8e6c9' : 
                                                    statusCode === 'PS' ? '#a5d6a7' :
                                                    statusCode === 'G' ? '#e1bee7' :
                                                    statusCode === 'A' ? '#ffe0b2' :
                                                    statusCode === 'RJ' ? '#ef9a9a' :
                                                    statusCode === 'E' ? '#ffcdd2' :
                                                    '#f5f5f5',
                                                fontSize: '11px',
                                                fontWeight: '500'
                                            }}>
                                                {statusCode}
                                            </span>
                                        </td>
                                        <td style={{ maxWidth: '150px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', padding: '8px', fontSize: '11px' }} title="Clique para ver detalhes">
                                            <span 
                                                onClick={() => handleOcorrenciaClick(draft, info)}
                                                style={{ 
                                                    cursor: 'pointer', 
                                                    color: info.ocorrencias && info.ocorrencias !== '-' ? '#1976D2' : '#999',
                                                    textDecoration: info.ocorrencias && info.ocorrencias !== '-' ? 'underline' : 'none',
                                                    display: 'inline-block',
                                                    maxWidth: '140px',
                                                    overflow: 'hidden',
                                                    textOverflow: 'ellipsis'
                                                }}
                                            >
                                                {info.ocorrencias || '-'}
                                            </span>
                                        </td>
                                        <td style={{ textAlign: 'center', padding: '8px' }}>
                                            {info.hasXml ? (
                                                <div style={{ display: 'flex', gap: '3px', justifyContent: 'center', flexWrap: 'wrap' }}>
                                                    <button 
                                                        onClick={() => handleViewXml(draft)}
                                                        className="gradient-button"
                                                        style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)' }}
                                                        title="Visualizar XML"
                                                        disabled={isLoading}
                                                    >
                                                        👁️
                                                    </button>
                                                    <button 
                                                        onClick={() => handleDownloadXml(draft)}
                                                        className="gradient-button"
                                                        style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #FF9800 0%, #F57C00 100%)' }}
                                                        title="Download XML"
                                                        disabled={isLoading}
                                                    >
                                                        ⬇️
                                                    </button>
                                                    {info.status === 'generated' && (
                                                        <button 
                                                            onClick={() => handleSignXml(info.id)}
                                                            className="gradient-button"
                                                            style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)' }}
                                                            title="Assinar XML"
                                                            disabled={isLoading}
                                                        >
                                                            {isLoading ? '⏳' : '✍️'}
                                                        </button>
                                                    )}
                                                    {info.status === 'signed' && (
                                                        <button 
                                                            onClick={() => handleSendXml(info.id)}
                                                            className="gradient-button"
                                                            style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
                                                            title="Enviar para eSocial"
                                                            disabled={isLoading}
                                                        >
                                                            {isLoading ? '⏳' : '📤'}
                                                        </button>
                                                    )}
                                                    {(info.status === 'sent' || info.status === 'processed') && (
                                                        <button 
                                                            onClick={() => handleConsultar(info.id)}
                                                            className="gradient-button"
                                                            style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #00BCD4 0%, #0097A7 100%)' }}
                                                            title="Consultar status"
                                                            disabled={isLoading}
                                                        >
                                                            {isLoading ? '⏳' : '🔍'}
                                                        </button>
                                                    )}
                                                </div>
                                            ) : (
                                                <span style={{ color: '#999', fontSize: '11px' }}>-</span>
                                            )}
                                        </td>
                                    </tr>
                                );
                            })
                        )}
                    </tbody>
                </table>
            </div>

            {/* Controles de Paginação - igual S-2501 */}
            {drafts.length > 0 && (
                <div style={{ 
                    marginTop: '20px', 
                    display: 'flex', 
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '10px',
                    backgroundColor: '#f5f5f5',
                    borderRadius: '8px'
                }}>
                    <div style={{ fontSize: '14px', color: '#666' }}>
                        Mostrando {Math.min((currentPage - 1) * itemsPerPage + 1, drafts.length)} até {Math.min(currentPage * itemsPerPage, drafts.length)} de {drafts.length} registros
                    </div>
                    <div style={{ display: 'flex', gap: '10px' }}>
                        <button 
                            onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
                            disabled={currentPage === 1}
                            className="gradient-button"
                            style={{ fontSize: '12px', padding: '6px 12px' }}
                        >
                            ◀ Anterior
                        </button>
                        <span style={{ 
                            display: 'flex', 
                            alignItems: 'center', 
                            padding: '0 15px',
                            fontSize: '13px',
                            fontWeight: 'bold'
                        }}>
                            Página {currentPage} de {totalPages}
                        </span>
                        <button 
                            onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
                            disabled={currentPage === totalPages}
                            className="gradient-button"
                            style={{ fontSize: '12px', padding: '6px 12px' }}
                        >
                            Próximo ▶
                        </button>
                    </div>
                </div>
            )}

            {/* Painel de Debug de Ocorrências */}
            {showDebugPanel && debugOcorrencia && (
                <div style={{
                    marginTop: '20px',
                    border: '2px solid #1976D2',
                    borderRadius: '12px',
                    overflow: 'hidden',
                    boxShadow: '0 4px 20px rgba(25, 118, 210, 0.2)'
                }}>
                    {/* Header */}
                    <div style={{
                        background: 'linear-gradient(135deg, #1976D2 0%, #1565C0 100%)',
                        color: 'white',
                        padding: '16px 20px',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center'
                    }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                            <span style={{ fontSize: '24px' }}>🔍</span>
                            <div>
                                <h3 style={{ margin: 0, fontSize: '16px', fontWeight: '600' }}>
                                    Debug de Ocorrências - S-2500
                                </h3>
                                <span style={{ fontSize: '12px', opacity: 0.9 }}>
                                    {debugOcorrencia.info?.nmTrab || 'Evento'} • CPF: {formatCPF(debugOcorrencia.info?.cpfTrab)}
                                </span>
                            </div>
                        </div>
                        <button 
                            onClick={() => setShowDebugPanel(false)}
                            style={{
                                background: 'rgba(255,255,255,0.2)',
                                border: 'none',
                                borderRadius: '50%',
                                width: '32px',
                                height: '32px',
                                cursor: 'pointer',
                                color: 'white',
                                fontSize: '16px'
                            }}
                        >
                            ✕
                        </button>
                    </div>

                    {/* Body */}
                    <div style={{ padding: '20px', backgroundColor: '#fafafa' }}>
                        {/* Info do Evento */}
                        <div style={{
                            display: 'grid',
                            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                            gap: '16px',
                            marginBottom: '20px'
                        }}>
                            <div style={{ background: 'white', padding: '12px', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                                <div style={{ fontSize: '11px', color: '#666', marginBottom: '4px' }}>📋 ID do Registro</div>
                                <div style={{ fontSize: '13px', fontWeight: '600', fontFamily: 'monospace' }}>
                                    {debugOcorrencia.info?.id?.slice(-12) || '-'}
                                </div>
                            </div>
                            <div style={{ background: 'white', padding: '12px', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                                <div style={{ fontSize: '11px', color: '#666', marginBottom: '4px' }}>⚖️ Processo</div>
                                <div style={{ fontSize: '13px', fontWeight: '600' }}>
                                    {debugOcorrencia.info?.nrProcTrab || '-'}
                                </div>
                            </div>
                            <div style={{ background: 'white', padding: '12px', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                                <div style={{ fontSize: '11px', color: '#666', marginBottom: '4px' }}>📊 Status</div>
                                <div style={{ fontSize: '13px', fontWeight: '600' }}>
                                    {debugOcorrencia.info?.status?.toUpperCase() || '-'}
                                </div>
                            </div>
                            <div style={{ background: 'white', padding: '12px', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                                <div style={{ fontSize: '11px', color: '#666', marginBottom: '4px' }}>🧾 Recibo</div>
                                <div style={{ fontSize: '13px', fontWeight: '600', fontFamily: 'monospace' }}>
                                    {debugOcorrencia.info?.recibo || '-'}
                                </div>
                            </div>
                        </div>

                        {/* Ocorrência Raw */}
                        <div style={{
                            background: '#263238',
                            color: '#e0e0e0',
                            padding: '16px',
                            borderRadius: '8px',
                            marginBottom: '20px',
                            fontFamily: 'monospace',
                            fontSize: '12px',
                            overflowX: 'auto'
                        }}>
                            <div style={{ color: '#81c784', marginBottom: '8px', fontSize: '11px' }}>// Mensagem Original</div>
                            <pre style={{ margin: 0, whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
                                {debugOcorrencia.raw || 'Nenhuma ocorrência'}
                            </pre>
                        </div>

                        {/* Erros */}
                        {debugOcorrencia.errors.length > 0 && (
                            <div style={{ marginBottom: '16px' }}>
                                <h4 style={{ 
                                    margin: '0 0 12px 0', 
                                    color: '#c62828', 
                                    fontSize: '14px',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '8px'
                                }}>
                                    ❌ Erros ({debugOcorrencia.errors.length})
                                </h4>
                                {debugOcorrencia.errors.map((err, idx) => (
                                    <div key={idx} style={{
                                        background: '#ffebee',
                                        border: '1px solid #ef9a9a',
                                        borderRadius: '8px',
                                        padding: '16px',
                                        marginBottom: '8px'
                                    }}>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                                            <span style={{
                                                background: '#c62828',
                                                color: 'white',
                                                padding: '2px 8px',
                                                borderRadius: '4px',
                                                fontSize: '11px',
                                                fontWeight: '600'
                                            }}>
                                                Código {err.codigo}
                                            </span>
                                            <span style={{ fontSize: '13px', fontWeight: '600', color: '#c62828' }}>
                                                {err.descricao}
                                            </span>
                                        </div>
                                        <div style={{ fontSize: '12px', color: '#333', marginBottom: '8px' }}>
                                            {err.mensagem}
                                        </div>
                                        <div style={{
                                            background: '#fff3e0',
                                            padding: '10px',
                                            borderRadius: '6px',
                                            fontSize: '12px',
                                            color: '#e65100'
                                        }}>
                                            💡 <strong>Solução:</strong> {err.solucao}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}

                        {/* Avisos */}
                        {debugOcorrencia.warnings.length > 0 && (
                            <div style={{ marginBottom: '16px' }}>
                                <h4 style={{ 
                                    margin: '0 0 12px 0', 
                                    color: '#f57c00', 
                                    fontSize: '14px',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '8px'
                                }}>
                                    ⚠️ Avisos ({debugOcorrencia.warnings.length})
                                </h4>
                                {debugOcorrencia.warnings.map((warn, idx) => (
                                    <div key={idx} style={{
                                        background: '#fff3e0',
                                        border: '1px solid #ffcc80',
                                        borderRadius: '8px',
                                        padding: '16px',
                                        marginBottom: '8px'
                                    }}>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                                            <span style={{
                                                background: '#f57c00',
                                                color: 'white',
                                                padding: '2px 8px',
                                                borderRadius: '4px',
                                                fontSize: '11px',
                                                fontWeight: '600'
                                            }}>
                                                Código {warn.codigo}
                                            </span>
                                        </div>
                                        <div style={{ fontSize: '12px', color: '#333' }}>
                                            {warn.mensagem}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}

                        {/* Informações */}
                        {debugOcorrencia.infos.length > 0 && (
                            <div>
                                <h4 style={{ 
                                    margin: '0 0 12px 0', 
                                    color: '#1976D2', 
                                    fontSize: '14px',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '8px'
                                }}>
                                    ℹ️ Informações ({debugOcorrencia.infos.length})
                                </h4>
                                {debugOcorrencia.infos.map((info, idx) => (
                                    <div key={idx} style={{
                                        background: '#e3f2fd',
                                        border: '1px solid #90caf9',
                                        borderRadius: '8px',
                                        padding: '16px',
                                        marginBottom: '8px'
                                    }}>
                                        <div style={{ fontSize: '13px', color: '#1565c0', marginBottom: '8px' }}>
                                            {info.mensagem}
                                        </div>
                                        <div style={{ fontSize: '12px', color: '#333' }}>
                                            {info.descricao}
                                        </div>
                                        {info.solucao && (
                                            <div style={{
                                                marginTop: '8px',
                                                padding: '8px',
                                                background: '#e8f5e9',
                                                borderRadius: '4px',
                                                fontSize: '12px',
                                                color: '#2e7d32'
                                            }}>
                                                💡 {info.solucao}
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>
                        )}

                        {/* Timestamp */}
                        <div style={{
                            marginTop: '16px',
                            paddingTop: '16px',
                            borderTop: '1px solid #e0e0e0',
                            fontSize: '11px',
                            color: '#999',
                            textAlign: 'right'
                        }}>
                            🕐 Análise gerada em: {new Date(debugOcorrencia.timestamp).toLocaleString('pt-BR')}
                        </div>
                    </div>
                </div>
            )}

            {/* Modal View XML */}
            {showXmlModal && (
                <div className="repos-modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowXmlModal(false); }}>
                    <div className="repos-modal wide xml-modal">
                        <div className="repos-modal-header">
                            <div className="repos-modal-header-left">
                                <div className="repos-modal-icon">📄</div>
                                <h2 className="repos-modal-title">
                                    XML S-2500 - {selectedDraft?.formData?.ideTrab?.nmTrab || 'Visualização'}
                                </h2>
                            </div>
                            <button className="repos-modal-close" onClick={() => setShowXmlModal(false)}>
                                ✖
                            </button>
                        </div>
                        <div className="repos-modal-body">
                            <pre className="repos-xml-preview">{xmlContent}</pre>
                        </div>
                        <div className="repos-modal-footer">
                            <button
                                onClick={() => {
                                    navigator.clipboard.writeText(xmlContent);
                                    alert('✅ XML copiado para a área de transferência!');
                                }}
                                className="gradient-button"
                            >
                                📋 Copiar
                            </button>
                            <button
                                onClick={() => handleDownloadXml(selectedDraft)}
                                className="gradient-button"
                                style={{ background: 'linear-gradient(135deg, #FF9800 0%, #F57C00 100%)' }}
                            >
                                ⬇️ Download
                            </button>
                            <button
                                onClick={() => setShowXmlModal(false)}
                                className="gradient-button"
                                style={{ background: 'linear-gradient(135deg, #666 0%, #444 100%)' }}
                            >
                                Fechar
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal Sign */}
            {showSignModal && (
                <div className="repos-modal-overlay">
                    <div className="repos-modal">
                        <div className="repos-modal-header">
                            <div className="repos-modal-header-left">
                                <div className="repos-modal-icon">🔏</div>
                                <h2 className="repos-modal-title">Assinar XML S-2500</h2>
                            </div>
                        </div>
                        <div className="repos-modal-body">
                            <p className="repos-modal-description">
                                O XML será assinado digitalmente usando o certificado importado.
                                A senha já foi validada na importação do certificado.
                            </p>
                        </div>
                        <div className="repos-modal-footer">
                            <button
                                onClick={() => { setShowSignModal(false); setSignDraftId(null); }}
                                className="gradient-button"
                                style={{ background: 'linear-gradient(135deg, #666 0%, #444 100%)' }}
                            >
                                Cancelar
                            </button>
                            <button
                                onClick={handleSignSubmit}
                                className="gradient-button"
                                style={{ background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)' }}
                            >
                                ✍️ Assinar com Certificado
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal Send */}
            {showSendModal && (
                <div className="repos-modal-overlay">
                    <div className="repos-modal">
                        <div className="repos-modal-header">
                            <div className="repos-modal-header-left">
                                <div className="repos-modal-icon">📤</div>
                                <h2 className="repos-modal-title">Enviar S-2500 para eSocial</h2>
                            </div>
                        </div>
                        <div className="repos-modal-body">
                            <p className="repos-modal-description">
                                Enviar XML assinado para o webservice do eSocial via SOAP.
                                A autenticação será feita com o certificado importado.
                            </p>
                            <div style={{ marginTop: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>🌐 Ambiente:</label>
                                <select
                                    value={sendAmbiente}
                                    onChange={(e) => setSendAmbiente(e.target.value)}
                                    style={{ 
                                        width: '100%', 
                                        padding: '10px', 
                                        borderRadius: '4px', 
                                        border: '1px solid #ddd',
                                        fontSize: '14px'
                                    }}
                                >
                                    <option value="homologacao">🧪 Homologação</option>
                                    <option value="producao_restrita">🏭 Produção Restrita</option>
                                </select>
                            </div>
                        </div>
                        <div className="repos-modal-footer">
                            <button
                                onClick={() => { setShowSendModal(false); setSendDraftId(null); }}
                                className="gradient-button"
                                style={{ background: 'linear-gradient(135deg, #666 0%, #444 100%)' }}
                            >
                                Cancelar
                            </button>
                            <button
                                onClick={handleSendSubmit}
                                className="gradient-button"
                                style={{ background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
                            >
                                📤 Enviar para eSocial
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal Gerar XML S-2500 */}
            {showGenerateModal && (
                <div className="repos-modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowGenerateModal(false); }}>
                    <div className="repos-modal">
                        <div className="repos-modal-header">
                            <div className="repos-modal-header-left">
                                <div className="repos-modal-icon">📄</div>
                                <h2 className="repos-modal-title">Gerar XML S-2500</h2>
                            </div>
                            <button className="repos-modal-close" onClick={() => setShowGenerateModal(false)}>✖</button>
                        </div>
                        <div className="repos-modal-body">
                            <p className="repos-modal-description">
                                Selecione o CPF do trabalhador para gerar o XML S-2500.
                                O rascunho deve ter sido criado previamente no Wizard.
                            </p>
                            <div style={{ marginTop: '20px' }}>
                                <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>👤 CPF do Trabalhador:</label>
                                <div style={{ position: 'relative' }}>
                                    <input
                                        type="text"
                                        placeholder="Digite ou selecione o CPF"
                                        value={generateCpf}
                                        onChange={(e) => setGenerateCpf(e.target.value)}
                                        onFocus={() => setShowGenerateCpfDropdown(true)}
                                        onBlur={() => setTimeout(() => setShowGenerateCpfDropdown(false), 200)}
                                        style={{ 
                                            width: '100%', 
                                            padding: '12px', 
                                            borderRadius: '6px', 
                                            border: '1px solid #ddd',
                                            fontSize: '16px',
                                            boxSizing: 'border-box'
                                        }}
                                    />
                                    {showGenerateCpfDropdown && availableCpfs.length > 0 && (
                                        <div style={{
                                            position: 'absolute',
                                            top: '100%',
                                            left: 0,
                                            width: '100%',
                                            maxHeight: '200px',
                                            overflowY: 'auto',
                                            backgroundColor: 'white',
                                            border: '1px solid #ddd',
                                            borderRadius: '4px',
                                            boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
                                            zIndex: 1000
                                        }}>
                                            {availableCpfs
                                                .filter(cpf => !generateCpf || cpf.includes(generateCpf.replace(/\D/g, '')))
                                                .slice(0, 10)
                                                .map((cpf, idx) => (
                                                    <div
                                                        key={idx}
                                                        onClick={() => {
                                                            setGenerateCpf(formatCPF(cpf));
                                                            setShowGenerateCpfDropdown(false);
                                                        }}
                                                        style={{
                                                            padding: '12px',
                                                            cursor: 'pointer',
                                                            borderBottom: '1px solid #eee'
                                                        }}
                                                        onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#f0f7ff'}
                                                        onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'white'}
                                                    >
                                                        {formatCPF(cpf)}
                                                    </div>
                                                ))
                                            }
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                        <div className="repos-modal-footer">
                            <button
                                onClick={() => setShowGenerateModal(false)}
                                className="gradient-button"
                                style={{ background: 'linear-gradient(135deg, #666 0%, #444 100%)' }}
                            >
                                Cancelar
                            </button>
                            <button
                                onClick={handleGenerateXml}
                                className="gradient-button"
                                style={{ background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)' }}
                                disabled={generateLoading || !generateCpf}
                            >
                                {generateLoading ? '⏳ Gerando...' : '📄 Gerar XML'}
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal S-3500 - Exclusão de Eventos */}
            {showS3500Modal && (
                <div className="repos-modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowS3500Modal(false); }}>
                    <div className="repos-modal">
                        <div className="repos-modal-header">
                            <div className="repos-modal-header-left">
                                <div className="repos-modal-icon">🗑️</div>
                                <h2 className="repos-modal-title">Gerar XML S-3500 - Exclusão</h2>
                            </div>
                            <button className="repos-modal-close" onClick={() => setShowS3500Modal(false)}>✖</button>
                        </div>
                        <form onSubmit={handleS3500Submit}>
                            <div className="repos-modal-body">
                                <p className="repos-modal-description">
                                    O S-3500 é usado para excluir eventos S-2500 já enviados ao eSocial.
                                    Informe o número do recibo do evento que deseja excluir.
                                </p>
                                
                                <div style={{ marginTop: '20px' }}>
                                    <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>👤 CPF do Trabalhador:</label>
                                    <div style={{ display: 'flex', gap: '10px' }}>
                                        <input
                                            type="text"
                                            name="cpf_trab"
                                            placeholder="000.000.000-00"
                                            value={s3500FormData.cpf_trab}
                                            onChange={handleS3500FormChange}
                                            style={{ 
                                                flex: 1,
                                                padding: '10px', 
                                                borderRadius: '4px', 
                                                border: '1px solid #ddd',
                                                fontSize: '14px'
                                            }}
                                        />
                                        <button
                                            type="button"
                                            onClick={handleBuscarUltimoRecibo}
                                            className="gradient-button"
                                            style={{ 
                                                background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)',
                                                whiteSpace: 'nowrap'
                                            }}
                                            disabled={actionLoading === 'buscar-recibo'}
                                        >
                                            {actionLoading === 'buscar-recibo' ? '⏳' : '🔍 Buscar Recibo'}
                                        </button>
                                    </div>
                                </div>

                                <div style={{ marginTop: '15px' }}>
                                    <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>
                                        🧾 Número do Recibo (obrigatório):
                                    </label>
                                    <input
                                        type="text"
                                        name="nr_rec_evt"
                                        placeholder="Número do recibo do evento"
                                        value={s3500FormData.nr_rec_evt}
                                        onChange={handleS3500FormChange}
                                        required
                                        style={{ 
                                            width: '100%',
                                            padding: '10px', 
                                            borderRadius: '4px', 
                                            border: '1px solid #ddd',
                                            fontSize: '14px',
                                            boxSizing: 'border-box'
                                        }}
                                    />
                                </div>

                                <div style={{ marginTop: '15px' }}>
                                    <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>
                                        ⚖️ Número do Processo Trabalhista:
                                    </label>
                                    <input
                                        type="text"
                                        name="nr_proc_trab"
                                        placeholder="Número do processo"
                                        value={s3500FormData.nr_proc_trab}
                                        onChange={handleS3500FormChange}
                                        style={{ 
                                            width: '100%',
                                            padding: '10px', 
                                            borderRadius: '4px', 
                                            border: '1px solid #ddd',
                                            fontSize: '14px',
                                            boxSizing: 'border-box'
                                        }}
                                    />
                                </div>

                                {lastRecibo && (
                                    <div style={{ 
                                        marginTop: '15px', 
                                        padding: '12px', 
                                        backgroundColor: '#e8f5e9', 
                                        borderRadius: '6px',
                                        border: '1px solid #c8e6c9'
                                    }}>
                                        <strong>✅ Último registro encontrado:</strong><br/>
                                        Recibo: {lastRecibo.nrRecArqBase}<br/>
                                        Trabalhador: {lastRecibo.formData?.ideTrab?.nmTrab || 'N/A'}
                                    </div>
                                )}
                            </div>
                            <div className="repos-modal-footer">
                                <button
                                    type="button"
                                    onClick={() => setShowS3500Modal(false)}
                                    className="gradient-button"
                                    style={{ background: 'linear-gradient(135deg, #666 0%, #444 100%)' }}
                                >
                                    Cancelar
                                </button>
                                <button
                                    type="submit"
                                    className="gradient-button"
                                    style={{ background: 'linear-gradient(135deg, #FF5722 0%, #E64A19 100%)' }}
                                    disabled={actionLoading === 's3500-submit'}
                                >
                                    {actionLoading === 's3500-submit' ? '⏳ Gerando...' : '🗑️ Gerar XML S-3500'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
};

export default ReposWebServiceS2500;
