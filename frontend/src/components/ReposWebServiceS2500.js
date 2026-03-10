import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import AssinanteSelector from './AssinanteSelector';
import './ReposWebService.css';

// Função para formatar CPF
const formatCPF = (cpf) => {
    if (!cpf) return '-';
    const cleaned = cpf.replace(/\D/g, '');
    if (cleaned.length !== 11) return cpf;
    return `${cleaned.slice(0, 3)}.${cleaned.slice(3, 6)}.${cleaned.slice(6, 9)}-${cleaned.slice(9)}`;
};

// Função para formatar CNPJ ou CPF (detecta automaticamente pelo tamanho)
const formatCNPJ = (value) => {
    if (!value) return '-';
    const cleaned = value.replace(/\D/g, '');
    if (cleaned.length === 11) return formatCPF(cleaned);
    if (cleaned.length !== 14) return value;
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
        'rascunho': 'G',
        'draft': 'G',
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
    const [processos, setProcessos] = useState([]);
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
    const [selectedProcesso, setSelectedProcesso] = useState(null);
    
    // Modal de Assinatura
    const [showSignModal, setShowSignModal] = useState(false);
    const [signProcessoId, setSignProcessoId] = useState(null);
    
    // Modal de Envio
    const [showSendModal, setShowSendModal] = useState(false);
    const [sendProcessoId, setSendProcessoId] = useState(null);
    const [sendAmbiente, setSendAmbiente] = useState('homologacao');
    
    const [actionLoading, setActionLoading] = useState(null);
    
    // Auto-refresh
    const refreshInterval = useRef(null);
    
    // Modal Gerar XML S-2500
    const [showGenerateModal, setShowGenerateModal] = useState(false);
    const [generateCpf, setGenerateCpf] = useState('');
    const [generateLoading, setGenerateLoading] = useState(false);
    const [showGenerateCpfDropdown, setShowGenerateCpfDropdown] = useState(false);
    const [availableWorkers, setAvailableWorkers] = useState([]);
    const [allProcessosForGenerate, setAllProcessosForGenerate] = useState([]);
    const [selectedWorkerProcesses, setSelectedWorkerProcesses] = useState([]);
    const [assinanteData, setAssinanteData] = useState(null);
    
    // Modal S-3500 Exclusão
    const [showS3500Modal, setShowS3500Modal] = useState(false);
    const [s3500FormData, setS3500FormData] = useState({
        nr_rec_evt: '',
        nr_proc_trab: '',
        cpf_trab: ''
    });
    const [lastRecibo, setLastRecibo] = useState(null);
    const [s3500AssinanteData, setS3500AssinanteData] = useState(null);
    
    // Painel de Debug de Ocorrências
    const [showDebugPanel, setShowDebugPanel] = useState(false);
    const [debugOcorrencia, setDebugOcorrencia] = useState(null);
    
    // Scheduler S-2500
    const [schedulerStatus, setSchedulerStatus] = useState(null);
    const [loadingScheduler, setLoadingScheduler] = useState(false);
    const [showSchedulerLogsModal, setShowSchedulerLogsModal] = useState(false);
    const [schedulerLogs, setSchedulerLogs] = useState([]);
    const [loadingLogs, setLoadingLogs] = useState(false);
    
    // Log Técnico S-2500
    const [showLogTecnicoModal, setShowLogTecnicoModal] = useState(false);
    const [logTecnico, setLogTecnico] = useState([]);
    const [loadingLogTecnico, setLoadingLogTecnico] = useState(false);

    // Carregar lista de CPFs disponíveis
    const loadAvailableCpfs = useCallback(async () => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/s2500/processos', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const allProcessos = response.data.processos || response.data || [];
            const cpfs = [...new Set(allProcessos
                .map(d => d.cpfTrab)
                .filter(Boolean)
            )];
            setAvailableCpfs(cpfs);
        } catch (err) {
            console.error('Erro ao carregar CPFs:', err);
        }
    }, []);

    const loadProcessos = useCallback(async (cpfFilter = null) => {
        setLoading(true);
        setError('');
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/s2500/processos', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const allProcessos = response.data.processos || response.data || [];
            
            let filteredProcessos = allProcessos.filter(d => 
                d.status !== 'rascunho' && d.status !== 'draft'
            );
            
            const cpfToFilter = cpfFilter !== null ? cpfFilter : filterCpf;
            if (cpfToFilter) {
                const cpfClean = cpfToFilter.replace(/\D/g, '');
                filteredProcessos = filteredProcessos.filter(d => {
                    const processoCpf = d.cpfTrab || '';
                    return processoCpf.includes(cpfClean);
                });
            }
            
            setProcessos(filteredProcessos);
        } catch (err) {
            console.error('Erro ao carregar processos:', err);
            setError('Erro ao carregar registros: ' + (err.response?.data?.detail || err.message));
        } finally {
            setLoading(false);
        }
    }, [filterCpf]);

    // Auto-refresh a cada 5 segundos (igual S-2501)
    useEffect(() => {
        loadProcessos();
        loadAvailableCpfs();
        loadSchedulerStatus();
        
        refreshInterval.current = setInterval(() => {
            loadProcessos();
        }, 5000);
        
        // Atualizar status do scheduler a cada 30 segundos
        const schedulerInterval = setInterval(loadSchedulerStatus, 30000);
        
        return () => {
            if (refreshInterval.current) {
                clearInterval(refreshInterval.current);
            }
            clearInterval(schedulerInterval);
        };
    }, [loadProcessos, loadAvailableCpfs]);
    
    // Carregar status do scheduler S-2500
    const loadSchedulerStatus = async () => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/esocial/s2500/scheduler/status', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setSchedulerStatus(response.data);
        } catch (err) {
            console.error('Erro ao carregar status do scheduler S-2500:', err);
            setSchedulerStatus({ status: 'stopped', mensagem: 'Erro ao conectar' });
        }
    };
    
    // Carregar logs do scheduler S-2500
    const loadSchedulerLogs = async () => {
        setLoadingLogs(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/esocial/s2500/scheduler/logs', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setSchedulerLogs(response.data.execucoes || []);
            setShowSchedulerLogsModal(true);
        } catch (err) {
            console.error('Erro ao carregar logs do scheduler S-2500:', err);
            alert('Erro ao carregar logs do scheduler');
        } finally {
            setLoadingLogs(false);
        }
    };
    
    // Carregar log técnico do scheduler S-2500
    const loadLogTecnico = async () => {
        setLoadingLogTecnico(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/esocial/s2500/scheduler/log-tecnico?linhas=500', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setLogTecnico(response.data.linhas || []);
            setShowLogTecnicoModal(true);
        } catch (err) {
            console.error('Erro ao carregar log técnico:', err);
            alert('Erro ao carregar log técnico');
        } finally {
            setLoadingLogTecnico(false);
        }
    };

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
    const handleViewXml = (proc) => {
        const xml = reconstructXml(proc.xmlContent);
        setXmlContent(xml || 'XML não disponível');
        setSelectedProcesso(proc);
        setShowXmlModal(true);
    };

    // Baixar XML
    const handleDownloadXml = (proc) => {
        const xml = reconstructXml(proc.xmlContent);
        if (!xml) {
            alert('XML não disponível');
            return;
        }
        
        const cpf = proc.cpfTrab || 'unknown';
        const processo = (proc.nrProcTrab || 'processo').replace(/\//g, '-');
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

    // Visualizar Retorno S-5501
    const handleViewRetorno = (proc) => {
        const s5501_xml = proc.s5501_xml;
        if (!s5501_xml) {
            alert('⚠️ Retorno S-5501 não disponível.\n\nClique no botão "Consultar" para baixar do eSocial.');
            return;
        }
        setXmlContent(s5501_xml);
        setSelectedProcesso(proc);
        setShowXmlModal(true);
    };

    // Baixar Retorno S-5501
    const handleDownloadRetorno = (proc) => {
        const s5501_xml = proc.s5501_xml;
        if (!s5501_xml) {
            alert('⚠️ Retorno S-5501 não disponível.\n\nClique no botão "Consultar" para baixar do eSocial.');
            return;
        }
        
        const cpf = proc.cpfTrab || 'unknown';
        const processo = (proc.nrProcTrab || 'processo').replace(/\//g, '-');
        const filename = `S5501_${cpf}_${processo}_RETORNO.xml`;
        
        const blob = new Blob([s5501_xml], { type: 'application/xml' });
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
    const handleSignXml = (processoId) => {
        setSignProcessoId(processoId);
        setShowSignModal(true);
    };
    
    // Executar assinatura
    const handleSignSubmit = async () => {
        setShowSignModal(false);
        setActionLoading(signProcessoId);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.post(
                `http://localhost:8001/api/s2500/sign/${signProcessoId}`,
                {},
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            alert(`✅ XML assinado com sucesso!\n\nArquivo: ${response.data.xml_assinado_path || 'Salvo'}`);
            loadProcessos();
        } catch (err) {
            console.error('❌ ERRO AO ASSINAR XML S-2500:');
            console.error('Erro completo:', err);
            console.error('Response:', err.response);
            console.error('Response data:', err.response?.data);
            console.error('Response detail:', err.response?.data?.detail);
            console.error('Error message:', err.message);
            
            // Formatar mensagem de erro corretamente
            let errorMessage = 'Erro desconhecido';
            if (err.response?.data?.detail) {
                if (typeof err.response.data.detail === 'object') {
                    errorMessage = JSON.stringify(err.response.data.detail, null, 2);
                } else {
                    errorMessage = err.response.data.detail;
                }
            } else if (err.response?.data?.message) {
                errorMessage = err.response.data.message;
            } else if (err.message) {
                errorMessage = err.message;
            }
            
            alert('❌ Erro ao assinar XML:\n\n' + errorMessage);
        } finally {
            setActionLoading(null);
            setSignProcessoId(null);
        }
    };

    // Abrir modal de envio
    const handleSendXml = (processoId) => {
        setSendProcessoId(processoId);
        setSendAmbiente('homologacao');
        setShowSendModal(true);
    };

    // Executar envio
    const handleSendSubmit = async () => {
        setShowSendModal(false);
        setActionLoading(sendProcessoId);
        
        // Buscar dados do processo antes de enviar
        let processoData = null;
        try {
            const token = localStorage.getItem('access_token');
            const processoResponse = await axios.get('http://localhost:8001/api/s2500/processos', {
                headers: { Authorization: `Bearer ${token}` }
            });
            const allProcessos = processoResponse.data.processos || processoResponse.data || [];
            processoData = allProcessos.find(d => (d._id || d.id) === sendProcessoId);
        } catch (err) {
            console.error('Erro ao buscar processo:', err);
        }
        
        try {
            const token = localStorage.getItem('access_token');
            const formData = new FormData();
            formData.append('ambiente', sendAmbiente);
            
            const response = await axios.post(
                `http://localhost:8001/api/s2500/send/${sendProcessoId}`,
                formData,
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            await loadProcessos();
            
            // Verificar se S-5501 foi baixado automaticamente
            const s5501Info = response.data.s5501_automatico;
            let mensagemS5501 = '';
            
            // Função auxiliar para redirecionar para S-2501 (SEMPRE após envio)
            const redirectToS2501 = () => {
                if (!processoData) return;
                const companyId = processoData.company_id || 'default';
                const cpfTrab = processoData.cpfTrab?.replace(/\D/g, '') || '';
                const nrProcTrab = processoData.nrProcTrab?.replace(/\D/g, '') || '';
                
                const s2501JaPreenchido = sessionStorage.getItem(`s2501_preenchido_${cpfTrab}_${nrProcTrab}`);
                
                if (s2501JaPreenchido) {
                    console.log('🔄 Redirecionando para S-2501 (aba WebService) com:', { companyId, cpfTrab, processoId: sendProcessoId });
                    window.location.href = `/s2501/company/${companyId}/employee/${cpfTrab}/from-s2500/${sendProcessoId}?tab=webservice`;
                } else {
                    sessionStorage.setItem(`s2501_preenchido_${cpfTrab}_${nrProcTrab}`, 'true');
                    console.log('🔄 Redirecionando para S-2501 (aba Empregador) com:', { companyId, cpfTrab, processoId: sendProcessoId });
                    window.location.href = `/s2501/company/${companyId}/employee/${cpfTrab}/from-s2500/${sendProcessoId}?tab=empregador`;
                }
            };

            // VERIFICAR REJEIÇÃO — mostrar alerta mas SEMPRE redirecionar para S-2501
            if (s5501Info?.rejeitado) {
                let ocorrenciasTexto = '';
                if (s5501Info?.ocorrencias && Array.isArray(s5501Info.ocorrencias)) {
                    ocorrenciasTexto = s5501Info.ocorrencias.map(oc => {
                        if (typeof oc === 'object') {
                            return `• Tipo ${oc.tipo || '?'} - Código ${oc.codigo || '?'}: ${oc.descricao || 'Sem descrição'}`;
                        }
                        return `• ${oc}`;
                    }).join('\n');
                }
                
                alert(`❌ Evento REJEITADO pelo eSocial!\n\nProtocolo: ${response.data.protocolo || 'N/A'}\n\nMotivo(s):\n${ocorrenciasTexto || s5501Info?.mensagem || 'Verifique o portal eSocial'}\n\n🔄 Redirecionando para S-2501...\n⚠️ Na tela do S-2501, ao tentar enviar, o sistema verificará o status do S-2500.`);
                
                await loadProcessos();
                redirectToS2501();
                return;
            }
            
            if (s5501Info?.baixado) {
                mensagemS5501 = '\n\n✅ Retorno S-5501 baixado automaticamente!\n📋 Use os botões na coluna XML para visualizar.';
            } else if (s5501Info?.mensagem) {
                mensagemS5501 = `\n\n⏳ ${s5501Info.mensagem}`;
            }
            
            // Mostrar sucesso
            alert(`✅ XML enviado para eSocial!\n\nProtocolo: ${response.data.protocolo || 'N/A'}\nData/Hora: ${response.data.dh_recepcao || 'N/A'}\nStatus: ${response.data.descricao || 'Processando'}${mensagemS5501}\n\n🔄 Redirecionando para S-2501...`);
            
            // SEMPRE redirecionar para S-2501 após envio
            redirectToS2501();
        } catch (err) {
            console.error('❌ ERRO AO ENVIAR XML S-2500:');
            console.error('Erro completo:', err);
            console.error('Response:', err.response);
            console.error('Response data:', err.response?.data);
            console.error('Response detail:', err.response?.data?.detail);
            console.error('Error message:', err.message);
            
            // Formatar mensagem de erro corretamente
            let errorMessage = 'Erro desconhecido';
            if (err.response?.data?.detail) {
                const detail = err.response.data.detail;
                if (typeof detail === 'object' && detail.ocorrencias) {
                    const ocorrList = detail.ocorrencias;
                    if (Array.isArray(ocorrList) && ocorrList.length > 0) {
                        const formattedOcorr = ocorrList.map(oc => {
                            if (typeof oc === 'object') {
                                return `• Tipo ${oc.tipo || '?'} - Código ${oc.codigo || '?'}: ${oc.descricao || 'Sem descrição'}`;
                            }
                            return `• ${oc}`;
                        }).join('\n');
                        errorMessage = `${detail.message || 'Erro ao enviar'}\n\nOcorrências SERPRO:\n${formattedOcorr}`;
                    } else {
                        errorMessage = detail.message || JSON.stringify(detail, null, 2);
                    }
                } else if (typeof detail === 'object') {
                    errorMessage = JSON.stringify(detail, null, 2);
                } else {
                    errorMessage = detail;
                }
            } else if (err.response?.data?.message) {
                errorMessage = err.response.data.message;
            } else if (err.message) {
                errorMessage = err.message;
            }
            
            alert('❌ Erro ao enviar XML:\n\n' + errorMessage + '\n\n🔄 Redirecionando para S-2501...');
            
            // MESMO com erro, redirecionar para S-2501
            if (processoData) {
                const companyId = processoData.company_id || 'default';
                const cpfTrab = processoData.cpfTrab?.replace(/\D/g, '') || '';
                const nrProcTrab = processoData.nrProcTrab?.replace(/\D/g, '') || '';
                const s2501JaPreenchido = sessionStorage.getItem(`s2501_preenchido_${cpfTrab}_${nrProcTrab}`);
                if (s2501JaPreenchido) {
                    window.location.href = `/s2501/company/${companyId}/employee/${cpfTrab}/from-s2500/${sendProcessoId}?tab=webservice`;
                } else {
                    sessionStorage.setItem(`s2501_preenchido_${cpfTrab}_${nrProcTrab}`, 'true');
                    window.location.href = `/s2501/company/${companyId}/employee/${cpfTrab}/from-s2500/${sendProcessoId}?tab=empregador`;
                }
            }
        } finally {
            setActionLoading(null);
            setSendProcessoId(null);
        }
    };

    // Consultar status e baixar S-5501 automaticamente (igual S-2501)
    const handleConsultar = async (processoId) => {
        setActionLoading(processoId);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.post(
                `http://localhost:8001/api/s2500/baixar-retorno/${processoId}`,
                {},
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            const data = response.data;
            
            const formatOcorrencias = (ocorr) => {
                if (!ocorr || ocorr.length === 0) return '';
                
                // Se for array de objetos (do backend Python)
                if (Array.isArray(ocorr)) {
                    return ocorr.map(oc => {
                        if (typeof oc === 'object') {
                            // Formato: "• Tipo 2 - Código 411: Descrição do erro"
                            const tipo = oc.tipo || '?';
                            const codigo = oc.codigo || '?';
                            const descricao = oc.descricao || 'Sem descrição';
                            return `• Tipo ${tipo} - Código ${codigo}: ${descricao}`;
                        }
                        return oc; // String simples
                    }).join('\n\n');
                }
                
                // Se for string simples
                return ocorr;
            };
            
            // Evento processado com sucesso
            if (data.success === true && response.status === 200) {
                const recibo = data.detalhes?.recibo || data.recibos?.[0] || 'N/A';
                const dtProcessamento = data.detalhes?.dhProcessamento || new Date().toLocaleString();
                const avisos = formatOcorrencias(data.avisos);
                
                const mensagemSucesso = `✅ Evento PROCESSADO pelo eSocial!\n\nRecibo: ${recibo}\nData: ${dtProcessamento}${avisos ? '\n\n⚠️ Avisos:\n' + avisos : ''}\n\n🔄 Deseja prosseguir para o S-2501 (Tributos)?`;
                
                // Buscar dados do processo para redirecionar
                const processoAtual = processos.find(d => (d._id || d.id) === processoId);
                
                if (processoAtual && window.confirm(mensagemSucesso)) {
                    const companyId = processoAtual.company_id || 'default';
                    const cpfTrab = (processoAtual.cpfTrab || '').replace(/\D/g, '');
                    const nrProcTrab = (processoAtual.nrProcTrab || '').replace(/\D/g, '');
                    
                    const s2501JaPreenchido = sessionStorage.getItem(`s2501_preenchido_${cpfTrab}_${nrProcTrab}`);
                    
                    if (s2501JaPreenchido) {
                        // Já preencheu S-2501 antes — ir direto para aba WebService
                        console.log('🔄 Status PS na consulta! Redirecionando para S-2501 (aba WebService)');
                        window.location.href = `/s2501/company/${companyId}/employee/${cpfTrab}/from-s2500/${processoId}?tab=webservice`;
                    } else {
                        // Primeira vez — ir para aba Empregador (preencher S-2501)
                        sessionStorage.setItem(`s2501_preenchido_${cpfTrab}_${nrProcTrab}`, 'true');
                        console.log('🔄 Status PS na consulta! Redirecionando para S-2501 (aba Empregador)');
                        window.location.href = `/s2501/company/${companyId}/employee/${cpfTrab}/from-s2500/${processoId}?tab=empregador`;
                    }
                    return;
                } else if (!processoAtual) {
                    // Sem dados do processo, apenas alert simples
                    alert(`✅ Evento PROCESSADO pelo eSocial!\n\nRecibo: ${recibo}\nData: ${dtProcessamento}${avisos ? '\n\n⚠️ Avisos:\n' + avisos : ''}`);
                }
                // Se clicou "Cancelar" no confirm, continua sem redirecionar
            }
            // Evento em processamento (verificar primeiro pelo flag, depois pelo status HTTP)
            else if (data.processando === true || response.status === 201) {
                const avisos = formatOcorrencias(data.avisos);
                alert(`⏳ Evento ainda em processamento no eSocial.\n\n${data.message || 'Tente novamente em alguns minutos.'}${avisos ? '\n\n⚠️ Avisos:\n' + avisos : ''}`);
            }
            // Evento rejeitado
            else if (data.success === false && data.rejeitado === true) {
                const ocorrencias = formatOcorrencias(data.ocorrencias);
                alert(`❌ Evento REJEITADO pelo eSocial!\n\nMotivo(s):\n${ocorrencias || 'Verifique o portal eSocial'}`);
            }
            // Outros cenários
            else {
                alert(`ℹ️ ${data.message || 'Consulta realizada com sucesso.'}`);
            }
            
            loadProcessos();
        } catch (err) {
            console.error('❌ ERRO AO CONSULTAR STATUS S-2500:');
            console.error('Erro completo:', err);
            console.error('Response:', err.response);
            console.error('Response data:', err.response?.data);
            console.error('Response detail:', err.response?.data?.detail);
            console.error('Error message:', err.message);
            
            // Formatar mensagem de erro corretamente
            let errorMessage = 'Erro desconhecido';
            if (err.response?.data?.detail) {
                if (typeof err.response.data.detail === 'object') {
                    errorMessage = JSON.stringify(err.response.data.detail, null, 2);
                } else {
                    errorMessage = err.response.data.detail;
                }
            } else if (err.response?.data?.message) {
                errorMessage = err.response.data.message;
            } else if (err.message) {
                errorMessage = err.message;
            }
            
            alert('❌ Erro ao baixar retorno:\n\n' + errorMessage);
        } finally {
            setActionLoading(null);
        }
    };

    // Paginação
    const totalPages = Math.ceil(processos.length / itemsPerPage);
    const indexOfLastItem = currentPage * itemsPerPage;
    const indexOfFirstItem = indexOfLastItem - itemsPerPage;
    const currentItems = processos.slice(indexOfFirstItem, indexOfLastItem);

    // Extrair dados do processo (igual formato S-2501)
    const extractProcessoInfo = (proc) => {
        const status = proc.status || 'draft';
        const recibo = proc.nrRecArqBase || proc.recibo || '-';
        
        // NÃO limpar ocorrências se o evento foi enviado (sent/processed/rejected)
        // Só limpar se for rascunho/generated (ainda não enviado)
        const shouldClearOcorrencias = 
            (status === 'draft' || status === 'generated') && recibo === '-';
        
        return {
            id: proc.id || proc._id,
            cnpj: proc.cnpj || '-',
            cpfTrab: proc.cpfTrab || '-',
            nmTrab: proc.nmTrab || '-',
            nrProcTrab: proc.nrProcTrab || '-',
            status: status,
            recibo: recibo,
            dtEnvio: proc.dtEnvio || proc.sent_at || proc.createdAt,
            dtRecep: proc.dtRecep || proc.dh_recepcao || proc.updatedAt,
            ocorrencias: shouldClearOcorrencias ? '-' : (proc.ocorrencias || '-'),
            hasXml: !!(proc.xmlContent),
            hasS5501: !!(proc.s5501_xml),
            protocolo: proc.protocolo || null
        };
    };

    // Filtro CPF handlers
    const handleCpfFilterChange = (e) => {
        setFilterCpf(e.target.value);
    };

    const handleFilter = () => {
        loadProcessos();
    };

    const handleClearFilter = () => {
        setFilterCpf('');
        loadProcessos('');
    };

    // ========================================
    // DEBUG DE OCORRÊNCIAS
    // ========================================
    const handleOcorrenciaClick = (proc, info) => {
        // Parsear ocorrências para detalhamento
        const ocorrencias = info.ocorrencias || '-';
        const parsed = parseOcorrencias(ocorrencias, proc, info);
        setDebugOcorrencia(parsed);
        setShowDebugPanel(true);
    };

    const parseOcorrencias = (ocorrencias, proc, info) => {
        // Estrutura do retorno do eSocial
        const result = {
            raw: ocorrencias,
            processo: proc,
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
            // Tentar parsear como JSON first (DB pode guardar como JSON string)
            let parsed = null;
            try {
                parsed = JSON.parse(ocorrencias);
            } catch (e) { /* not JSON */ }
            
            if (Array.isArray(parsed)) {
                // Era JSON array — parsear cada item
                parsed.forEach(oc => {
                    const item = parseOcorrenciaItem(
                        typeof oc === 'object' 
                            ? `Tipo ${oc.tipo || '?'} - Codigo ${oc.codigo || '?'}: ${oc.descricao || ''}` 
                            : oc
                    );
                    if (item.tipo === 'erro') result.errors.push(item);
                    else if (item.tipo === 'aviso') result.warnings.push(item);
                    else result.infos.push(item);
                });
            } else {
                // String — dividir por linhas "Tipo X - Codigo Y:" para extrair múltiplos itens
                const tipoCodigoRegex = /Tipo\s*\d+\s*-\s*Codigo\s*\d+/gi;
                const matches = ocorrencias.match(tipoCodigoRegex);
                
                if (matches && matches.length > 1) {
                    // Múltiplos erros — dividir por padrão "Tipo X - Codigo Y:"
                    const parts = ocorrencias.split(/(Tipo\s*\d+\s*-\s*Codigo\s*\d+:\s*)/gi).filter(p => p.trim());
                    
                    for (let i = 0; i < parts.length; i++) {
                        // Recombinar prefix + content: "Tipo 1 - Codigo 401:" + " texto..."
                        if (parts[i].match(/^Tipo\s*\d+\s*-\s*Codigo\s*\d+/i)) {
                            const fullItem = parts[i] + (parts[i + 1] || '');
                            i++; // skip content part
                            const item = parseOcorrenciaItem(fullItem.trim());
                            if (item.tipo === 'erro') result.errors.push(item);
                            else if (item.tipo === 'aviso') result.warnings.push(item);
                            else result.infos.push(item);
                        }
                    }
                } else {
                    // Uma única ocorrência ou formato desconhecido
                    const item = parseOcorrenciaItem(ocorrencias);
                    if (ocorrencias.toLowerCase().includes('erro') || ocorrencias.toLowerCase().includes('rejeit')) {
                        result.errors.push(item);
                    } else if (ocorrencias.toLowerCase().includes('aviso') || ocorrencias.toLowerCase().includes('atenção')) {
                        result.warnings.push(item);
                    } else {
                        result.infos.push(item);
                    }
                }
            }
        }

        return result;
    };

    const parseOcorrenciaItem = (oc) => {
        const ocString = typeof oc === 'string' ? oc : JSON.stringify(oc);
        
        // Catálogo de códigos de erro conhecidos do eSocial
        const catalogoErros = {
            '2': { desc: 'Campo não pode ser preenchido', solucao: 'Um campo do XML está preenchido com valor inválido ou não deveria estar presente. Verifique os campos condicionais do evento.' },
            '17': { desc: 'Atributo ou elemento não declarado no schema', solucao: 'O XML contém um campo com nome incorreto que não existe no XSD. Regenere o XML.' },
            '130': { desc: 'Empregador não cadastrado para o período', solucao: 'É necessário enviar o evento S-1000 (Informações do Empregador) antes de enviar S-2500. Verifique se a procuração eletrônica no e-CAC cobre "Eventos de Tabela" (grupo 1) para este CNPJ, e envie o S-1000 primeiro.' },
            '170': { desc: 'Contrato já existe na base nacional', solucao: 'O contrato informado já existe no eSocial. Verifique se indContr deveria ser "S" (contrato existente) ao invés de "N".' },
            '201': { desc: 'Registro já existe na base', solucao: 'Verifique se o evento já foi enviado anteriormente. Use retificação se necessário.' },
            '202': { desc: 'Dados obrigatórios não preenchidos', solucao: 'Revise o XML e preencha todos os campos obrigatórios marcados.' },
            '301': { desc: 'CPF inválido ou não encontrado', solucao: 'Verifique se o CPF está correto e se o trabalhador está cadastrado no eSocial.' },
            '302': { desc: 'CNPJ inválido', solucao: 'Verifique se o CNPJ do empregador está correto.' },
            '401': { desc: 'Conteúdo do evento inválido', solucao: 'O XML possui erros de validação. Verifique as ocorrências detalhadas abaixo. Erro comum: empregador não cadastrado (envie S-1000 primeiro) ou campos obrigatórios ausentes.' },
            '402': { desc: 'Schema do evento inválido', solucao: 'O XML contém campos vazios ou com formato inválido. Verifique se os períodos com base de cálculo vazia foram removidos e gere o XML novamente.' },
            '411': { desc: 'Assinante inválido / Procuração não autorizada', solucao: 'O certificado digital usado não possui procuração eletrônica no e-CAC para enviar este tipo de evento neste CNPJ. Acesse o e-CAC e configure a procuração para cobrir os grupos de eventos necessários (Tabela, Não Periódicos).' },
            '501': { desc: 'Categoria do trabalhador incompatível', solucao: 'Verifique se o código de categoria está correto para o tipo de contrato.' },
            '553': { desc: 'Grupo não deveria existir neste contexto', solucao: 'Um grupo XML (ex: infoCompl) está presente mas não deveria. Verifique as condições de grupo do XSD (indContr, tpContr).' },
            '555': { desc: 'ID do evento do lote não confere', solucao: 'O Id do evento no lote deve ser idêntico ao Id do evtProcTrab. Regenere o XML.' },
            '601': { desc: 'Período de apuração inconsistente', solucao: 'Os períodos informados devem ser válidos e consecutivos.' },
            '609': { desc: 'Código inválido no Id do evento ou grupo', solucao: 'O Id do evento deve seguir formato: ID{tpInsc}{nrInsc(14)}{YYYYMMDDHHMMSS}{seq(5)}. Grupo deve ser 2 para S-2500.' },
            '632': { desc: 'Grupo duplicado com mesma chave de identificação', solucao: 'O XML contém elementos com a mesma chave (ex: infoCRContrib com mesmo tpCR). Remova as duplicatas.' },
            '701': { desc: 'Certificado digital inválido ou expirado', solucao: 'Renove ou importe um certificado digital válido.' },
            '801': { desc: 'Ambiente incorreto', solucao: 'Verifique se está enviando para o ambiente correto (produção/homologação).' },
            '1774': { desc: 'Campo obrigatório não informado', solucao: 'Um campo obrigatório do XSD está ausente. Verifique matrícula, dtInicio, codCateg conforme as regras do tpContr/indContr.' },
            '1964': { desc: 'Pré-requisito de evento não atendido', solucao: 'O tpContr informado requer um evento anterior (ex: tpContr=3 requer S-2299 com mesmo processo). Verifique a sequência de eventos.' },
            '5501': { desc: 'Retorno S-5501 (Tributos) baixado com sucesso', solucao: 'O evento totalizador S-5501 foi processado e baixado automaticamente. Nenhuma ação necessária.' },
            '999': { desc: 'Processado com sucesso', solucao: 'O evento foi processado com sucesso pelo eSocial. Nenhuma ação necessária.' },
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
    const handleOpenGenerateModal = async () => {
        setGenerateCpf('');
        setAvailableWorkers([]);
        setAllProcessosForGenerate([]);
        setSelectedWorkerProcesses([]);
        setShowGenerateModal(true);
        
        // Carregar trabalhadores com processos
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/s2500/processos', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const allProcessos = response.data.processos || response.data || [];
            setAllProcessosForGenerate(allProcessos);
            
            // Agrupar por CPF e pegar o nome do trabalhador
            const workersMap = new Map();
            allProcessos.forEach(p => {
                const cpf = p.cpfTrab;
                const nome = p.nmTrab || 'Trabalhador';
                if (cpf && !workersMap.has(cpf)) {
                    workersMap.set(cpf, { cpf, nome });
                }
            });
            
            const workers = Array.from(workersMap.values());
            setAvailableWorkers(workers);
            
            // Auto-selecionar se houver apenas 1 trabalhador
            if (workers.length === 1) {
                const cpfFormatted = formatCPF(workers[0].cpf);
                setGenerateCpf(cpfFormatted);
                handleSelectWorker(workers[0].cpf, allProcessos);
            }
        } catch (err) {
            console.error('Erro ao carregar trabalhadores:', err);
        }
    };
    
    // Filtrar processos ao selecionar um trabalhador
    const handleSelectWorker = (cpf, processosData = null) => {
        const processosToUse = processosData || allProcessosForGenerate;
        const cpfClean = cpf.replace(/\D/g, '');
        
        const workerProcessos = processosToUse.filter(d => {
            const processoCpf = (d.cpfTrab || '').replace(/\D/g, '');
            return processoCpf === cpfClean;
        });
        
        setSelectedWorkerProcesses(workerProcessos);
    };

    const handleGenerateXml = async () => {
        console.log('🔵 INICIANDO GERAÇÃO DE XML S-2500...');
        console.log('CPF selecionado:', generateCpf);
        console.log('Assinante data:', assinanteData);
        
        if (!generateCpf) {
            alert('⚠️ Por favor, selecione um CPF para gerar o XML.');
            return;
        }

        // Validar seleção do assinante
        if (!assinanteData) {
            alert('⚠️ Por favor, selecione quem assinará o evento (Titular ou Procuração).');
            return;
        }

        setGenerateLoading(true);
        try {
            const token = localStorage.getItem('access_token');
            const cpfClean = generateCpf.replace(/\D/g, '');

            console.log('1️⃣ Buscando processos do CPF:', cpfClean);
            
            // Buscar processos do CPF
            const response = await axios.get('http://localhost:8001/api/s2500/processos', {
                headers: { Authorization: `Bearer ${token}` }
            });

            const allProcessos = response.data.processos || response.data || [];
            console.log('2️⃣ Total de processos encontrados:', allProcessos.length);
            
            const proc = allProcessos.find(d => {
                const processoCpf = d.cpfTrab || '';
                return processoCpf.replace(/\\D/g, '') === cpfClean;
            });

            if (!proc) {
                console.error('❌ Nenhum processo encontrado para CPF:', cpfClean);
                alert('❌ Nenhum processo encontrado para este CPF.\\n\\nCrie um novo evento S-2500 primeiro.');
                return;
            }

            console.log('3️⃣ Processo encontrado:', proc._id || proc.id);
            console.log('Processo data:', proc);

            // Gerar XML via endpoint com dados do assinante
            // Se for procuração, incluir ideResp no request — o backend salva na tabela
            const requestData = {
                ideTransmissor: {
                    tpInsc: assinanteData.tpInsc,
                    nrInsc: assinanteData.nrInsc
                }
            };

            if (assinanteData.tipo === 'procuracao') {
                console.log('📝 Procuração detectada - incluindo ideResp no request...');
                requestData.ideResp = {
                    tpInsc: assinanteData.tpInsc,
                    nrInsc: assinanteData.nrInsc
                };
            } else {
                console.log('ℹ️ Titular do certificado - ideResp não necessário');
            }
            
            console.log('4️⃣ Enviando requisição para gerar XML...');
            console.log('URL:', `http://localhost:8001/api/s2500/generate/${proc._id || proc.id}`);
            console.log('Request body:', requestData);
            
            const generateResponse = await axios.post(
                `http://localhost:8001/api/s2500/generate/${proc._id || proc.id}`,
                requestData,
                { headers: { Authorization: `Bearer ${token}` } }
            );

            console.log('5️⃣ Resposta da geração:', generateResponse.data);

            if (generateResponse.data) {
                const data = generateResponse.data;
                const nmTrab = proc.nmTrab || '';
                const nrProcTrab = proc.nrProcTrab || '';
                
                console.log('✅ XML gerado com sucesso!');
                
                // Recarregar processos primeiro
                await loadProcessos();
                
                // Fechar modal
                setShowGenerateModal(false);
                
                // Mostrar mensagem de sucesso (sem perguntar sobre S-2501)
                alert(
                    `✅ XML S-2500 gerado com sucesso!\n\n` +
                    `Evento ID: ${data.evento_id || 'N/A'}\n` +
                    `Trabalhador: ${nmTrab || cpfClean}\n` +
                    `Processo: ${nrProcTrab || 'N/A'}\n\n` +
                    `Agora você pode assinar e enviar o XML.`
                );
            }
        } catch (err) {
            console.error('❌ ERRO AO GERAR XML S-2500:');
            console.error('Erro completo:', err);
            console.error('Response:', err.response);
            console.error('Response data:', err.response?.data);
            console.error('Response detail:', err.response?.data?.detail);
            console.error('Error message:', err.message);
            
            // Tratar bloqueio por XML idêntico (409 - sem alterações)
            if ((err.response?.status === 409 || err.response?.status === 400) && err.response?.data?.detail?.erro) {
                const detail = err.response.data.detail;
                let mensagemErro = `⚠️ ${detail.mensagem || detail.erro}\n\n`;
                if (detail.resumo) {
                    mensagemErro += `${detail.resumo}\n`;
                }
                if (detail.avisos && detail.avisos.length > 0) {
                    mensagemErro += `\n📋 Detalhes:\n`;
                    detail.avisos.forEach(a => { mensagemErro += `• ${a}\n`; });
                }
                if (detail.diferencas && detail.diferencas.length > 0) {
                    mensagemErro += `\n📝 Alterações detectadas (${detail.diferencas.length}):\n`;
                    detail.diferencas.slice(0, 8).forEach(d => { mensagemErro += `• ${d}\n`; });
                }
                if (detail.dica) {
                    mensagemErro += `\n💡 ${detail.dica}`;
                } else {
                    mensagemErro += `\n💡 Para regenerar, altere pelo menos um campo nos dados do evento.`;
                }
                alert(mensagemErro);
            } else {
                // Formatar mensagem de erro genérica
                let errorMessage = 'Erro desconhecido';
                if (err.response?.data?.detail) {
                    if (typeof err.response.data.detail === 'object') {
                        errorMessage = JSON.stringify(err.response.data.detail, null, 2);
                    } else {
                        errorMessage = err.response.data.detail;
                    }
                } else if (err.response?.data?.message) {
                    errorMessage = err.response.data.message;
                } else if (err.message) {
                    errorMessage = err.message;
                }
                
                alert('❌ Erro ao gerar XML:\n\n' + errorMessage);
            }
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
            
            const response = await axios.get('http://localhost:8001/api/s2500/processos', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const allProcessos = response.data.processos || response.data || [];
            
            // Filtrar por CPF e status enviado com recibo
            const registrosComRecibo = allProcessos.filter(d => {
                const processoCpf = d.cpfTrab || '';
                return processoCpf.includes(cpf) && 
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
                nr_proc_trab: ultimoRegistro.nrProcTrab || ''
            }));
            
            alert(`✅ Último recibo encontrado!\n\nRecibo: ${ultimoRegistro.nrRecArqBase}\nProcesso: ${ultimoRegistro.nrProcTrab || 'N/A'}`);
            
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

            // Enviar dados do assinante para resolver empregador correto
            if (s3500AssinanteData) {
                formDataToSend.append('assinante_tipo', s3500AssinanteData.tipo);
                formDataToSend.append('assinante_tpInsc', s3500AssinanteData.tpInsc);
                formDataToSend.append('assinante_nrInsc', s3500AssinanteData.nrInsc);
            }

            const response = await axios.post('http://localhost:8001/api/esocial/s3500/generate', formDataToSend, {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            alert(`✅ XML S-3500 (Exclusão) gerado com sucesso!\n\nEvento ID: ${response.data.evento_id || 'N/A'}\nRecibo excluído: ${s3500FormData.nr_rec_evt}\nProcesso: ${s3500FormData.nr_proc_trab}`);
            setShowS3500Modal(false);
            loadProcessos();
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

            {/* Painel Status do Robô S-2500 */}
            {schedulerStatus && (
                <div style={{
                    marginBottom: '20px',
                    padding: '12px 15px',
                    backgroundColor: schedulerStatus.rodando ? '#e8f5e9' : '#fff3e0',
                    border: `2px solid ${schedulerStatus.rodando ? '#4caf50' : '#ff9800'}`,
                    borderRadius: '8px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '15px',
                    fontSize: '13px'
                }}>
                    <div style={{ fontSize: '24px' }}>
                        {schedulerStatus.rodando ? '🤖' : '⚠️'}
                    </div>
                    <div style={{ flex: 1 }}>
                        <div style={{ fontWeight: 'bold', marginBottom: '4px', color: schedulerStatus.rodando ? '#2e7d32' : '#f57c00' }}>
                            {schedulerStatus.rodando ? '✅ Robô Automático Ativo' : '⚠️ Robô Automático Inativo'}
                        </div>
                        {schedulerStatus.rodando ? (
                            <div style={{ color: '#555' }}>
                                Próxima verificação: <strong>{schedulerStatus.proxima_execucao}</strong> ({schedulerStatus.intervalo})
                            </div>
                        ) : (
                            <div style={{ color: '#666' }}>
                                {schedulerStatus.mensagem}
                            </div>
                        )}
                    </div>
                    <button 
                        onClick={loadSchedulerStatus}
                        className="gradient-button"
                        style={{ 
                            fontSize: '12px',
                            padding: '6px 12px',
                            minWidth: '80px'
                        }}
                        disabled={loadingScheduler}
                    >
                        {loadingScheduler ? '⏳' : '🔄'} Atualizar
                    </button>
                    <button 
                        onClick={loadSchedulerLogs}
                        className="gradient-button"
                        style={{ 
                            fontSize: '12px',
                            padding: '6px 12px',
                            background: 'linear-gradient(135deg, #673AB7 0%, #512DA8 100%)',
                            minWidth: '100px'
                        }}
                        disabled={loadingLogs}
                    >
                        {loadingLogs ? '⏳' : '📋'} Ver Logs
                    </button>
                </div>
            )}
            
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
                                                loadProcessos(cpf);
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
                    📊 Total: <strong>{processos.length}</strong> registros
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
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '40px' }}>ID</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '110px' }}>CNPJ / CPF</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '110px' }}>CPF</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '140px' }}>Processo</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '100px' }}>Recibo</th>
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
                            currentItems.map((proc) => {
                                const info = extractProcessoInfo(proc);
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
                                                onClick={() => handleOcorrenciaClick(proc, info)}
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
                                                        onClick={() => handleViewXml(proc)}
                                                        className="gradient-button"
                                                        style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)' }}
                                                        title="Visualizar XML"
                                                        disabled={isLoading}
                                                    >
                                                        👁️
                                                    </button>
                                                    <button 
                                                        onClick={() => handleDownloadXml(proc)}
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
                                                    {(info.status === 'sent' || info.status === 'processed' || info.status === 'rejected') && info.protocolo && (
                                                        <>
                                                            {!info.hasS5501 && (
                                                                <button 
                                                                    onClick={() => handleConsultar(info.id)}
                                                                    className="gradient-button"
                                                                    style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #00BCD4 0%, #0097A7 100%)' }}
                                                                    title="Baixar retorno S-5501 do eSocial"
                                                                    disabled={isLoading}
                                                                >
                                                                    {isLoading ? '⏳' : '🔄'}
                                                                </button>
                                                            )}
                                                            {info.hasS5501 && (
                                                                <>
                                                                    <button 
                                                                        onClick={() => handleViewRetorno(proc)}
                                                                        className="gradient-button"
                                                                        style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #673AB7 0%, #512DA8 100%)' }}
                                                                        title="Visualizar Retorno S-5501"
                                                                        disabled={isLoading}
                                                                    >
                                                                        📋
                                                                    </button>
                                                                    <button 
                                                                        onClick={() => handleDownloadRetorno(proc)}
                                                                        className="gradient-button"
                                                                        style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #009688 0%, #00796B 100%)' }}
                                                                        title="Download Retorno S-5501"
                                                                        disabled={isLoading}
                                                                    >
                                                                        📥
                                                                    </button>
                                                                </>
                                                            )}
                                                        </>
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
            {processos.length > 0 && (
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
                        Mostrando {Math.min((currentPage - 1) * itemsPerPage + 1, processos.length)} até {Math.min(currentPage * itemsPerPage, processos.length)} de {processos.length} registros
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
                                    XML S-2500 - {selectedProcesso?.nmTrab || 'Visualização'}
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
                                onClick={() => handleDownloadXml(selectedProcesso)}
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
                                onClick={() => { setShowSignModal(false); setSignProcessoId(null); }}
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
                                onClick={() => { setShowSendModal(false); setSendProcessoId(null); }}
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
                    <div className="repos-modal wide xml-modal">
                        <div className="repos-modal-header">
                            <div className="repos-modal-header-left">
                                <div className="repos-modal-icon">📄</div>
                                <h2 className="repos-modal-title">Gerar XML S-2500</h2>
                            </div>
                            <button className="repos-modal-close" onClick={() => setShowGenerateModal(false)}>✖</button>
                        </div>
                        <div className="repos-modal-body">
                            {/* Seletor de Assinante */}
                            <AssinanteSelector 
                                onChange={setAssinanteData}
                                value={assinanteData}
                            />
                            
                            <p className="repos-modal-description">
                                {availableWorkers.length === 0 ? (
                                    '⏳ Carregando trabalhadores...'
                                ) : availableWorkers.length === 1 ? (
                                    `✅ 1 trabalhador encontrado com rascunho S-2500`
                                ) : (
                                    `📋 ${availableWorkers.length} trabalhadores encontrados com rascunho S-2500. Selecione um abaixo.`
                                )}
                            </p>
                            {availableWorkers.length > 0 && (
                                <div style={{ marginTop: '20px' }}>
                                    <label style={{ display: 'block', marginBottom: '12px', fontWeight: 'bold', fontSize: '15px' }}>👤 Trabalhador:</label>
                                    
                                    {/* Lista de trabalhadores - sempre visível */}
                                    <div style={{
                                        maxHeight: '280px',
                                        overflowY: 'auto',
                                        border: '1px solid #ddd',
                                        borderRadius: '8px',
                                        backgroundColor: '#f9f9f9'
                                    }}>
                                        {availableWorkers.map((worker, idx) => {
                                            const isSelected = generateCpf === formatCPF(worker.cpf);
                                            return (
                                                <div
                                                    key={idx}
                                                    onClick={() => {
                                                        setGenerateCpf(formatCPF(worker.cpf));
                                                        handleSelectWorker(worker.cpf);
                                                    }}
                                                    style={{
                                                        padding: '16px 20px',
                                                        cursor: 'pointer',
                                                        borderBottom: idx < availableWorkers.length - 1 ? '1px solid #e0e0e0' : 'none',
                                                        backgroundColor: isSelected ? '#e3f2fd' : 'white',
                                                        borderLeft: isSelected ? '4px solid #2196F3' : '4px solid transparent',
                                                        transition: 'all 0.2s ease',
                                                        display: 'flex',
                                                        alignItems: 'center',
                                                        gap: '12px'
                                                    }}
                                                    onMouseEnter={(e) => {
                                                        if (!isSelected) e.currentTarget.style.backgroundColor = '#f5f5f5';
                                                    }}
                                                    onMouseLeave={(e) => {
                                                        if (!isSelected) e.currentTarget.style.backgroundColor = 'white';
                                                    }}
                                                >
                                                    <div style={{
                                                        width: '32px',
                                                        height: '32px',
                                                        borderRadius: '50%',
                                                        backgroundColor: isSelected ? '#2196F3' : '#e0e0e0',
                                                        display: 'flex',
                                                        alignItems: 'center',
                                                        justifyContent: 'center',
                                                        fontSize: '16px',
                                                        flexShrink: 0
                                                    }}>
                                                        {isSelected ? '✓' : '👤'}
                                                    </div>
                                                    <div style={{ flex: 1, minWidth: 0 }}>
                                                        <div style={{ 
                                                            fontWeight: isSelected ? '600' : '500', 
                                                            fontSize: '15px',
                                                            color: '#333',
                                                            marginBottom: '4px',
                                                            overflow: 'hidden',
                                                            textOverflow: 'ellipsis',
                                                            whiteSpace: 'nowrap'
                                                        }}>
                                                            {worker.nome}
                                                        </div>
                                                        <div style={{ 
                                                            fontSize: '13px', 
                                                            color: '#666',
                                                            fontFamily: 'monospace'
                                                        }}>
                                                            CPF: {formatCPF(worker.cpf)}
                                                        </div>
                                                    </div>
                                                    {isSelected && (
                                                        <div style={{
                                                            fontSize: '12px',
                                                            color: '#2196F3',
                                                            fontWeight: '600',
                                                            flexShrink: 0
                                                        }}>
                                                            SELECIONADO
                                                        </div>
                                                    )}
                                                </div>
                                            );
                                        })}
                                    </div>
                                </div>
                            )}
                            
                            {/* Processos vinculados ao CPF selecionado */}
                            {generateCpf && selectedWorkerProcesses.length > 0 && (
                                <div style={{ marginTop: '24px' }}>
                                    <label style={{ display: 'block', marginBottom: '12px', fontWeight: 'bold', fontSize: '15px' }}>
                                        📋 Processos Vinculados ({selectedWorkerProcesses.length})
                                    </label>
                                    <div style={{
                                        maxHeight: '200px',
                                        overflowY: 'auto',
                                        border: '1px solid #ddd',
                                        borderRadius: '8px',
                                        backgroundColor: '#f9f9f9'
                                    }}>
                                        {selectedWorkerProcesses.map((proc, idx) => {
                                            const nrProcTrab = proc.nrProcTrab || 'N/A';
                                            const origem = proc.origem;
                                            const dtSentenca = proc.dtSentenca;
                                            const status = proc.status || 'draft';
                                            const createdAt = proc.createdAt;
                                            
                                            const origemLabel = origem === '1' ? 'Trabalhista' : origem === '2' ? 'Civil' : origem === '3' ? 'Ambas' : origem || 'N/A';
                                            
                                            return (
                                                <div
                                                    key={idx}
                                                    style={{
                                                        padding: '14px 16px',
                                                        borderBottom: idx < selectedWorkerProcesses.length - 1 ? '1px solid #e0e0e0' : 'none',
                                                        backgroundColor: 'white'
                                                    }}
                                                >
                                                    <div style={{ display: 'flex', alignItems: 'start', gap: '10px' }}>
                                                        <div style={{
                                                            fontSize: '18px',
                                                            flexShrink: 0,
                                                            marginTop: '2px'
                                                        }}>
                                                            ⚖️
                                                        </div>
                                                        <div style={{ flex: 1, minWidth: 0 }}>
                                                            <div style={{ 
                                                                fontWeight: '600', 
                                                                fontSize: '14px',
                                                                color: '#333',
                                                                marginBottom: '6px',
                                                                fontFamily: 'monospace'
                                                            }}>
                                                                {nrProcTrab}
                                                            </div>
                                                            <div style={{ 
                                                                fontSize: '12px', 
                                                                color: '#666',
                                                                display: 'flex',
                                                                gap: '16px',
                                                                flexWrap: 'wrap'
                                                            }}>
                                                                <span>
                                                                    <strong>Origem:</strong> {origemLabel}
                                                                </span>
                                                                {dtSentenca && (
                                                                    <span>
                                                                        <strong>Sentença:</strong> {formatDateTime(dtSentenca).split(' ')[0]}
                                                                    </span>
                                                                )}
                                                                {createdAt && (
                                                                    <span>
                                                                        <strong>Criado:</strong> {formatDateTime(createdAt)}
                                                                    </span>
                                                                )}
                                                            </div>
                                                        </div>
                                                        <div style={{
                                                            fontSize: '11px',
                                                            padding: '3px 8px',
                                                            borderRadius: '12px',
                                                            fontWeight: '600',
                                                            backgroundColor: 
                                                                status === 'draft' ? '#e3f2fd' :
                                                                status === 'generated' ? '#fff3cd' :
                                                                status === 'signed' ? '#d1ecf1' :
                                                                status === 'sent' ? '#d4edda' :
                                                                status === 'processed' ? '#d4edda' :
                                                                '#f8d7da',
                                                            color: 
                                                                status === 'draft' ? '#1976D2' :
                                                                status === 'generated' ? '#856404' :
                                                                status === 'signed' ? '#0c5460' :
                                                                status === 'sent' ? '#155724' :
                                                                status === 'processed' ? '#155724' :
                                                                '#721c24',
                                                            flexShrink: 0
                                                        }}>
                                                            {getStatusCode(status)}
                                                        </div>
                                                    </div>
                                                </div>
                                            );
                                        })}
                                    </div>
                                    <div style={{ 
                                        marginTop: '8px',
                                        fontSize: '12px',
                                        color: '#666',
                                        fontStyle: 'italic'
                                    }}>
                                        💡 O XML será gerado com todos os processos listados acima
                                    </div>
                                </div>
                            )}
                            
                            {availableWorkers.length === 0 && (
                                <div style={{ 
                                    marginTop: '20px',
                                    padding: '30px',
                                    textAlign: 'center',
                                    backgroundColor: '#fff3cd',
                                    border: '1px solid #ffc107',
                                    borderRadius: '8px'
                                }}>
                                    <div style={{ fontSize: '48px', marginBottom: '12px' }}>📭</div>
                                    <div style={{ fontSize: '16px', fontWeight: '600', color: '#856404', marginBottom: '8px' }}>
                                        Nenhum rascunho encontrado
                                    </div>
                                    <div style={{ fontSize: '14px', color: '#856404' }}>
                                        Crie um novo evento S-2500 no Wizard primeiro.
                                    </div>
                                </div>
                            )}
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


            {/* Modal Logs do Scheduler S-2500 */}
            {showSchedulerLogsModal && (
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
                        padding: '20px',
                        borderRadius: '8px',
                        width: '95%',
                        maxWidth: '1200px',
                        maxHeight: '90vh',
                        overflowY: 'auto',
                        boxShadow: '0 4px 20px rgba(0,0,0,0.2)'
                    }}>
                        <div style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            marginBottom: '15px',
                            borderBottom: '2px solid #673AB7',
                            paddingBottom: '10px'
                        }}>
                            <h3 style={{ 
                                margin: 0,
                                color: '#673AB7',
                                fontSize: '20px'
                            }}>
                                📋 Logs do Robô Automático S-2500
                            </h3>
                            <div style={{ display: 'flex', gap: '10px' }}>
                                <button
                                    onClick={loadLogTecnico}
                                    className="gradient-button"
                                    style={{ fontSize: '14px', padding: '6px 12px' }}
                                    disabled={loadingLogTecnico}
                                >
                                    {loadingLogTecnico ? '⏳' : '🔍'} Log Técnico
                                </button>
                                <button
                                    onClick={() => setShowSchedulerLogsModal(false)}
                                    className="gradient-button"
                                    style={{ fontSize: '14px', padding: '6px 12px' }}
                                >
                                    ✖️ Fechar
                                </button>
                            </div>
                        </div>

                        {schedulerLogs.length === 0 ? (
                            <div style={{ padding: '40px', textAlign: 'center', color: '#999' }}>
                                <div style={{ fontSize: '48px', marginBottom: '15px' }}>📭</div>
                                <p>Nenhuma execução registrada ainda</p>
                            </div>
                        ) : (
                            <div>
                                <p style={{ marginBottom: '20px', color: '#666', fontSize: '14px' }}>
                                    Exibindo as {schedulerLogs.length} execuções mais recentes do robô automático
                                </p>

                                {schedulerLogs.map((execucao, idx) => (
                                    <div key={idx} style={{
                                        marginBottom: '15px',
                                        padding: '15px',
                                        backgroundColor: idx === 0 ? '#F3E5F5' : '#fafafa',
                                        border: idx === 0 ? '2px solid #673AB7' : '1px solid #ddd',
                                        borderRadius: '8px'
                                    }}>
                                        <div style={{ 
                                            display: 'flex', 
                                            justifyContent: 'space-between', 
                                            alignItems: 'center',
                                            marginBottom: '10px'
                                        }}>
                                            <div style={{ fontWeight: 'bold', color: '#673AB7' }}>
                                                {idx === 0 && '🔥 '}Execução: {execucao.timestamp}
                                            </div>
                                            <div style={{ 
                                                fontSize: '12px', 
                                                padding: '4px 10px', 
                                                borderRadius: '12px',
                                                backgroundColor: execucao.total_pendentes === 0 ? '#4caf50' : '#ff9800',
                                                color: 'white',
                                                fontWeight: 'bold'
                                            }}>
                                                {execucao.total_pendentes} pendente(s)
                                            </div>
                                        </div>

                                        {execucao.processos && execucao.processos.length > 0 && (
                                            <div style={{ marginTop: '10px' }}>
                                                <table style={{ width: '100%', fontSize: '12px', borderCollapse: 'collapse' }}>
                                                    <thead>
                                                        <tr style={{ backgroundColor: '#eeeeee', textAlign: 'left' }}>
                                                            <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>ID</th>
                                                            <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>CPF</th>
                                                            <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>Processo</th>
                                                            <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>Status</th>
                                                            <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>Mensagem</th>
                                                        </tr>
                                                    </thead>
                                                    <tbody>
                                                        {execucao.processos.map((proc, procIdx) => (
                                                            <tr key={procIdx} style={{ 
                                                                backgroundColor: procIdx % 2 === 0 ? 'white' : '#f9f9f9' 
                                                            }}>
                                                                <td style={{ padding: '8px', borderBottom: '1px solid #eee' }}>{proc.id}</td>
                                                                <td style={{ padding: '8px', borderBottom: '1px solid #eee' }}>
                                                                    {proc.cpf}
                                                                </td>
                                                                <td style={{ padding: '8px', borderBottom: '1px solid #eee', fontSize: '11px' }}>
                                                                    {proc.processo}
                                                                </td>
                                                                <td style={{ padding: '8px', borderBottom: '1px solid #eee' }}>
                                                                    <span style={{
                                                                        padding: '3px 8px',
                                                                        borderRadius: '10px',
                                                                        fontSize: '11px',
                                                                        fontWeight: 'bold',
                                                                        backgroundColor: 
                                                                            proc.status === 'processed' ? '#4caf50' :
                                                                            proc.status === 'pending' ? '#ff9800' :
                                                                            proc.status === 'REJEITADO' ? '#f44336' :
                                                                            '#2196F3',
                                                                        color: 'white'
                                                                    }}>
                                                                        {proc.status === 'processed' ? '✅' : 
                                                                         proc.status === 'pending' ? '⏳' :
                                                                         proc.status === 'REJEITADO' ? '❌' :
                                                                         '🔄'} {proc.status}
                                                                    </span>
                                                                </td>
                                                                <td style={{ padding: '8px', borderBottom: '1px solid #eee', fontSize: '11px' }}>
                                                                    {proc.mensagem}
                                                                </td>
                                                            </tr>
                                                        ))}
                                                    </tbody>
                                                </table>
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>
                        )}

                        <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end', marginTop: '20px' }}>
                            <button
                                onClick={() => setShowSchedulerLogsModal(false)}
                                className="gradient-button"
                            >
                                ✖️ Fechar
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal Log Técnico */}
            {showLogTecnicoModal && (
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
                    zIndex: 1001
                }}>
                    <div style={{
                        backgroundColor: '#1e1e1e',
                        padding: '20px',
                        borderRadius: '8px',
                        width: '95%',
                        maxWidth: '1200px',
                        maxHeight: '90vh',
                        overflowY: 'auto',
                        boxShadow: '0 4px 20px rgba(0,0,0,0.3)',
                        fontFamily: 'Consolas, Monaco, monospace'
                    }}>
                        <div style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            marginBottom: '15px',
                            borderBottom: '2px solid #673AB7',
                            paddingBottom: '10px'
                        }}>
                            <h3 style={{ 
                                margin: 0,
                                color: '#fff',
                                fontSize: '18px'
                            }}>
                                🔍 Log Técnico do Scheduler S-2500
                            </h3>
                            <button
                                onClick={() => setShowLogTecnicoModal(false)}
                                className="gradient-button"
                                style={{ fontSize: '14px', padding: '6px 12px' }}
                            >
                                ✖️ Fechar
                            </button>
                        </div>

                        <div style={{
                            backgroundColor: '#0d1117',
                            padding: '15px',
                            borderRadius: '6px',
                            fontSize: '12px',
                            lineHeight: '1.6',
                            color: '#c9d1d9',
                            overflowX: 'auto'
                        }}>
                            {logTecnico.length === 0 ? (
                                <p style={{ color: '#8b949e', textAlign: 'center' }}>
                                    Nenhum log disponível
                                </p>
                            ) : (
                                logTecnico.map((linha, idx) => (
                                    <div key={idx} style={{
                                        marginBottom: '2px',
                                        color: 
                                            linha.includes('ERROR') || linha.includes('ERRO') ? '#ff6b6b' :
                                            linha.includes('WARNING') || linha.includes('AVISO') ? '#ffa500' :
                                            linha.includes('SUCCESS') || linha.includes('SUCESSO') ? '#51cf66' :
                                            linha.includes('INFO') ? '#58a6ff' :
                                            '#c9d1d9'
                                    }}>
                                        {linha}
                                    </div>
                                ))
                            )}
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

                                {/* Seletor de Assinante */}
                                <AssinanteSelector 
                                    onChange={setS3500AssinanteData}
                                    value={s3500AssinanteData}
                                />
                                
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
                                        Trabalhador: {lastRecibo.nmTrab || 'N/A'}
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
