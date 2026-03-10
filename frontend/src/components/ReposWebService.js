import React, { useState, useEffect } from 'react';
import axios from 'axios';
import '../App.css';
import logger from '../utils/logger';
import AssinanteSelector from './AssinanteSelector';
// AssinanteSelector removido do S-2501 — herda automaticamente do S-2500 (exceto S-3500 que precisa)

// Função para validar CPF
const validateCPF = (cpf) => {
    const cleaned = ('' + cpf).replace(/\D/g, '');
    
    if (cleaned.length !== 11) {
        return { valid: false, message: 'CPF deve ter 11 dígitos' };
    }
    
    // Eliminar CPFs inválidos conhecidos
    if (/^(\d)\1{10}$/.test(cleaned)) {
        return { valid: false, message: 'CPF inválido' };
    }
    
    // Validar primeiro dígito verificador
    let soma = 0;
    for (let i = 0; i < 9; i++) {
        soma += parseInt(cleaned.charAt(i)) * (10 - i);
    }
    let resto = 11 - (soma % 11);
    let digitoVerificador1 = resto === 10 || resto === 11 ? 0 : resto;
    
    if (digitoVerificador1 !== parseInt(cleaned.charAt(9))) {
        return { valid: false, message: 'CPF inválido' };
    }
    
    // Validar segundo dígito verificador
    soma = 0;
    for (let i = 0; i < 10; i++) {
        soma += parseInt(cleaned.charAt(i)) * (11 - i);
    }
    resto = 11 - (soma % 11);
    let digitoVerificador2 = resto === 10 || resto === 11 ? 0 : resto;
    
    if (digitoVerificador2 !== parseInt(cleaned.charAt(10))) {
        return { valid: false, message: 'CPF inválido' };
    }
    
    return { valid: true, message: '' };
};

// Função para validar CNPJ
const validateCNPJ = (cnpj) => {
    const cleaned = ('' + cnpj).replace(/\D/g, '');
    
    if (cleaned.length !== 14) {
        return { valid: false, message: 'CNPJ deve ter 14 dígitos' };
    }
    
    // Eliminar CNPJs inválidos conhecidos
    if (/^(\d)\1{13}$/.test(cleaned)) {
        return { valid: false, message: 'CNPJ inválido' };
    }
    
    // Validar primeiro dígito verificador
    let tamanho = cleaned.length - 2;
    let numeros = cleaned.substring(0, tamanho);
    const digitos = cleaned.substring(tamanho);
    let soma = 0;
    let pos = tamanho - 7;
    
    for (let i = tamanho; i >= 1; i--) {
        soma += numeros.charAt(tamanho - i) * pos--;
        if (pos < 2) pos = 9;
    }
    
    let resultado = soma % 11 < 2 ? 0 : 11 - (soma % 11);
    if (resultado !== parseInt(digitos.charAt(0))) {
        return { valid: false, message: 'CNPJ inválido' };
    }
    
    // Validar segundo dígito verificador
    tamanho = tamanho + 1;
    numeros = cleaned.substring(0, tamanho);
    soma = 0;
    pos = tamanho - 7;
    
    for (let i = tamanho; i >= 1; i--) {
        soma += numeros.charAt(tamanho - i) * pos--;
        if (pos < 2) pos = 9;
    }
    
    resultado = soma % 11 < 2 ? 0 : 11 - (soma % 11);
    if (resultado !== parseInt(digitos.charAt(1))) {
        return { valid: false, message: 'CNPJ inválido' };
    }
    
    return { valid: true, message: '' };
};

const ReposWebService = () => {
    const [records, setRecords] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [filterCpf, setFilterCpf] = useState('');
    const [showAddModal, setShowAddModal] = useState(false);
    const [editingId, setEditingId] = useState(null);
    const [showXmlModal, setShowXmlModal] = useState(false);
    const [showXmlPreview, setShowXmlPreview] = useState(false);
    const [xmlPreviewContent, setXmlPreviewContent] = useState('');
    const [showSignModal, setShowSignModal] = useState(false);
    const [signRecordId, setSignRecordId] = useState(null);
    // signPassword removido - senha agora está armazenada no certificado
    const [showSendModal, setShowSendModal] = useState(false);
    const [sendRecordId, setSendRecordId] = useState(null);
    // sendPassword removido - senha agora está armazenada no certificado
    const [sendAmbiente, setSendAmbiente] = useState('homologacao');
    const [showS5501Modal, setShowS5501Modal] = useState(false);
    const [s5501Data, setS5501Data] = useState(null);
    const [s5501Loading, setS5501Loading] = useState(false);
    const [showLogTecnicoModal, setShowLogTecnicoModal] = useState(false);
    const [logTecnico, setLogTecnico] = useState([]);
    const [loadingLogTecnico, setLoadingLogTecnico] = useState(false);
    const [xmlFormData, setXmlFormData] = useState({ cpfTrab: '', processo: '' });
    const [availableWorkers, setAvailableWorkers] = useState([]);
    const [availableProcesses, setAvailableProcesses] = useState([]);
    // assinanteDataS2501 removido — S-2501 herda assinante do S-2500 automaticamente
    const [showS3500Modal, setShowS3500Modal] = useState(false);
    const [s3500FormData, setS3500FormData] = useState({
        tp_evento: 'S-2501',
        nr_rec_evt: '',
        nr_proc_trab: '',
        cpf_trab: '',
        per_apur_pgto: '',
        ide_seq_proc: ''
    });
    const [s3500AssinanteData, setS3500AssinanteData] = useState(null);
    const [showS2555Modal, setShowS2555Modal] = useState(false);
    const [s2555FormData, setS2555FormData] = useState({
        cpf_trab: '',
        processo: '',
        per_apur_pgto: '',
        tp_insc: '1',
        nr_insc: '',
        tp_amb: '2'
    });
    const [s2555CpfOptions, setS2555CpfOptions] = useState([]);
    const [s2555ProcessoOptions, setS2555ProcessoOptions] = useState([]);
    const [s2555ShowCpfDropdown, setS2555ShowCpfDropdown] = useState(false);
    const [s2555CpfSearchTerm, setS2555CpfSearchTerm] = useState('');
    const [lastRecibo, setLastRecibo] = useState(null);
    const [workerSearchTerm, setWorkerSearchTerm] = useState('');
    const [s2501CpfSearchTerm, setS2501CpfSearchTerm] = useState('');
    const [showS2501CpfDropdown, setShowS2501CpfDropdown] = useState(false);
    const [currentPage, setCurrentPage] = useState(1);
    const [itemsPerPage] = useState(10);
    const [availableCpfs, setAvailableCpfs] = useState([]);
    const [showCpfDropdown, setShowCpfDropdown] = useState(false);
    const [schedulerStatus, setSchedulerStatus] = useState(null);
    const [loadingScheduler, setLoadingScheduler] = useState(false);
    const [showSchedulerLogsModal, setShowSchedulerLogsModal] = useState(false);
    const [schedulerLogs, setSchedulerLogs] = useState([]);
    const [loadingLogs, setLoadingLogs] = useState(false);
    const [cpfCnpjErrors, setCpfCnpjErrors] = useState({});
    // Painel de Debug de Ocorrências (igual S-2500)
    const [showDebugPanel, setShowDebugPanel] = useState(false);
    const [debugOcorrencia, setDebugOcorrencia] = useState(null);
    const [formData, setFormData] = useState({
        cnpjEmpr: '',
        cpfTrab: '',
        processo: '',
        tipo: 'E',
        nrorecibo: '',
        dtenvio: '',
        dtrecep: '',
        status: 'S',
        ocorr: ''
    });

    // Ref para manter o valor atual do filtro de CPF durante atualizações automáticas
    const filterCpfRef = React.useRef(filterCpf);
    
    // Atualizar ref quando filterCpf mudar
    React.useEffect(() => {
        filterCpfRef.current = filterCpf;
    }, [filterCpf]);

    useEffect(() => {
        loadRecords();
        loadAvailableCpfs();
        loadSchedulerStatus();
        // Atualizar status do scheduler a cada 30 segundos
        const schedulerInterval = setInterval(loadSchedulerStatus, 30000);
        // Atualizar lista de registros a cada 5 segundos, mantendo o filtro atual
        const recordsInterval = setInterval(() => {
            const currentFilter = filterCpfRef.current.replace(/\D/g, '');
            loadRecords(currentFilter);
        }, 5000);
        return () => {
            clearInterval(schedulerInterval);
            clearInterval(recordsInterval);
        };
    }, []);

    const loadAvailableCpfs = async () => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/repos-webservice/', {
                headers: { Authorization: `Bearer ${token}` }
            });
            const cpfs = [...new Set(response.data.map(r => r.cpfTrab).filter(cpf => cpf))];
            setAvailableCpfs(cpfs.sort());
        } catch (err) {
            console.error('Erro ao carregar CPFs:', err);
        }
    };

    const loadSchedulerStatus = async () => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/esocial/s5501/scheduler/status', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setSchedulerStatus(response.data);
        } catch (err) {
            console.error('Erro ao carregar status do scheduler:', err);
            setSchedulerStatus({ rodando: false, mensagem: 'Erro ao conectar' });
        }
    };

    const loadSchedulerLogs = async () => {
        setLoadingLogs(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/esocial/s5501/scheduler/logs', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setSchedulerLogs(response.data.execucoes || []);
            setShowSchedulerLogsModal(true);
        } catch (err) {
            console.error('Erro ao carregar logs do scheduler:', err);
            alert('Erro ao carregar logs do scheduler');
        } finally {
            setLoadingLogs(false);
        }
    };

    const loadLogTecnico = async () => {
        setLoadingLogTecnico(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/api/esocial/s5501/scheduler/log-tecnico?linhas=500', {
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

    const loadRecords = async (cpf = '') => {
        setLoading(true);
        setError('');
        setCurrentPage(1); // Reset para primeira página ao carregar
        try {
            const token = localStorage.getItem('access_token');
            const url = cpf 
                ? `http://localhost:8001/repos-webservice/${cpf}`
                : 'http://localhost:8001/repos-webservice/';
            const response = await axios.get(url, {
                headers: { Authorization: `Bearer ${token}` }
            });
            setRecords(Array.isArray(response.data) ? response.data : [response.data]);
        } catch (err) {
            setError('Erro ao carregar registros: ' + (err.response?.data?.detail || err.message));
            setRecords([]);
        } finally {
            setLoading(false);
        }
    };

    const handleFilter = () => {
        // Remover formatação antes de buscar
        const cpfDigits = filterCpf.replace(/\D/g, '');
        loadRecords(cpfDigits);
    };

    const handleClearFilter = () => {
        setFilterCpf('');
        loadRecords();
    };

    const handleCpfFilterChange = (e) => {
        let value = e.target.value;
        // Remover tudo que não é número
        const digits = value.replace(/\D/g, '');
        
        // Formatar CPF enquanto digita
        let formatted = digits;
        if (digits.length > 3 && digits.length <= 6) {
            formatted = `${digits.slice(0, 3)}.${digits.slice(3)}`;
        } else if (digits.length > 6 && digits.length <= 9) {
            formatted = `${digits.slice(0, 3)}.${digits.slice(3, 6)}.${digits.slice(6)}`;
        } else if (digits.length > 9) {
            formatted = `${digits.slice(0, 3)}.${digits.slice(3, 6)}.${digits.slice(6, 9)}-${digits.slice(9, 11)}`;
        }
        
        setFilterCpf(formatted);
        
        // Filtrar automaticamente ao digitar (após 500ms de pausa)
        if (window.cpfFilterTimeout) {
            clearTimeout(window.cpfFilterTimeout);
        }
        window.cpfFilterTimeout = setTimeout(() => {
            loadRecords(digits); // Enviar apenas dígitos para busca
        }, 500);
    };

    const formatCpfDisplay = (cpf) => {
        if (!cpf) return '';
        const digits = cpf.replace(/\D/g, '');
        if (digits.length === 11) {
            return digits.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
        }
        return cpf;
    };

    const formatCPF = (cpf) => {
        const cleaned = ('' + cpf).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,3})(\d{0,3})(\d{0,3})(\d{0,2})$/);
        if (!match) return cpf;
        return !match[2] ? match[1] :
            match[1] + '.' + match[2] + (match[3] ? '.' + match[3] : '') + (match[4] ? '-' + match[4] : '');
    };

    const formatCNPJ = (value) => {
        const numbers = value.replace(/\D/g, '');
        if (numbers.length <= 14) {
            return numbers
                .replace(/(\d{2})(\d)/, '$1.$2')
                .replace(/(\d{3})(\d)/, '$1.$2')
                .replace(/(\d{3})(\d)/, '$1/$2')
                .replace(/(\d{4})(\d{1,2})$/, '$1-$2');
        }
        return value;
    };

    const formatProcesso = (value) => {
        const numbers = value.replace(/\D/g, '');
        if (numbers.length <= 20) {
            return numbers
                .replace(/(\d{7})(\d)/, '$1-$2')
                .replace(/(\d{7}-\d{2})(\d)/, '$1.$2')
                .replace(/(\d{7}-\d{2}\.\d{4})(\d)/, '$1.$2')
                .replace(/(\d{7}-\d{2}\.\d{4}\.\d{1})(\d)/, '$1.$2')
                .replace(/(\d{7}-\d{2}\.\d{4}\.\d{1}\.\d{2})(\d)/, '$1.$2');
        }
        return value;
    };

    const formatPeriodo = (value) => {
        const numbers = value.replace(/\D/g, '');
        if (numbers.length <= 6) {
            return numbers.replace(/(\d{2})(\d)/, '$1/$2');
        }
        return value;
    };

    const unformatValue = (value) => {
        return value.replace(/\D/g, '');
    };

    const formatDateTime = (dateStr) => {
        if (!dateStr) return '';
        try {
            const dateObj = new Date(dateStr);
            if (isNaN(dateObj.getTime())) return '';
            const day = String(dateObj.getDate()).padStart(2, '0');
            const month = String(dateObj.getMonth() + 1).padStart(2, '0');
            const year = dateObj.getFullYear();
            const hours = String(dateObj.getHours()).padStart(2, '0');
            const minutes = String(dateObj.getMinutes()).padStart(2, '0');
            const seconds = String(dateObj.getSeconds()).padStart(2, '0');
            return `${day}/${month}/${year} ${hours}:${minutes}:${seconds}`;
        } catch (e) {
            return dateStr;
        }
    };

    const handleAdd = () => {
        setEditingId(null);
        setFormData({
            cnpjEmpr: '',
            cpfTrab: '',
            processo: '',
            tipo: 'E',
            nrorecibo: '',
            dtenvio: new Date().toISOString().slice(0, 16),
            dtrecep: '',
            status: 'S',
            ocorr: ''
        });
        setShowAddModal(true);
    };

    const handleEdit = (record) => {
        setEditingId(record.id);
        setFormData({
            cnpjEmpr: record.cnpjEmpr || '',
            cpfTrab: record.cpfTrab || '',
            processo: record.processo || '',
            tipo: record.tipo || 'E',
            nrorecibo: record.nrorecibo || '',
            dtenvio: record.dtenvio ? new Date(record.dtenvio).toISOString().slice(0, 16) : '',
            dtrecep: record.dtrecep ? new Date(record.dtrecep).toISOString().slice(0, 16) : '',
            status: record.status || 'S',
            ocorr: record.ocorr || ''
        });
        setShowAddModal(true);
    };

    const handleDelete = async (id) => {
        if (!window.confirm('Tem certeza que deseja excluir este registro?')) return;
        
        try {
            await axios.delete(`http://localhost:8001/repos-webservice/${id}`);
            loadRecords(filterCpf);
        } catch (err) {
            alert('Erro ao excluir: ' + (err.response?.data?.detail || err.message));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        
        // Verificar erros de CPF/CNPJ antes de enviar
        if (hasValidationErrors()) {
            const errorMessages = Object.entries(cpfCnpjErrors)
                .filter(([key, value]) => value !== '')
                .map(([key, value]) => value)
                .join('\n');
            
            alert(`⚠️ Existem erros de validação:\n\n${errorMessages}\n\nPor favor, corrija os campos destacados em vermelho.`);
            return;
        }
        
        try {
            const submitData = {
                ...formData,
                dtenvio: formData.dtenvio ? new Date(formData.dtenvio).toISOString() : null,
                dtrecep: formData.dtrecep ? new Date(formData.dtrecep).toISOString() : null
            };

            if (editingId) {
                await axios.put(`http://localhost:8001/repos-webservice/${editingId}`, submitData);
            } else {
                await axios.post('http://localhost:8001/repos-webservice/', submitData);
            }
            
            setShowAddModal(false);
            loadRecords(filterCpf);
        } catch (err) {
            alert('Erro ao salvar: ' + (err.response?.data?.detail || err.message));
        }
    };

    const handleInputChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
        
        // Validar CPF
        if (name === 'cpfTrab' && value.replace(/\D/g, '').length === 11) {
            const validation = validateCPF(value);
            setCpfCnpjErrors(prev => ({
                ...prev,
                cpfTrab: validation.valid ? '' : validation.message
            }));
        } else if (name === 'cpfTrab') {
            setCpfCnpjErrors(prev => ({ ...prev, cpfTrab: '' }));
        }
        
        // Validar CNPJ
        if (name === 'cnpjEmpr' && value.replace(/\D/g, '').length === 14) {
            const validation = validateCNPJ(value);
            setCpfCnpjErrors(prev => ({
                ...prev,
                cnpjEmpr: validation.valid ? '' : validation.message
            }));
        } else if (name === 'cnpjEmpr') {
            setCpfCnpjErrors(prev => ({ ...prev, cnpjEmpr: '' }));
        }
    };
    
    // Função para validar CPF/CNPJ ao sair do campo e impedir avanço se inválido
    const handleBlurValidation = (e) => {
        const { name, value } = e.target;
        
        if (name === 'cpfTrab' && value) {
            const cleaned = value.replace(/\D/g, '');
            if (cleaned.length === 11) {
                const validation = validateCPF(value);
                if (!validation.valid) {
                    setTimeout(() => e.target.focus(), 0);
                    return;
                }
            }
        }
        
        if (name === 'cnpjEmpr' && value) {
            const cleaned = value.replace(/\D/g, '');
            if (cleaned.length === 14) {
                const validation = validateCNPJ(value);
                if (!validation.valid) {
                    setTimeout(() => e.target.focus(), 0);
                    return;
                }
            }
        }
    };
    
    // Função para verificar se há erros de CPF/CNPJ
    const hasValidationErrors = () => {
        return Object.values(cpfCnpjErrors).some(error => error !== '');
    };

    // Funções para XML eSocial
    const handleGenerateXml = async () => {
        setXmlFormData({ cpfTrab: '', processo: '' });
        setWorkerSearchTerm('');
        setLoading(true);
        
        // Buscar trabalhadores e processos disponíveis ANTES de abrir o modal
        try {
            const token = localStorage.getItem('access_token');
            
            // Buscar trabalhadores
            const workersResponse = await axios.get('http://localhost:8001/api/workers', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setAvailableWorkers(workersResponse.data || []);
            
            // Buscar processos
            const processesResponse = await axios.get('http://localhost:8001/api/processes', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setAvailableProcesses(processesResponse.data || []);
            
            logger.log('✅ Dados carregados com sucesso!');
            logger.log('Trabalhadores:', workersResponse.data.length);
            logger.log('Processos:', processesResponse.data.length);
            
            // Abrir modal DEPOIS de carregar os dados
            setShowXmlModal(true);
        } catch (err) {
            console.error('❌ Erro detalhado:', err);
            console.error('Status:', err.response?.status);
            console.error('Dados do erro:', err.response?.data);
            
            let errorMessage = 'Erro ao carregar trabalhadores e processos.';
            if (err.response?.status === 401) {
                errorMessage = 'Sessão expirada. Por favor, faça login novamente.';
            } else if (err.response?.data?.detail) {
                errorMessage = `Erro: ${err.response.data.detail}`;
            } else if (err.message) {
                errorMessage = `Erro: ${err.message}`;
            }
            
            alert(errorMessage);
        } finally {
            setLoading(false);
        }
    };

    const handleS2501CpfSearch = (searchTerm) => {
        setS2501CpfSearchTerm(searchTerm);
    };

    const handleS2501SelectCpf = async (cpf) => {
        setS2501CpfSearchTerm(cpf);
        setShowS2501CpfDropdown(false);
        setXmlFormData(prev => ({ ...prev, cpfTrab: cpf, processo: '' }));
        
        // Buscar processos deste CPF usando o novo endpoint
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(`http://localhost:8001/api/processes/cpf/${cpf}`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            logger.log('✅ Processos encontrados para o CPF:', response.data);
            
            setAvailableProcesses(response.data);
            
            // Se houver apenas um processo, selecionar automaticamente
            if (response.data.length === 1) {
                setXmlFormData(prev => ({ 
                    ...prev, 
                    processo: response.data[0].nrProc 
                }));
            } else if (response.data.length === 0) {
                alert('⚠️ Nenhum processo encontrado para este CPF');
            }
        } catch (err) {
            console.error('❌ Erro ao carregar processos:', err);
            setAvailableProcesses([]);
            alert('Erro ao carregar processos.');
        }
    };

    const handleXmlFormChange = (e) => {
        const { name, value } = e.target;
        setXmlFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleXmlSubmit = async (e) => {
        e.preventDefault();
        
        // Assinante herdado do S-2500 — validação removida
        
        setLoading(true);
        
        try {
            const token = localStorage.getItem('access_token');
            
            logger.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
            logger.log('🚀 INICIANDO VALIDAÇÃO S-2500 PARA GERAÇÃO S-2501');
            logger.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
            
            // 🔍 VALIDAÇÃO CRÍTICA: Verificar status do S-2500 ANTES de gerar S-2501
            logger.log('🔍 Verificando status do S-2500...');
            const cpfLimpo = xmlFormData.cpfTrab.replace(/\D/g, '');
            
            logger.log('📋 Dados da requisição:');
            logger.log('  CPF (original):', xmlFormData.cpfTrab);
            logger.log('  CPF (limpo):', cpfLimpo);
            logger.log('  Processo:', xmlFormData.processo);
            
            // Buscar processos S-2500 deste CPF
            const s2500Response = await axios.get(`http://localhost:8001/api/s2500/processos?cpf=${cpfLimpo}`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            logger.log('📊 Resposta API S-2500:', {
                total: s2500Response.data.total,
                processos: s2500Response.data.processos?.length || 0
            });
            
            logger.log('📦 ESTRUTURA COMPLETA DA RESPOSTA:', JSON.stringify(s2500Response.data, null, 2));
            
            if (!s2500Response.data.processos || s2500Response.data.processos.length === 0) {
                logger.log('🔄 Nenhum S-2500 encontrado. Buscando employee_id para redirecionar...');
                
                try {
                    // Buscar employee_id pelo CPF usando search
                    const employeeResponse = await axios.get(`http://localhost:8001/api/employees?search=${cpfLimpo}`, {
                        headers: { Authorization: `Bearer ${token}` }
                    });
                    
                    if (!employeeResponse.data.items || employeeResponse.data.items.length === 0) {
                        throw new Error('Nenhum trabalhador encontrado com este CPF');
                    }
                    
                    const employee = employeeResponse.data.items[0];
                    const employeeId = employee.id;
                    const companyId = employee.company_id || 5; // Default company_id = 5
                    
                    logger.log(`✅ Employee encontrado: ID=${employeeId}, CompanyID=${companyId}`);
                    
                    const wizardUrl = `/s2500/company/${companyId}/employee/${employeeId}`;
                    
                    alert(
                        '⚠️ Nenhum S-2500 encontrado para este CPF.\n\n' +
                        `CPF: ${xmlFormData.cpfTrab}\n\n` +
                        'Envie o S-2500 primeiro antes de gerar o S-2501.\n\n' +
                        'Você será redirecionado para criar um novo S-2500.'
                    );
                    
                    setShowXmlModal(false);
                    setLoading(false);
                    
                    // Redirecionar para S-2500
                    window.location.href = wizardUrl;
                    return;
                } catch (employeeError) {
                    console.error('❌ Erro ao buscar employee:', employeeError);
                    alert('Erro ao buscar dados do trabalhador. Verifique se o CPF está cadastrado.');
                    setShowXmlModal(false);
                    setLoading(false);
                    return;
                }
            }
            
            // Limpar o processo (remover " (Tipo: X)" e TODA formatação)
            const processoComTipo = xmlFormData.processo.replace(/\s*\(Tipo:\s*\d+\)\s*$/i, '');
            const processoLimpo = processoComTipo.replace(/\D/g, ''); // Remove pontos, traços, etc.
            
            logger.log('');
            logger.log('🔍 DEBUG PROCESSO:');
            logger.log('  Original:', xmlFormData.processo);
            logger.log('  Sem tipo:', processoComTipo);
            logger.log('  Limpo:', processoLimpo);
            logger.log('  Tamanho:', processoLimpo.length);
            logger.log('');
            
            // Log COMPLETO do primeiro processo para debug
            if (s2500Response.data.processos.length > 0) {
                logger.log('');
                logger.log('🔍 ESTRUTURA COMPLETA DO PRIMEIRO PROCESSO:');
                logger.log(JSON.stringify(s2500Response.data.processos[0], null, 2));
                logger.log('');
            }
            
            // Log detalhado dos processos encontrados
            logger.log('🔍 Analisando processos S-2500:');
            s2500Response.data.processos.forEach((d, index) => {
                // Buscar em 3 lugares possíveis (ordem de prioridade)
                const nrProcTrabOriginal = d.nrProcTrab || 
                                          d.formData?.infoProcesso?.nrProcTrab || 
                                          d.formData?.ideProc?.nrProcTrab || 
                                          d.formData?.evtContProc?.nrProcTrab;
                const nrProcTrabLimpo = (nrProcTrabOriginal || '').replace(/\D/g, '');
                
                logger.log(`  [${index}] Processo ${d.id}:`);
                logger.log('    Original:', nrProcTrabOriginal);
                logger.log('    Limpo:', nrProcTrabLimpo);
                logger.log('    Match?', nrProcTrabLimpo === processoLimpo);
                logger.log('    STATUS:', d.status);
            });
            logger.log('');
            
            // Filtrar S-2500 deste Processo específico (comparar SEM formatação)
            const s2500Records = s2500Response.data.processos.filter(proc => {
                // Buscar em 3 lugares possíveis (mesma ordem)
                const nrProcTrab = proc.nrProcTrab || 
                                  proc.formData?.infoProcesso?.nrProcTrab || 
                                  proc.formData?.ideProc?.nrProcTrab || 
                                  proc.formData?.evtContProc?.nrProcTrab;
                const nrProcTrabLimpo = (nrProcTrab || '').replace(/\D/g, '');
                return nrProcTrabLimpo === processoLimpo;
            });
            
            logger.log('✅ S-2500 filtrados por processo:', s2500Records.length);
            logger.log('');
            
            if (s2500Records.length === 0) {
                logger.log('🔄 Nenhum S-2500 para este processo. Buscando employee_id para redirecionar...');
                
                try {
                    // Buscar employee_id pelo CPF usando search
                    const employeeResponse = await axios.get(`http://localhost:8001/api/employees?search=${cpfLimpo}`, {
                        headers: { Authorization: `Bearer ${token}` }
                    });
                    
                    if (!employeeResponse.data.items || employeeResponse.data.items.length === 0) {
                        throw new Error('Nenhum trabalhador encontrado com este CPF');
                    }
                    
                    const employee = employeeResponse.data.items[0];
                    const employeeId = employee.id;
                    const companyId = employee.company_id || 5; // Default company_id = 5
                    
                    logger.log(`✅ Employee encontrado: ID=${employeeId}, CompanyID=${companyId}`);
                    
                    const wizardUrl = `/s2500/company/${companyId}/employee/${employeeId}`;
                    
                    const mensagem = s2500Response.data.total > 0
                        ? `⚠️ S-2500 não encontrado para este Processo específico.\n\n` +
                          `CPF: ${xmlFormData.cpfTrab}\n` +
                          `Processo: ${processoLimpo}\n\n` +
                          `Foram encontrados ${s2500Response.data.total} S-2500(s) para este CPF, mas nenhum para este processo.\n\n` +
                          `Você será redirecionado para criar um novo S-2500.`
                        : `⚠️ Nenhum S-2500 encontrado para este CPF.\n\n` +
                          `CPF: ${xmlFormData.cpfTrab}\n\n` +
                          `Envie o S-2500 primeiro antes de gerar o S-2501.\n\n` +
                          `Você será redirecionado para criar um novo S-2500.`;
                    
                    alert(mensagem);
                    
                    setShowXmlModal(false);
                    setLoading(false);
                    
                    // Redirecionar para S-2500
                    window.location.href = wizardUrl;
                    return;
                } catch (employeeError) {
                    console.error('❌ Erro ao buscar employee:', employeeError);
                    alert('Erro ao buscar dados do trabalhador. Verifique se o CPF está cadastrado.');
                    setShowXmlModal(false);
                    setLoading(false);
                    return;
                }
            }
            
            // Pegar o registro mais recente
            const latestS2500 = s2500Records.sort((a, b) => 
                new Date(b.updatedAt || b.createdAt || 0) - new Date(a.updatedAt || a.createdAt || 0)
            )[0];
            
            logger.log('');
            logger.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
            logger.log('📋 S-2500 SELECIONADO (MAIS RECENTE):');
            logger.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
            logger.log('  ID:', latestS2500.id);
            logger.log('  CPF:', latestS2500.cpfTrab || latestS2500.formData?.ideTrab?.cpfTrab);
            logger.log('  Processo:', latestS2500.nrProcTrab || latestS2500.formData?.infoProcesso?.nrProcTrab);
            logger.log('  STATUS:', latestS2500.status);
            logger.log('  createdAt:', latestS2500.createdAt);
            logger.log('  updatedAt:', latestS2500.updatedAt);
            logger.log('');
            logger.log('📦 OBJETO COMPLETO:');
            logger.log(JSON.stringify(latestS2500, null, 2));
            logger.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
            logger.log('');
            
            // 🔍 VALIDAÇÃO POR STATUS - Verificar campo status do ReposWebService
            logger.log('🔍 DEBUG STATUS - Verificando campo status:');
            logger.log('  latestS2500.status:', latestS2500.status);
            logger.log('  typeof latestS2500.status:', typeof latestS2500.status);
            logger.log('  latestS2500.status === undefined?', latestS2500.status === undefined);
            logger.log('  latestS2500.status === null?', latestS2500.status === null);
            logger.log('  latestS2500.status === ""?', latestS2500.status === '');
            logger.log('');
            
            // Obter status do registro (campo status do processo)
            // Backend usa: sent, rejected, error, processed, signed, generated, draft
            const status = (latestS2500.status || '').toLowerCase();
            
            logger.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
            logger.log('🎯 VALIDAÇÃO DE STATUS:');
            logger.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
            logger.log('  Status original:', latestS2500.status);
            logger.log('  Status normalizado (lowercase):', status);
            logger.log('  Status bloqueados:', ['sent', 'rejected', 'error']);
            logger.log('');
            
            // ❌ STATUS QUE BLOQUEIAM GERAÇÃO DO S-2501:
            // NÃO É "PS" (Processado com Sucesso) E NÃO É "RS" (Retificado com Sucesso)
            // Mapeamento de status processo → eSocial:
            // processed = PS (Processado com Sucesso)
            // Outros status bloqueiam: sent, rejected, error, draft, generated, signed
            
            const statusPermitidos = ['processed']; // Apenas "processed" = PS ou RS no eSocial
            const isStatusValido = statusPermitidos.includes(status);
            
            logger.log('❓ Status válido para gerar S-2501?', isStatusValido);
            logger.log('  - Status === "processed" (PS/RS)?', status === 'processed');
            logger.log('  - includes() result:', statusPermitidos.includes(status));
            logger.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
            logger.log('');
            
            if (!isStatusValido) {
                logger.log('');
                logger.log('❌❌❌ STATUS DIFERENTE DE PS/RS! REDIRECIONANDO... ❌❌❌');
                logger.log('');
                
                const processoId = latestS2500.id || latestS2500._id;
                
                // Verificar se já preencheu o formulário S-2501 antes
                // Se sessionStorage tem flag, redireciona para aba WebService
                // Se não, redireciona para Step 8 do S-2500
                const s2501JaPreenchido = sessionStorage.getItem(`s2501_preenchido_${cpfLimpo}_${processoLimpo}`);
                
                // Construir URL de redirecionamento para ambos os cenários
                const companyId = latestS2500.companyId || latestS2500.company_id || 'default';
                const employeeId = latestS2500.employeeId || latestS2500.employee_id;
                const wizardUrl = `/s2500/company/${companyId}/employee/${employeeId}/draft/${processoId}#step8`;
                
                if (s2501JaPreenchido) {
                    logger.log('✅ S-2501 já foi preenchido anteriormente. Redirecionando para Step 8 do S-2500...');
                    
                    alert(
                        '⏳ S-2500 AINDA NÃO PROCESSADO COM SUCESSO\n\n' +
                        `Status atual: ${status.toUpperCase()}\n` +
                        'Status necessário: PS (Processado com Sucesso) ou RS (Retificado com Sucesso)\n\n' +
                        'O formulário S-2501 já foi preenchido anteriormente.\n' +
                        'Verifique/corrija o evento S-2500 e reenvie.\n\n' +
                        'Você será redirecionado para o Step 8 do S-2500.'
                    );
                    
                    setShowXmlModal(false);
                    setLoading(false);
                    
                    // REDIRECIONAR para Step 8 (antes faltava este redirect!)
                    window.location.href = wizardUrl;
                    return;
                }
                
                // Primeira vez: redirecionar para Step 8 do S-2500
                
                logger.log('🔍 DEBUG - Dados para redirecionamento:');
                logger.log('  companyId:', companyId);
                logger.log('  employeeId:', employeeId);
                logger.log('  processoId:', processoId);
                logger.log('  latestS2500.company_id:', latestS2500.company_id);
                logger.log('  latestS2500.employee_id:', latestS2500.employee_id);
                
                logger.log(`🔄 Redirecionando para ${wizardUrl} (S-2500 status: ${status})...`);
                
                let mensagemErro = '';
                
                if (status === 'sent') {
                    mensagemErro = 
                        '⏳ S-2500 AGUARDANDO RETORNO DO eSocial\n\n' +
                        'O S-2500 foi enviado mas ainda não foi processado.\n\n' +
                        'Status necessário: PS ou RS\n\n' +
                        'Aguarde o processamento e verifique o status no Step 8.\n\n' +
                        'Você será redirecionado para o Step 8 do S-2500.';
                } else if (status === 'rejected') {
                    mensagemErro = 
                        '❌ S-2500 REJEITADO PELO eSocial\n\n' +
                        'O S-2500 foi rejeitado e precisa ser corrigido.\n\n' +
                        'Você será redirecionado para o Step 8 para:\n' +
                        '1. Verificar as ocorrências\n' +
                        '2. Corrigir os dados\n' +
                        '3. Salvar e reenviar\n\n' +
                        'Após o reenvio bem-sucedido (status PS/RS),\n' +
                        'você será redirecionado automaticamente para gerar o S-2501.';
                } else {
                    mensagemErro = 
                        `⚠️ S-2500 NÃO ESTÁ COM STATUS PS OU RS\n\n` +
                        `Status atual: ${status.toUpperCase()}\n` +
                        `Status necessário: PS ou RS\n\n` +
                        'Você será redirecionado para o Step 8 do S-2500.\n\n' +
                        'Verifique o status, corrija se necessário, e reenvie.\n' +
                        'Após status PS/RS, volte para gerar o S-2501.';
                }
                
                alert(mensagemErro);
                
                setShowXmlModal(false);
                setLoading(false);
                
                // Redirecionar para S-2500
                window.location.href = wizardUrl;
                return;
            }
            
            logger.log('');
            logger.log('✅✅✅ STATUS PERMITIDO! PROSSEGUINDO COM GERAÇÃO S-2501... ✅✅✅');
            logger.log('');
            
            logger.log('✅ S-2500 validado com sucesso! Prosseguindo com geração do S-2501...');
            
            // ============================================================
            // HERANÇA AUTOMÁTICA: Assinante herdado do S-2500
            // Se S-2500 usou procuração → ideResp_tpInsc/nrInsc existem
            // Se S-2500 usou titular → ideResp é null, buscar certificado
            // ============================================================
            let tpInscS2501, nrInscS2501;
            
            if (latestS2500.ideResp_tpInsc && latestS2500.ideResp_nrInsc) {
                // Procuração Eletrônica — usar mesmos dados do S-2500
                tpInscS2501 = latestS2500.ideResp_tpInsc;
                nrInscS2501 = latestS2500.ideResp_nrInsc;
                logger.log('🔑 Assinante herdado do S-2500: PROCURAÇÃO ELETRÔNICA');
                logger.log(`   tpInsc=${tpInscS2501}, nrInsc=${nrInscS2501}`);
            } else {
                // Titular do Certificado — buscar certificado ativo
                logger.log('🔑 Assinante herdado do S-2500: TITULAR DO CERTIFICADO');
                try {
                    const certResp = await axios.get('http://localhost:8001/api/certificado/ativo', {
                        headers: { Authorization: `Bearer ${token}` }
                    });
                    if (certResp.data && certResp.data.cpf_titular) {
                        tpInscS2501 = '2'; // CPF
                        nrInscS2501 = certResp.data.cpf_titular.replace(/\D/g, '');
                        logger.log(`   tpInsc=${tpInscS2501}, nrInsc=${nrInscS2501} (${certResp.data.nome_titular})`);
                    } else {
                        alert('⚠️ Nenhum certificado ativo encontrado. Configure um certificado antes de gerar o S-2501.');
                        setLoading(false);
                        return;
                    }
                } catch (certError) {
                    console.error('❌ Erro ao buscar certificado:', certError);
                    alert('⚠️ Erro ao buscar certificado ativo. Verifique se há um certificado configurado.');
                    setLoading(false);
                    return;
                }
            }
            
            // Continuar com geração normal do S-2501
            const formDataToSend = new FormData();
            formDataToSend.append('cpf_trab', cpfLimpo);
            formDataToSend.append('processo', processoComTipo); // Usar processo COM formatação (sem "Tipo: X")
            formDataToSend.append('tpInsc', tpInscS2501);
            formDataToSend.append('nrInsc', nrInscS2501);

            const response = await axios.post('http://localhost:8001/api/esocial/s2501/generate', formDataToSend, {
                headers: { 
                    Authorization: `Bearer ${token}`
                }
            });
            
            // Montar mensagem de sucesso
            let mensagem = `✅ XML gerado com sucesso!\n\nArquivo: ${response.data.filename}\nTipo: ${response.data.tipo}\nEvento ID: ${response.data.evento_id}`;
            
            // Se for retificação, incluir informações de comparação
            if (response.data.comparacao) {
                const comp = response.data.comparacao;
                
                // Exibir aviso se não houver alterações
                if (!comp.tem_alteracoes && comp.aviso) {
                    const confirmar = window.confirm(
                        `⚠️ ${comp.aviso}\n\n` +
                        `${comp.resumo}\n\n` +
                        `O XML foi gerado, mas nenhuma alteração foi detectada em relação ao último envio.\n\n` +
                        `Deseja visualizar os detalhes mesmo assim?`
                    );
                    
                    if (!confirmar) {
                        setShowXmlModal(false);
                        loadRecords(filterCpf);
                        return;
                    }
                }
                
                mensagem += `\n\n📊 Informações da Retificação:`;
                mensagem += `\nÚltimo envio: ${comp.ultimo_envio}`;
                mensagem += `\n${comp.resumo}`;
                
                // Exibir diferenças se houver
                if (comp.diferencas && comp.diferencas.length > 0) {
                    mensagem += `\n\n📝 Alterações detectadas (${comp.diferencas.length}):`;
                    comp.diferencas.slice(0, 10).forEach(dif => {
                        mensagem += `\n• ${dif}`;
                    });
                    if (comp.diferencas.length > 10) {
                        mensagem += `\n... e mais ${comp.diferencas.length - 10} alteração(ões)`;
                    }
                }
                
                if (comp.detalhes) {
                    mensagem += `\n\n📈 Resumo:`;
                    if (comp.detalhes.periodos_count !== undefined) {
                        mensagem += `\n• Períodos: ${comp.detalhes.periodos_count}`;
                    }
                    if (comp.detalhes.irrf_count !== undefined) {
                        mensagem += `\n• IRRF: ${comp.detalhes.irrf_count}`;
                    }
                    if (comp.detalhes.total_diferencas !== undefined) {
                        mensagem += `\n• Total de diferenças: ${comp.detalhes.total_diferencas}`;
                    }
                }
            }
            
            alert(mensagem);
            
            // SEMPRE fechar modal e recarregar, independente do resultado
            setShowXmlModal(false);
            setLoading(false);
            
            // Recarregar lista após 500ms
            setTimeout(() => {
                loadRecords(filterCpf);
            }, 500);
            
        } catch (err) {
            // Tratar erro de falta de alterações (409=XML idêntico, 400=sem alterações nos dados)
            if ((err.response?.status === 409 || err.response?.status === 400) && err.response?.data?.detail?.erro) {
                const detail = err.response.data.detail;
                let mensagemErro = `⚠️ ${detail.mensagem || detail.erro}\n\n`;
                if (detail.resumo) mensagemErro += `${detail.resumo}\n`;
                
                if (detail.detalhes) {
                    mensagemErro += `\n📊 Dados atuais:`;
                    if (detail.detalhes.periodos_count !== undefined) {
                        mensagemErro += `\n• Períodos: ${detail.detalhes.periodos_count}`;
                    }
                    if (detail.detalhes.irrf_count !== undefined) {
                        mensagemErro += `\n• IRRF: ${detail.detalhes.irrf_count}`;
                    }
                }
                
                if (detail.ultimo_xml) {
                    mensagemErro += `\n\n🕒 Último XML gerado: ${detail.ultimo_xml}`;
                }
                
                mensagemErro += `\n\n💡 Para gerar retificação, faça alterações nos dados primeiro.`;
                
                alert(mensagemErro);
            } else {
                const errorMsg = err.response?.data?.detail || err.message;
                alert('❌ Erro ao gerar XML: ' + errorMsg);
            }
        } finally {
            setLoading(false);
        }
    };

    // Funções para S-3500 - Exclusão de Eventos
    const handleOpenS3500Modal = () => {
        setS3500FormData({
            tp_evento: 'S-2501',
            nr_rec_evt: '',
            nr_proc_trab: '',
            cpf_trab: '',
            per_apur_pgto: '',
            ide_seq_proc: ''
        });
        setLastRecibo(null);
        setShowS3500Modal(true);
    };

    // Funções para S-2555 - Consolidação de Informações de Tributos
    const handleOpenS2555Modal = async () => {
        setS2555FormData({
            cpf_trab: '',
            processo: '',
            per_apur_pgto: '',
            tp_insc: '1',
            nr_insc: '',
            tp_amb: '2'
        });
        setS2555CpfSearchTerm('');
        setS2555ProcessoOptions([]);
        // Carregar lista de CPFs disponíveis
        await loadS2555AvailableCpfs();
        setShowS2555Modal(true);
    };

    const loadS2555AvailableCpfs = async () => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/repos-webservice/', {
                headers: { Authorization: `Bearer ${token}` }
            });
            // Filtrar apenas registros com protocolo e dados completos
            const cpfsUnicos = [...new Set(
                response.data
                    .filter(r => r.cpfTrab && r.processo)
                    .map(r => r.cpfTrab)
            )].sort();
            setS2555CpfOptions(cpfsUnicos);
        } catch (err) {
            console.error('Erro ao carregar CPFs:', err);
        }
    };

    const handleS2555CpfSearch = (value) => {
        setS2555CpfSearchTerm(value);
        setS2555ShowCpfDropdown(value.length > 0);
    };

    const handleS2555SelectCpf = async (cpf) => {
        setS2555CpfSearchTerm(cpf);
        setS2555FormData(prev => ({ ...prev, cpf_trab: cpf }));
        setS2555ShowCpfDropdown(false);
        
        // Buscar processos e dados relacionados a este CPF
        await loadS2555DataByCpf(cpf);
    };

    const loadS2555DataByCpf = async (cpf) => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get('http://localhost:8001/repos-webservice/', {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            // Filtrar registros deste CPF
            const registrosCpf = response.data.filter(r => r.cpfTrab === cpf && r.processo);
            
            if (registrosCpf.length === 0) {
                alert('Nenhum registro encontrado para este CPF');
                return;
            }
            
            // Obter processos únicos com DISTINCT e incluir data e período
            const processosMap = new Map();
            registrosCpf.forEach(r => {
                if (r.processo && !processosMap.has(r.processo)) {
                    processosMap.set(r.processo, {
                        processo: r.processo,
                        cnpj: r.cnpjEmpr,
                        dtenvio: r.dtenvio,
                        dtcadastro: r.dtcadastro,
                        per_apur_pgto: r.per_apur_pgto,
                        registro: r // Guardar registro completo
                    });
                }
            });
            
            const processosUnicos = Array.from(processosMap.values());
            setS2555ProcessoOptions(processosUnicos);
            
            // Se houver apenas um processo, selecionar automaticamente
            if (processosUnicos.length === 1) {
                handleS2555SelectProcesso(cpf, processosUnicos[0]);
            }
        } catch (err) {
            console.error('Erro ao carregar dados do CPF:', err);
            alert('Erro ao buscar dados do CPF');
        }
    };

    const handleS2555SelectProcesso = async (cpf, processoData) => {
        let periodo = '';
        
        // Usar per_apur_pgto do banco (vem da tabela evt_cont_procs)
        if (processoData.per_apur_pgto) {
            // Converter de "MM/YYYY" para "YYYY-MM"
            const [mes, ano] = processoData.per_apur_pgto.split('/');
            periodo = `${ano}-${mes.padStart(2, '0')}`;
        } else {
            // Fallback: usar dtenvio se per_apur_pgto não estiver disponível
            const reg = processoData.registro;
            if (reg && reg.dtenvio) {
                const data = new Date(reg.dtenvio);
                periodo = `${data.getFullYear()}-${String(data.getMonth() + 1).padStart(2, '0')}`;
            }
        }
        
        setS2555FormData(prev => ({
            ...prev,
            processo: processoData.processo,
            tp_insc: '1', // CNPJ
            nr_insc: processoData.cnpj || '',
            per_apur_pgto: periodo
        }));
    };

    const handleS2555FormChange = (e) => {
        const { name, value } = e.target;
        setS2555FormData(prev => ({
            ...prev,
            [name]: value
        }));
        
        // Validar CPF no S-2555
        if (name === 'cpf_trab' && value.replace(/\D/g, '').length === 11) {
            const validation = validateCPF(value);
            setCpfCnpjErrors(prev => ({
                ...prev,
                s2555_cpf_trab: validation.valid ? '' : validation.message
            }));
        } else if (name === 'cpf_trab') {
            setCpfCnpjErrors(prev => ({ ...prev, s2555_cpf_trab: '' }));
        }
        
        // Validar CNPJ no S-2555 (nr_insc quando tp_insc = '1')
        if (name === 'nr_insc' && value && s2555FormData.tp_insc === '1') {
            if (value.replace(/\D/g, '').length === 14) {
                const validation = validateCNPJ(value);
                setCpfCnpjErrors(prev => ({
                    ...prev,
                    s2555_nr_insc: validation.valid ? '' : validation.message
                }));
            } else {
                setCpfCnpjErrors(prev => ({ ...prev, s2555_nr_insc: '' }));
            }
        } else if (name === 'nr_insc' && value && s2555FormData.tp_insc === '2') {
            // Validar CPF quando tp_insc = '2'
            if (value.replace(/\D/g, '').length === 11) {
                const validation = validateCPF(value);
                setCpfCnpjErrors(prev => ({
                    ...prev,
                    s2555_nr_insc: validation.valid ? '' : validation.message
                }));
            } else {
                setCpfCnpjErrors(prev => ({ ...prev, s2555_nr_insc: '' }));
            }
        } else if (name === 'nr_insc') {
            setCpfCnpjErrors(prev => ({ ...prev, s2555_nr_insc: '' }));
        }
    };

    const handleGenerateS2555 = async () => {
        // Validar CPF antes de gerar
        if (s2555FormData.cpf_trab) {
            const cpfValidation = validateCPF(s2555FormData.cpf_trab);
            if (!cpfValidation.valid) {
                alert(`⚠️ CPF do Trabalhador inválido.\n\nPor favor, corrija o CPF antes de gerar o XML.`);
                return;
            }
        }
        
        // Validar CNPJ/CPF do nr_insc
        if (s2555FormData.nr_insc) {
            if (s2555FormData.tp_insc === '1') {
                const cnpjValidation = validateCNPJ(s2555FormData.nr_insc);
                if (!cnpjValidation.valid) {
                    alert(`⚠️ Número de Inscrição (CNPJ) inválido.\n\nPor favor, corrija antes de gerar o XML.`);
                    return;
                }
            } else if (s2555FormData.tp_insc === '2') {
                const cpfValidation = validateCPF(s2555FormData.nr_insc);
                if (!cpfValidation.valid) {
                    alert(`⚠️ Número de Inscrição (CPF) inválido.\n\nPor favor, corrija antes de gerar o XML.`);
                    return;
                }
            }
        }
        
        setLoading(true);
        setError(null);
        try {
            const formData = new FormData();
            formData.append('cpf_trab', s2555FormData.cpf_trab);
            formData.append('processo', s2555FormData.processo);
            formData.append('per_apur_pgto', s2555FormData.per_apur_pgto);
            formData.append('tp_insc', s2555FormData.tp_insc);
            formData.append('nr_insc', s2555FormData.nr_insc);
            formData.append('tp_amb', s2555FormData.tp_amb);

            const response = await axios.post(
                'http://localhost:8001/api/esocial/s2555/generate',
                formData,
                {
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
                        'Content-Type': 'multipart/form-data',
                    }
                }
            );


            if (response.data.success) {
                alert(`✅ ${response.data.message}\n\n` +
                      `📄 Arquivo: ${response.data.xml_path}\n` +
                      `${response.data.assinado ? '🔐 XML assinado digitalmente' : '⚠️ XML não assinado'}\n\n` +
                      `CPF: ${s2555FormData.cpf_trab}\n` +
                      `Processo: ${s2555FormData.processo}\n` +
                      `Período: ${s2555FormData.per_apur_pgto}`
                );
                setShowS2555Modal(false);
                loadRecords(); // Recarregar lista
            }
        } catch (error) {
            console.error('Erro ao gerar XML S-2555:', error);
            const errorMsg = error.response?.data?.detail || 'Erro desconhecido ao gerar XML S-2555';
            setError(errorMsg);
            alert(`❌ Erro: ${errorMsg}`);
        } finally {
            setLoading(false);
        }
    };

    const handleS3500FormChange = (e) => {
        const { name, value } = e.target;
        setS3500FormData(prev => ({ ...prev, [name]: value }));
        
        // Se o usuário digitou CPF, limpar último recibo para forçar nova busca
        if (name === 'cpf_trab') {
            setLastRecibo(null);
            
            // Validar CPF no S-3500
            if (value.replace(/\D/g, '').length === 11) {
                const validation = validateCPF(value);
                setCpfCnpjErrors(prev => ({
                    ...prev,
                    s3500_cpf_trab: validation.valid ? '' : validation.message
                }));
            } else {
                setCpfCnpjErrors(prev => ({ ...prev, s3500_cpf_trab: '' }));
            }
        }
    };

    const handleBuscarUltimoRecibo = async () => {
        const cpf = s3500FormData.cpf_trab.replace(/\D/g, '');
        
        if (!cpf) {
            alert('Por favor, informe o CPF do trabalhador.');
            return;
        }
        
        setLoading(true);
        try {
            const token = localStorage.getItem('access_token');
            
            // Buscar registros do trabalhador ordenados por data
            const response = await axios.get(`http://localhost:8001/repos-webservice/${cpf}`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const registros = Array.isArray(response.data) ? response.data : [response.data];
            
            if (registros.length === 0) {
                alert('Nenhum registro encontrado para este CPF.');
                return;
            }
            
            // Filtrar apenas registros com status 'S' (sucesso) e com recibo
            const registrosComRecibo = registros.filter(r => 
                r.status === 'S' && r.nrorecibo && r.nrorecibo.trim() !== ''
            );
            
            if (registrosComRecibo.length === 0) {
                alert('Nenhum registro com sucesso e recibo encontrado para este CPF.');
                return;
            }
            
            // Ordenar por data de envio (mais recente primeiro)
            registrosComRecibo.sort((a, b) => {
                const dateA = new Date(a.dtenvio);
                const dateB = new Date(b.dtenvio);
                return dateB - dateA;
            });
            
            // Pegar o mais recente
            const ultimoRegistro = registrosComRecibo[0];
            
            setLastRecibo(ultimoRegistro);
            setS3500FormData(prev => ({
                ...prev,
                nr_rec_evt: ultimoRegistro.nrorecibo,
                nr_proc_trab: ultimoRegistro.processo || '',
                per_apur_pgto: ultimoRegistro.periodo ? ultimoRegistro.periodo : ''
            }));
            
            // Formatar data/hora
            const dataEnvio = new Date(ultimoRegistro.dtenvio);
            const dataFormatada = dataEnvio.toLocaleString('pt-BR');
            
            alert(`✅ Último recibo encontrado!\n\nRecibo: ${ultimoRegistro.nrorecibo}\nData/Hora: ${dataFormatada}\nProcesso: ${ultimoRegistro.processo || 'N/A'}\nTipo Evento: ${ultimoRegistro.tipo_evento || 'N/A'}`);
            
        } catch (err) {
            const errorMsg = err.response?.data?.detail || err.message;
            alert('❌ Erro ao buscar último recibo: ' + errorMsg);
        } finally {
            setLoading(false);
        }
    };

    const handleS3500Submit = async (e) => {
        e.preventDefault();
        
        // Validar CPF se informado
        if (s3500FormData.cpf_trab && s3500FormData.cpf_trab.trim() !== '') {
            const cpfValidation = validateCPF(s3500FormData.cpf_trab);
            if (!cpfValidation.valid) {
                alert(`⚠️ CPF do Trabalhador inválido.\n\nPor favor, corrija o CPF antes de gerar o XML.`);
                return;
            }
        }
        
        setLoading(true);
        
        try {
            const token = localStorage.getItem('access_token');
            const formDataToSend = new FormData();
            
            formDataToSend.append('tp_evento', s3500FormData.tp_evento);
            formDataToSend.append('nr_rec_evt', s3500FormData.nr_rec_evt);
            formDataToSend.append('nr_proc_trab', s3500FormData.nr_proc_trab);
            
            // Campos condicionais - enviar apenas se tiverem valor
            if (s3500FormData.cpf_trab && s3500FormData.cpf_trab.trim() !== '') {
                formDataToSend.append('cpf_trab', s3500FormData.cpf_trab.replace(/\D/g, ''));
            }
            if (s3500FormData.per_apur_pgto && s3500FormData.per_apur_pgto.trim() !== '') {
                formDataToSend.append('per_apur_pgto', s3500FormData.per_apur_pgto);
            }
            if (s3500FormData.ide_seq_proc && s3500FormData.ide_seq_proc.trim() !== '') {
                formDataToSend.append('ide_seq_proc', s3500FormData.ide_seq_proc);
            }

            // Enviar dados do assinante para resolver empregador correto
            if (s3500AssinanteData) {
                formDataToSend.append('assinante_tipo', s3500AssinanteData.tipo);
                formDataToSend.append('assinante_tpInsc', s3500AssinanteData.tpInsc);
                formDataToSend.append('assinante_nrInsc', s3500AssinanteData.nrInsc);
            }

            logger.log('Enviando dados S-3500:', {
                tp_evento: s3500FormData.tp_evento,
                nr_rec_evt: s3500FormData.nr_rec_evt,
                nr_proc_trab: s3500FormData.nr_proc_trab,
                cpf_trab: s3500FormData.cpf_trab,
                per_apur_pgto: s3500FormData.per_apur_pgto,
                ide_seq_proc: s3500FormData.ide_seq_proc
            });

            const response = await axios.post('http://localhost:8001/api/esocial/s3500/generate', formDataToSend, {
                headers: { 
                    Authorization: `Bearer ${token}`
                }
            });
            
            // Montar mensagem de sucesso
            let mensagem = `✅ XML S-3500 gerado com sucesso!\n\n`;
            mensagem += `Arquivo: ${response.data.xml_path}\n`;
            mensagem += `Evento ID: ${response.data.evento_id}\n`;
            mensagem += `Tipo: Exclusão de ${response.data.dados.tp_evento}\n`;
            mensagem += `Recibo a excluir: ${response.data.dados.nr_rec_evt}\n`;
            mensagem += `Processo: ${response.data.dados.nr_proc_trab}`;
            
            if (response.data.validacao && !response.data.validacao.valido) {
                mensagem += `\n\n⚠️ Erro de validação:\n`;
                mensagem += `• ${response.data.validacao.erro}`;
            }
            
            alert(mensagem);
            setShowS3500Modal(false);
            loadRecords(filterCpf);
        } catch (err) {
            const errorMsg = err.response?.data?.detail || err.message;
            alert('❌ Erro ao gerar XML S-3500: ' + errorMsg);
        } finally {
            setLoading(false);
        }
    };

    const handleViewXml = async (recordId) => {
        setLoading(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(`http://localhost:8001/api/esocial/preview/${recordId}`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            setXmlPreviewContent(response.data);
            setShowXmlPreview(true);
        } catch (err) {
            alert('Erro ao visualizar XML: ' + (err.response?.data?.detail || err.message));
        } finally {
            setLoading(false);
        }
    };

    const handleDownloadXml = async (recordId, filename) => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(`http://localhost:8001/api/esocial/download/${recordId}`, {
                responseType: 'blob',
                headers: { Authorization: `Bearer ${token}` }
            });
            
            const url = window.URL.createObjectURL(new Blob([response.data]));
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', filename || `xml_${recordId}.xml`);
            document.body.appendChild(link);
            link.click();
            link.remove();
            window.URL.revokeObjectURL(url);
        } catch (err) {
            alert('Erro ao baixar XML: ' + (err.response?.data?.detail || err.message));
        }
    };

    const handleViewRetorno = async (recordId) => {
        setLoading(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(`http://localhost:8001/api/esocial/retorno/${recordId}`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            
            // Formatar resposta para exibição
            const retornoData = {
                arquivo: response.data.arquivo,
                xml: response.data.conteudo,
                info: response.data.informacoes
            };
            
            setXmlPreviewContent(retornoData.xml);
            setShowXmlPreview(true);
        } catch (err) {
            alert('Erro ao visualizar retorno: ' + (err.response?.data?.detail || err.message));
        } finally {
            setLoading(false);
        }
    };

    const handleDownloadRetorno = async (recordId) => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(`http://localhost:8001/api/esocial/retorno/download/${recordId}`, {
                responseType: 'blob',
                headers: { Authorization: `Bearer ${token}` }
            });
            
            // Extrair nome do arquivo do header Content-Disposition ou usar nome padrão
            const contentDisposition = response.headers['content-disposition'];
            let filename = `retorno_${recordId}.xml`;
            if (contentDisposition) {
                const filenameMatch = contentDisposition.match(/filename="?(.+)"?/);
                if (filenameMatch) {
                    filename = filenameMatch[1];
                }
            }
            
            const url = window.URL.createObjectURL(new Blob([response.data]));
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', filename);
            document.body.appendChild(link);
            link.click();
            link.remove();
            window.URL.revokeObjectURL(url);
        } catch (err) {
            if (err.response?.status === 404) {
                alert('Arquivo de retorno não encontrado. O XML pode não ter sido enviado ainda.');
            } else {
                alert('Erro ao baixar retorno: ' + (err.response?.data?.detail || err.message));
            }
        }
    };

    const handleSignXml = (recordId) => {
        setSignRecordId(recordId);
        setShowSignModal(true);
    };

    const handleSignSubmit = async () => {
        try {
            const token = localStorage.getItem('access_token');
            const formData = new FormData();
            // Senha não é mais necessária - já está armazenada no certificado

            const response = await axios.post(
                `http://localhost:8001/api/esocial/assinar/${signRecordId}`,
                formData,
                { headers: { Authorization: `Bearer ${token}` } }
            );

            alert(`✅ XML assinado com sucesso!\n\nArquivo: ${response.data.xml_assinado}`);
            setShowSignModal(false);
            loadRecords();
        } catch (err) {
            alert('❌ Erro ao assinar XML: ' + (err.response?.data?.detail || err.message));
        }
    };

    // ========================================
    // DEBUG DE OCORRÊNCIAS (igual S-2500)
    // ========================================
    const handleOcorrenciaClick = (record) => {
        const ocorrencias = record.ocorr || '-';
        const parsed = parseOcorrencias(ocorrencias, record);
        setDebugOcorrencia(parsed);
        setShowDebugPanel(true);
    };

    const parseOcorrencias = (ocorrencias, record) => {
        const result = {
            raw: ocorrencias,
            record: record,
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

        if (Array.isArray(ocorrencias)) {
            ocorrencias.forEach(oc => {
                const item = parseOcorrenciaItem(oc);
                if (item.tipo === 'erro') result.errors.push(item);
                else if (item.tipo === 'aviso') result.warnings.push(item);
                else result.infos.push(item);
            });
        } else if (typeof ocorrencias === 'string') {
            let parsed = null;
            try {
                parsed = JSON.parse(ocorrencias);
            } catch (e) { /* not JSON */ }

            if (Array.isArray(parsed)) {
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
                const tipoCodigoRegex = /Tipo\s*\d+\s*-\s*Codigo\s*\d+/gi;
                const matches = ocorrencias.match(tipoCodigoRegex);

                if (matches && matches.length > 1) {
                    const parts = ocorrencias.split(/(Tipo\s*\d+\s*-\s*Codigo\s*\d+:\s*)/gi).filter(p => p.trim());
                    for (let i = 0; i < parts.length; i++) {
                        if (parts[i].match(/^Tipo\s*\d+\s*-\s*Codigo\s*\d+/i)) {
                            const fullItem = parts[i] + (parts[i + 1] || '');
                            i++;
                            const item = parseOcorrenciaItem(fullItem.trim());
                            if (item.tipo === 'erro') result.errors.push(item);
                            else if (item.tipo === 'aviso') result.warnings.push(item);
                            else result.infos.push(item);
                        }
                    }
                } else {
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

        const catalogoErros = {
            '2': { desc: 'Campo não pode ser preenchido', solucao: 'Um campo do XML está preenchido com valor inválido ou não deveria estar presente. Verifique os campos condicionais do evento.' },
            '17': { desc: 'Atributo ou elemento não declarado no schema', solucao: 'O XML contém um campo com nome incorreto que não existe no XSD. Regenere o XML.' },
            '102': { desc: 'Evento não reconhecido pelo sistema', solucao: 'Verificar se o evento informado e a versão do leiaute estão de acordo com a Tabela 9 (Tipos de Arquivo do eSocial).' },
            '130': { desc: 'Empregador não cadastrado para o período', solucao: 'É necessário enviar o evento S-1000 antes. Verifique a procuração eletrônica no e-CAC.' },
            '170': { desc: 'Contrato já existe na base nacional', solucao: 'O contrato informado já existe no eSocial. Verifique se indContr deveria ser "S" (contrato existente) ao invés de "N".' },
            '201': { desc: 'Registro já existe na base', solucao: 'Verifique se o evento já foi enviado anteriormente. Use retificação se necessário.' },
            '202': { desc: 'Dados obrigatórios não preenchidos', solucao: 'Revise o XML e preencha todos os campos obrigatórios.' },
            '301': { desc: 'CPF inválido ou não encontrado', solucao: 'Verifique se o CPF está correto e se o trabalhador está cadastrado no eSocial.' },
            '302': { desc: 'CNPJ inválido', solucao: 'Verifique se o CNPJ do empregador está correto.' },
            '401': { desc: 'Conteúdo do evento inválido', solucao: 'O XML possui erros de validação. Verifique as ocorrências detalhadas abaixo.' },
            '402': { desc: 'Schema do evento inválido', solucao: 'O XML contém campos vazios ou com formato inválido. Verifique e gere o XML novamente.' },
            '411': { desc: 'Assinante inválido / Procuração não autorizada', solucao: 'O certificado digital não possui procuração eletrônica no e-CAC para este tipo de evento.' },
            '501': { desc: 'Categoria do trabalhador incompatível', solucao: 'Verifique se o código de categoria está correto para o tipo de contrato.' },
            '553': { desc: 'Grupo não deveria existir neste contexto', solucao: 'Um grupo XML (ex: infoCompl) está presente mas não deveria. Verifique as condições de grupo do XSD (indContr, tpContr).' },
            '555': { desc: 'ID do evento do lote não confere', solucao: 'O Id do evento no lote deve ser idêntico ao Id do evtContProc. Regenere o XML.' },
            '601': { desc: 'Período de apuração inconsistente', solucao: 'Os períodos informados devem ser válidos e consecutivos.' },
            '609': { desc: 'Código inválido no Id do evento ou grupo', solucao: 'O Id do evento deve seguir formato: ID{tpInsc}{nrInsc(14)}{YYYYMMDDHHMMSS}{seq(5)}. Grupo deve ser 2.' },
            '632': { desc: 'Grupo duplicado com mesma chave de identificação', solucao: 'O XML contém elementos com a mesma chave (ex: infoCRContrib com mesmo tpCR). Remova as duplicatas.' },
            '701': { desc: 'Certificado digital inválido ou expirado', solucao: 'Renove ou importe um certificado digital válido.' },
            '801': { desc: 'Ambiente incorreto', solucao: 'Verifique se está enviando para o ambiente correto (produção/homologação).' },
            '1774': { desc: 'Campo obrigatório não informado', solucao: 'Um campo obrigatório do XSD está ausente. Verifique matrícula, dtInicio, codCateg conforme as regras do tpContr/indContr.' },
            '1964': { desc: 'Pré-requisito de evento não atendido', solucao: 'O tpContr informado requer um evento anterior (ex: tpContr=3 requer S-2299 com mesmo processo). Verifique a sequência de eventos.' },
            '5501': { desc: 'Retorno S-5501 (Tributos) baixado com sucesso', solucao: 'O evento totalizador S-5501 foi processado e baixado automaticamente. Nenhuma ação necessária.' },
            '999': { desc: 'Processado com sucesso', solucao: 'O evento foi processado com sucesso pelo eSocial. Nenhuma ação necessária.' },
        };

        const codigoMatch = ocString.match(/(\d{3,4})/);
        const codigo = codigoMatch ? codigoMatch[1] : '999';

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

    const handleSendXml = (recordId) => {
        setSendRecordId(recordId);
        setSendAmbiente('homologacao');
        setShowSendModal(true);
    };

    const handleSendSubmit = async () => {
        try {
            const token = localStorage.getItem('access_token');
            
            // ============================================================
            // PRÉ-VALIDAÇÃO: Verificar status do S-2500 antes de enviar S-2501
            // Se S-2500 não está 'processed', redirecionar para S-2500
            // ============================================================
            const recordParaEnviar = records.find(r => r.id === sendRecordId);
            if (recordParaEnviar?.cpfTrab) {
                const cpfLimpo = recordParaEnviar.cpfTrab.replace(/\D/g, '');
                console.log('🔍 Verificando S-2500 antes de enviar S-2501. CPF:', cpfLimpo);
                
                try {
                    const s2500Response = await axios.get('http://localhost:8001/api/s2500/processos', {
                        headers: { Authorization: `Bearer ${token}` }
                    });
                    const allS2500 = s2500Response.data.processos || s2500Response.data || [];
                    
                    // Filtrar por CPF do trabalhador
                    const s2500DoCpf = allS2500.filter(d => {
                        const dCpf = (d.cpfTrab || '').replace(/\D/g, '');
                        return dCpf === cpfLimpo;
                    });
                    
                    if (s2500DoCpf.length > 0) {
                        // Pegar o mais recente
                        const latestS2500 = s2500DoCpf.sort((a, b) => 
                            new Date(b.updatedAt || b.updated_at || b.createdAt || b.created_at || 0) - 
                            new Date(a.updatedAt || a.updated_at || a.createdAt || a.created_at || 0)
                        )[0];
                        
                        const statusS2500 = (latestS2500.status || '').toLowerCase();
                        console.log('📋 S-2500 mais recente - ID:', latestS2500.id, 'Status:', statusS2500);
                        
                        if (statusS2500 !== 'processed') {
                            // S-2500 NÃO está processado — bloquear envio do S-2501
                            const companyId = latestS2500.company_id || 'default';
                            const employeeId = latestS2500.employee_id || cpfLimpo;
                            const processoId = latestS2500.id || latestS2500._id;
                            const wizardUrl = `/s2500/company/${companyId}/employee/${employeeId}/draft/${processoId}`;
                            
                            let mensagemStatus = '';
                            if (statusS2500 === 'sent') {
                                mensagemStatus = '⏳ O S-2500 foi enviado mas ainda aguarda processamento.\n\nAguarde o retorno do eSocial.';
                            } else if (statusS2500 === 'rejected') {
                                mensagemStatus = '❌ O S-2500 foi REJEITADO pelo eSocial.\n\nCorrija os erros e reenvie.';
                            } else if (statusS2500 === 'error') {
                                mensagemStatus = '❌ O S-2500 teve um ERRO no envio.\n\nVerifique e reenvie.';
                            } else {
                                mensagemStatus = `⚠️ Status atual do S-2500: ${statusS2500.toUpperCase()}\n\nÉ necessário que o S-2500 esteja PROCESSADO (PS).`;
                            }
                            
                            alert(
                                `🚫 NÃO É POSSÍVEL ENVIAR S-2501\n\n` +
                                `O evento S-2500 precisa estar processado com sucesso (PS) pelo eSocial.\n\n` +
                                `${mensagemStatus}\n\n` +
                                `Você será redirecionado para o S-2500 para verificar/corrigir.`
                            );
                            
                            setShowSendModal(false);
                            window.location.href = wizardUrl;
                            return;
                        }
                        
                        console.log('✅ S-2500 processado (PS). Prosseguindo com envio do S-2501...');
                    } else {
                        console.warn('⚠️ Nenhum S-2500 encontrado para CPF:', cpfLimpo);
                        // Permitir envio mesmo sem S-2500 encontrado (pode ter sido deletado)
                    }
                } catch (s2500Err) {
                    console.error('⚠️ Erro ao verificar S-2500 (prosseguindo):', s2500Err);
                    // Em caso de erro na verificação, não bloquear o envio
                }
            }
            // ============================================================
            
            const formData = new FormData();
            // Senha não é mais necessária - já está armazenada no certificado
            formData.append('ambiente', sendAmbiente);

            const response = await axios.post(
                `http://localhost:8001/api/esocial/enviar/${sendRecordId}`,
                formData,
                { headers: { Authorization: `Bearer ${token}` } }
            );

            await loadRecords();

            // Verificar se S-5501 foi baixado automaticamente
            const s5501Info = response.data.s5501_automatico;
            let mensagemS5501 = '';

            // VERIFICAR REJEIÇÃO antes de mostrar sucesso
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

                alert(`❌ Evento REJEITADO pelo eSocial!\n\nProtocolo: ${response.data.protocolo || 'N/A'}\n\nMotivo(s):\n${ocorrenciasTexto || s5501Info?.mensagem || 'Verifique o portal eSocial'}\n\n⚠️ Corrija os erros e reenvie.`);
                setShowSendModal(false);
                return;
            }

            if (s5501Info?.baixado) {
                mensagemS5501 = '\n\n✅ Retorno S-5501 baixado automaticamente!\n📋 Use o botão 📊 para visualizar.';
            } else if (s5501Info?.mensagem) {
                mensagemS5501 = `\n\n⏳ ${s5501Info.mensagem}`;
            }

            const tipoMsg = response.data.ind_retif === '2' ? 'RETIFICAÇÃO' : 'ORIGINAL';
            alert(`✅ XML ${tipoMsg} enviado para eSocial!\n\nProtocolo: ${response.data.protocolo || 'N/A'}\nData/Hora: ${response.data.dh_recepcao || 'N/A'}\nStatus: ${response.data.descricao}${mensagemS5501}`);
            setShowSendModal(false);
        } catch (err) {
            // Formatar mensagem de erro corretamente (igual S-2500)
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

            alert('❌ Erro ao enviar XML:\n\n' + errorMessage);
            await loadRecords();
        }
    };

    const handleBaixarS5501Automatico = async (recordId) => {
        setS5501Loading(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.post(
                `http://localhost:8001/api/esocial/s5501/baixar-automatico/${recordId}`,
                {},
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            if (response.data.success) {
                alert(`✅ Retorno S-5501 baixado e processado com sucesso!\n\nPeríodos: ${response.data.resumo.total_periodos}\nContribuições: ${response.data.resumo.total_contribuicoes}\nValor Total: R$ ${parseFloat(response.data.resumo.valor_total_geral).toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`);
                
                // Atualizar lista primeiro
                await loadRecords();
                
                // Aguardar um pouco para garantir que a lista foi atualizada
                setTimeout(() => {
                    // Abrir visualização do S-5501 diretamente com os dados
                    setS5501Data(response.data);
                    setShowS5501Modal(true);
                    setS5501Loading(false);
                }, 500);
                
                return; // Sair aqui para não executar o finally
            } else {
                alert(`⏳ ${response.data.message}\n\n${response.data.detalhes || ''}`);
            }
        } catch (err) {
            alert('❌ Erro ao baixar S-5501: ' + (err.response?.data?.detail || err.message));
        } finally {
            // Só seta como false se não teve sucesso (o sucesso seta dentro do setTimeout)
            if (!document.querySelector('[style*="display: block"]')) {
                setS5501Loading(false);
            }
        }
    };

    const handleProcessarS5501 = async (recordId) => {
        setS5501Loading(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.post(
                `http://localhost:8001/api/esocial/s5501/processar/${recordId}`,
                {},
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            alert(`✅ Retorno S-5501 processado com sucesso!\n\nPeríodos: ${response.data.resumo.total_periodos}\nContribuições: ${response.data.resumo.total_contribuicoes}\nValor Total: R$ ${parseFloat(response.data.resumo.valor_total_geral).toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`);
            
            // Atualizar lista
            await loadRecords();
            
            // Abrir visualização com os dados diretamente
            setS5501Data(response.data);
            setShowS5501Modal(true);
        } catch (err) {
            if (err.response?.status === 404) {
                // Arquivo manual não encontrado, oferecer download automático
                setS5501Loading(false); // Reset loading antes do confirm
                if (window.confirm('❌ Arquivo de retorno S-5501 não encontrado localmente.\n\n🔄 Deseja tentar baixar automaticamente do eSocial?')) {
                    await handleBaixarS5501Automatico(recordId);
                    return; // Sair aqui, o handleBaixarS5501Automatico já gerencia tudo
                }
            } else {
                alert('❌ Erro ao processar S-5501: ' + (err.response?.data?.detail || err.message));
            }
        } finally {
            setS5501Loading(false);
        }
    };

    const handleVisualizarS5501 = async (recordId) => {
        setS5501Loading(true);
        setShowS5501Modal(true); // Mostra modal com loading
        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(
                `http://localhost:8001/api/esocial/s5501/visualizar/${recordId}`,
                { headers: { Authorization: `Bearer ${token}` } }
            );
            
            setS5501Data(response.data);
        } catch (err) {
            setShowS5501Modal(false); // Fecha modal em caso de erro
            if (err.response?.status === 404) {
                // Se não foi processado ainda, perguntar se quer processar
                setS5501Loading(false); // Reset loading antes do confirm
                if (window.confirm('Retorno S-5501 ainda não foi processado.\n\nDeseja processar agora?')) {
                    await handleProcessarS5501(recordId);
                    return; // Sair aqui, o handleProcessarS5501 já gerencia tudo
                }
            } else {
                alert('❌ Erro ao carregar dados S-5501: ' + (err.response?.data?.detail || err.message));
            }
        } finally {
            setS5501Loading(false);
        }
    };

    const formatCurrency = (value) => {
        if (!value) return 'R$ 0,00';
        const num = parseFloat(value);
        return `R$ ${num.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    };

    const formatPeriod = (period) => {
        if (!period) return '-';
        const [year, month] = period.split('-');
        const months = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
        return `${months[parseInt(month) - 1]}/${year}`;
    };

    return (
        <div className="form-container">
            <h2 className="form-title">📡 Repositório WebService</h2>
            
            <div style={{ 
                fontSize: '12px', 
                color: '#666', 
                marginBottom: '15px',
                padding: '8px',
                backgroundColor: '#f5f5f5',
                borderRadius: '4px',
                border: '1px solid #e0e0e0'
            }}>				
                <strong>Legenda Status:</strong> G = Gerado | A = Assinado | S = Enviado com Sucesso | PS = Processado com Sucesso (S-5501) | RS = Retificado com Sucesso | RJ = Rejeitado | E = Exclusão com Sucesso<br />
                <strong>Legenda Tipo:</strong> E = Envio | R = Retorno | D = Exclusão | C = Consolidado (S-2555)
            </div>
            {/* Painel Status do Robô S-5501 */}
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
            
            {/* Filtros e Ações */}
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
                            list="cpfDatalist"
                            autoComplete="off"
                            style={{ 
                                padding: '8px', 
                                width: '250px',
                                fontSize: '14px',
                                boxSizing: 'border-box'
                            }}
                        />
                        <datalist id="cpfDatalist">
                            {availableCpfs.map((cpf, idx) => (
                                <option key={idx} value={formatCpfDisplay(cpf)} />
                            ))}
                        </datalist>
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
                                        return searchTerm === '' || cpf.includes(searchTerm) || cpf.replace(/\D/g, '').includes(searchTerm);
                                    })
                                    .slice(0, 10) // Mostrar no máximo 10 resultados
                                    .map((cpf, idx) => (
                                        <div
                                            key={idx}
                                            onClick={() => {
                                                setFilterCpf(formatCpfDisplay(cpf));
                                                setShowCpfDropdown(false);
                                                loadRecords(cpf);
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
                                            <span style={{ fontWeight: '500' }}>{formatCpfDisplay(cpf)}</span>
                                            <span style={{ color: '#666', fontSize: '12px' }}>{cpf}</span>
                                        </div>
                                    ))
                                }
                                {availableCpfs.filter(cpf => {
                                    const searchTerm = filterCpf.replace(/\D/g, '');
                                    return searchTerm === '' || cpf.includes(searchTerm) || cpf.replace(/\D/g, '').includes(searchTerm);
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
                    onClick={handleGenerateXml} 
                    className="gradient-button" 
                    style={{ 
                        marginLeft: 'auto', 
                        background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)',
                        fontSize: '14px'
                    }}
                    disabled={loading}
                >
                    {loading ? '⏳ Carregando...' : '📄 Gerar XML S-2501'}
                </button>
                <button 
                    onClick={handleOpenS2555Modal} 
                    className="gradient-button" 
                    style={{ 
                        background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)',
                        fontSize: '14px'
                    }}
                    disabled={loading}
                >
                    {loading ? '⏳ Carregando...' : '📊 Gerar XML S-2555'}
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
            </div>

            {error && <div style={{ color: 'red', marginBottom: '10px', fontSize: '14px' }}>{error}</div>}
            {loading && <div style={{ fontSize: '14px' }}>Carregando dados...</div>}

            {/* Tabela com scroll vertical */}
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
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '110px' }}>CNPJ</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '110px' }}>CPF</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '140px' }}>Processo</th>
                            <th style={{ textAlign: 'center', fontSize: '12px', padding: '10px 8px', width: '50px' }}>Tipo</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '100px' }}>Recibo</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '110px' }}>Dt Envio</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '110px' }}>Dt Recep</th>
                            <th style={{ textAlign: 'center', fontSize: '12px', padding: '10px 8px', width: '50px' }}>Status</th>
                            <th style={{ fontSize: '12px', padding: '10px 8px', width: '150px' }}>Ocorrências</th>
                            <th style={{ textAlign: 'center', fontSize: '12px', padding: '10px 8px', width: '180px' }}>XML</th>
                        </tr>
                    </thead>
                    <tbody style={{ fontSize: '13px' }}>
                        {records.length === 0 ? (
                            <tr>
                                <td colSpan="12" style={{ padding: '20px', textAlign: 'center', color: '#666' }}>
                                    Nenhum registro encontrado
                                </td>
                            </tr>
                        ) : (
                            (() => {
                                const indexOfLastItem = currentPage * itemsPerPage;
                                const indexOfFirstItem = indexOfLastItem - itemsPerPage;
                                const currentItems = records.slice(indexOfFirstItem, indexOfLastItem);
                                
                                return currentItems.map((record) => (
                                <tr key={record.id} style={{ fontSize: '13px' }}>
                                    <td style={{ padding: '8px' }}>{record.id}</td>
                                    <td style={{ padding: '8px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={record.cnpjEmpr}>{record.cnpjEmpr || '-'}</td>
                                    <td style={{ padding: '8px', fontSize: '12px' }}>{formatCPF(record.cpfTrab)}</td>
                                    <td style={{ padding: '8px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: '11px' }} title={record.processo}>{record.processo || '-'}</td>
                                    <td style={{ textAlign: 'center', padding: '8px' }}>
                                        <span style={{ 
                                            padding: '2px 6px', 
                                            borderRadius: '3px',
                                            backgroundColor: record.tipo === 'E' ? '#e3f2fd' : record.tipo === 'R' ? '#fff3e0' : '#f3e5f5',
                                            fontSize: '11px'
                                        }}>
                                            {record.tipo}
                                        </span>
                                    </td>
                                    <td style={{ padding: '8px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: '11px' }} title={record.nrorecibo}>{record.nrorecibo || '-'}</td>
                                    <td style={{ padding: '8px', fontSize: '11px' }}>{formatDateTime(record.dtenvio)}</td>
                                    <td style={{ padding: '8px', fontSize: '11px' }}>{formatDateTime(record.dtrecep)}</td>
                                    <td style={{ textAlign: 'center', padding: '8px' }}>
                                        <span style={{ 
                                            padding: '2px 6px', 
                                            borderRadius: '3px',
                                            backgroundColor: 
                                                record.status === 'S' ? '#c8e6c9' : 
                                                record.status === 'PS' ? '#a5d6a7' :
                                                record.status === 'RS' ? '#b3e5fc' :
                                                record.status === 'E' ? '#d1c4e9' :
                                                record.status === 'G' ? '#e1bee7' :
                                                record.status === 'P' ? '#fff9c4' : 
                                                record.status === 'A' ? '#ffe0b2' :
                                                record.status === 'RJ' ? '#ef9a9a' :
                                                '#ffcdd2',
                                            fontSize: '11px',
                                            fontWeight: '500'
                                        }}>
                                            {record.status}
                                        </span>
                                    </td>
                                    <td style={{ maxWidth: '150px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', padding: '8px', fontSize: '11px' }} title="Clique para ver detalhes">
                                        <span 
                                            onClick={() => handleOcorrenciaClick(record)}
                                            style={{ 
                                                cursor: 'pointer', 
                                                color: record.ocorr && record.ocorr !== '-' ? '#1976D2' : '#999',
                                                textDecoration: record.ocorr && record.ocorr !== '-' ? 'underline' : 'none',
                                                display: 'inline-block',
                                                maxWidth: '140px',
                                                overflow: 'hidden',
                                                textOverflow: 'ellipsis'
                                            }}
                                        >
                                            {record.ocorr || '-'}
                                        </span>
                                    </td>
                                    <td style={{ textAlign: 'center', padding: '8px' }}>
                                        {record.xml_path ? (
                                            <div style={{ display: 'flex', gap: '3px', justifyContent: 'center', flexWrap: 'wrap' }}>
                                                <button 
                                                    onClick={() => handleViewXml(record.id)}
                                                    className="gradient-button"
                                                    style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)' }}
                                                    title="Visualizar XML"
                                                >
                                                    👁️
                                                </button>
                                                <button 
                                                    onClick={() => handleDownloadXml(record.id, record.xml_path)}
                                                    className="gradient-button"
                                                    style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #FF9800 0%, #F57C00 100%)' }}
                                                    title="Download XML"
                                                >
                                                    ⬇️
                                                </button>
                                                {!record.xml_path.includes('_ASSINADO') && record.status !== 'S' && record.status !== 'R' && (
                                                    <button 
                                                        onClick={() => handleSignXml(record.id)}
                                                        className="gradient-button"
                                                        style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)' }}
                                                        title="Assinar XML"
                                                    >
                                                        ✍️
                                                    </button>
                                                )}
                                                {record.xml_path.includes('_ASSINADO') && record.status !== 'S' && (
                                                    <button 
                                                        onClick={() => handleSendXml(record.id)}
                                                        className="gradient-button"
                                                        style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
                                                        title="Enviar para eSocial"
                                                    >
                                                        📤
                                                    </button>
                                                )}
                                                {record.status === 'S' && (
                                                    <>
                                                        <button 
                                                            onClick={() => handleViewRetorno(record.id)}
                                                            className="gradient-button"
                                                            style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #00BCD4 0%, #0097A7 100%)' }}
                                                            title="Visualizar Retorno"
                                                        >
                                                            📋
                                                        </button>
                                                        <button 
                                                            onClick={() => handleDownloadRetorno(record.id)}
                                                            className="gradient-button"
                                                            style={{ padding: '3px 6px', fontSize: '10px', background: 'linear-gradient(135deg, #009688 0%, #00796B 100%)' }}
                                                            title="Download Retorno"
                                                        >
                                                            📥
                                                        </button>
                                                        {/* Botão baixar S-5501 automaticamente */}
                                                        {!record.tem_retorno_s5501 && record.protocolo && (
                                                            <button 
                                                                onClick={() => handleBaixarS5501Automatico(record.id)}
                                                                className="gradient-button"
                                                                style={{ 
                                                                    padding: '3px 6px', 
                                                                    fontSize: '10px', 
                                                                    background: 'linear-gradient(135deg, #00897B 0%, #00695C 100%)'
                                                                }}
                                                                title="Baixar S-5501 automaticamente do eSocial"
                                                                disabled={s5501Loading}
                                                            >
                                                                🔄
                                                            </button>
                                                        )}
                                                        {/* Botão S-5501: mostra sempre que há retorno, mesmo não processado */}
                                                        <button 
                                                            onClick={() => handleVisualizarS5501(record.id)}
                                                            className="gradient-button"
                                                            style={{ 
                                                                padding: '3px 6px', 
                                                                fontSize: '10px', 
                                                                background: record.tem_retorno_s5501 
                                                                    ? 'linear-gradient(135deg, #673AB7 0%, #512DA8 100%)' 
                                                                    : 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)',
                                                                opacity: record.tem_retorno_s5501 ? 1 : 0.7
                                                            }}
                                                            title={record.tem_retorno_s5501 ? "Visualizar S-5501 (Tributos)" : "Processar e Visualizar S-5501"}
                                                            disabled={s5501Loading}
                                                        >
                                                            📊
                                                        </button>
                                                    </>
                                                )}
                                            </div>
                                        ) : (
                                            <span style={{ color: '#999', fontSize: '11px' }}>-</span>
                                        )}
                                    </td>
                                </tr>
                            ));
                            })()
                        )}
                    </tbody>
                </table>
            </div>

            {/* Controles de Paginação */}
            {records.length > 0 && (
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
                        Mostrando {Math.min((currentPage - 1) * itemsPerPage + 1, records.length)} até {Math.min(currentPage * itemsPerPage, records.length)} de {records.length} registros
                    </div>
                    <div style={{ display: 'flex', gap: '10px' }}>
                        <button 
                            onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
                            disabled={currentPage === 1}
                            className="gradient-button"
                            style={{ 
                                padding: '8px 16px',
                                opacity: currentPage === 1 ? 0.5 : 1,
                                cursor: currentPage === 1 ? 'not-allowed' : 'pointer'
                            }}
                        >
                            ← Anterior
                        </button>
                        <div style={{ 
                            display: 'flex', 
                            alignItems: 'center', 
                            padding: '0 15px',
                            fontSize: '14px',
                            fontWeight: 'bold'
                        }}>
                            Página {currentPage} de {Math.ceil(records.length / itemsPerPage)}
                        </div>
                        <button 
                            onClick={() => setCurrentPage(prev => Math.min(prev + 1, Math.ceil(records.length / itemsPerPage)))}
                            disabled={currentPage >= Math.ceil(records.length / itemsPerPage)}
                            className="gradient-button"
                            style={{ 
                                padding: '8px 16px',
                                opacity: currentPage >= Math.ceil(records.length / itemsPerPage) ? 0.5 : 1,
                                cursor: currentPage >= Math.ceil(records.length / itemsPerPage) ? 'not-allowed' : 'pointer'
                            }}
                        >
                            Próxima →
                        </button>
                    </div>
                </div>
            )}

            {/* Painel de Debug de Ocorrências (igual S-2500) */}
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
                                    Debug de Ocorrências - S-2501
                                </h3>
                                <span style={{ fontSize: '12px', opacity: 0.9 }}>
                                    {debugOcorrencia.record?.cpfTrab ? `CPF: ${formatCPF(debugOcorrencia.record.cpfTrab)}` : 'Evento'} • Processo: {debugOcorrencia.record?.processo || '-'}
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
                                    {debugOcorrencia.record?.id || '-'}
                                </div>
                            </div>
                            <div style={{ background: 'white', padding: '12px', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                                <div style={{ fontSize: '11px', color: '#666', marginBottom: '4px' }}>⚖️ Processo</div>
                                <div style={{ fontSize: '13px', fontWeight: '600' }}>
                                    {debugOcorrencia.record?.processo || '-'}
                                </div>
                            </div>
                            <div style={{ background: 'white', padding: '12px', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                                <div style={{ fontSize: '11px', color: '#666', marginBottom: '4px' }}>📊 Status</div>
                                <div style={{ fontSize: '13px', fontWeight: '600' }}>
                                    {debugOcorrencia.record?.status?.toUpperCase() || '-'}
                                </div>
                            </div>
                            <div style={{ background: 'white', padding: '12px', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                                <div style={{ fontSize: '11px', color: '#666', marginBottom: '4px' }}>🧾 Recibo</div>
                                <div style={{ fontSize: '13px', fontWeight: '600', fontFamily: 'monospace' }}>
                                    {debugOcorrencia.record?.nrorecibo || '-'}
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

            {/* Modal de Adicionar/Editar */}
            {showAddModal && (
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
                        maxWidth: '600px',
                        width: '90%',
                        maxHeight: '90vh',
                        overflowY: 'auto'
                    }}>
                        <h3>{editingId ? 'Editar Registro' : 'Novo Registro'}</h3>
                        <form onSubmit={handleSubmit}>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>CNPJ Empregador:</label>
                                <input
                                    type="text"
                                    name="cnpjEmpr"
                                    value={formData.cnpjEmpr}
                                    onChange={handleInputChange}
                                    onBlur={handleBlurValidation}
                                    style={{ width: '100%', padding: '8px', borderColor: cpfCnpjErrors.cnpjEmpr ? 'red' : '' }}
                                />
                                {cpfCnpjErrors.cnpjEmpr && (
                                    <small style={{ color: 'red', display: 'block', marginTop: '5px' }}>
                                        {cpfCnpjErrors.cnpjEmpr}
                                    </small>
                                )}
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>CPF Trabalhador: *</label>
                                <input
                                    type="text"
                                    name="cpfTrab"
                                    value={formData.cpfTrab}
                                    onChange={handleInputChange}
                                    onBlur={handleBlurValidation}
                                    required
                                    style={{ width: '100%', padding: '8px', borderColor: cpfCnpjErrors.cpfTrab ? 'red' : '' }}
                                />
                                {cpfCnpjErrors.cpfTrab && (
                                    <small style={{ color: 'red', display: 'block', marginTop: '5px' }}>
                                        {cpfCnpjErrors.cpfTrab}
                                    </small>
                                )}
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>Processo: *</label>
                                <input
                                    type="text"
                                    name="processo"
                                    value={formData.processo}
                                    onChange={handleInputChange}
                                    required
                                    style={{ width: '100%', padding: '8px' }}
                                />
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>Tipo: *</label>
                                <select
                                    name="tipo"
                                    value={formData.tipo}
                                    onChange={handleInputChange}
                                    required
                                    style={{ width: '100%', padding: '8px' }}
                                >
                                    <option value="E">E - Envio</option>
                                    <option value="R">R - Retorno</option>
                                    <option value="D">D - Deleção</option>
                                    <option value="C">C - Consolidado</option>
                                </select>
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>Nº Recibo:</label>
                                <input
                                    type="text"
                                    name="nrorecibo"
                                    value={formData.nrorecibo}
                                    onChange={handleInputChange}
                                    style={{ width: '100%', padding: '8px' }}
                                />
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>Data Envio:</label>
                                <input
                                    type="datetime-local"
                                    name="dtenvio"
                                    value={formData.dtenvio}
                                    onChange={handleInputChange}
                                    style={{ width: '100%', padding: '8px' }}
                                />
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>Data Recepção:</label>
                                <input
                                    type="datetime-local"
                                    name="dtrecep"
                                    value={formData.dtrecep}
                                    onChange={handleInputChange}
                                    style={{ width: '100%', padding: '8px' }}
                                />
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>Status: *</label>
                                <select
                                    name="status"
                                    value={formData.status}
                                    onChange={handleInputChange}
                                    required
                                    style={{ width: '100%', padding: '8px' }}
                                >
                                    <option value="S">S - Sucesso</option>
                                    <option value="R">R - Rejeição</option>
                                </select>
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>Ocorrências:</label>
                                <textarea
                                    name="ocorr"
                                    value={formData.ocorr}
                                    onChange={handleInputChange}
                                    rows="3"
                                    maxLength="300"
                                    style={{ width: '100%', padding: '8px', resize: 'vertical' }}
                                />
                                <small style={{ color: '#666' }}>{formData.ocorr.length}/300 caracteres</small>
                            </div>
                            <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                                <button
                                    type="button"
                                    onClick={() => setShowAddModal(false)}
                                    className="gradient-button delete-button"
                                >
                                    Cancelar
                                </button>
                                <button
                                    type="submit"
                                    className="gradient-button"
                                    style={{ background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}
                                >
                                    {editingId ? 'Atualizar' : 'Salvar'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Modal de Gerar XML */}
            {showXmlModal && (
                <div className="repos-modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowXmlModal(false); }}>
                    <div className="repos-modal wide xml-modal">
                        <div className="repos-modal-header">
                            <div className="repos-modal-header-left">
                                <div className="repos-modal-icon">📄</div>
                                <h2 className="repos-modal-title">Gerar XML S-2501</h2>
                            </div>
                            <button className="repos-modal-close" onClick={() => setShowXmlModal(false)}>✖</button>
                        </div>
                        <div className="repos-modal-body" style={{ overflowY: 'auto', overflowX: 'auto' }}>
                            <p className="repos-modal-description">
                                Selecione o trabalhador (CPF) para carregar automaticamente seus processos.
                            </p>
                            <form onSubmit={handleXmlSubmit}>
                            {/* Info: Assinante herdado do S-2500 */}
                            <div style={{
                                backgroundColor: '#E8F5E9',
                                padding: '12px 16px',
                                borderRadius: '8px',
                                marginBottom: '16px',
                                border: '1px solid #A5D6A7',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '10px'
                            }}>
                                <span style={{ fontSize: '18px' }}>🔑</span>
                                <div style={{ fontSize: '13px', color: '#2E7D32' }}>
                                    <strong>Assinante do XML</strong> — herdado automaticamente do S-2500 já enviado.
                                </div>
                            </div>
                            
                            {/* Campo de busca de CPF com autocomplete */}
                            <div style={{ marginBottom: '15px', position: 'relative' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    CPF do Trabalhador: * 🔍
                                </label>
                                <input
                                    type="text"
                                    value={s2501CpfSearchTerm}
                                    onChange={(e) => handleS2501CpfSearch(e.target.value)}
                                    onFocus={() => setShowS2501CpfDropdown(true)}
                                    placeholder="Digite para buscar CPF..."
                                    style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                    maxLength="11"
                                />
                                {showS2501CpfDropdown && availableWorkers.filter(w => 
                                    w.cpfTrab.includes(s2501CpfSearchTerm)
                                ).length > 0 && (
                                    <div style={{
                                        position: 'absolute',
                                        top: '100%',
                                        left: 0,
                                        right: 0,
                                        backgroundColor: 'white',
                                        border: '1px solid #ccc',
                                        borderRadius: '4px',
                                        maxHeight: '200px',
                                        overflowY: 'auto',
                                        zIndex: 1000,
                                        boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
                                    }}>
                                        {availableWorkers
                                            .filter(w => w.cpfTrab.includes(s2501CpfSearchTerm))
                                            .map(worker => (
                                                <div
                                                    key={worker.cpfTrab}
                                                    onClick={() => handleS2501SelectCpf(worker.cpfTrab)}
                                                    style={{
                                                        padding: '10px',
                                                        cursor: 'pointer',
                                                        borderBottom: '1px solid #eee'
                                                    }}
                                                    onMouseEnter={(e) => e.target.style.backgroundColor = '#f5f5f5'}
                                                    onMouseLeave={(e) => e.target.style.backgroundColor = 'white'}
                                                >
                                                    {formatCPF(worker.cpfTrab)} {worker.observacao ? `- ${worker.observacao}` : ''}
                                                </div>
                                            ))
                                        }
                                    </div>
                                )}
                                {xmlFormData.cpfTrab && (
                                    <small style={{ color: '#2196F3', fontSize: '12px', display: 'block', marginTop: '5px', fontWeight: '500' }}>
                                        ✅ CPF selecionado: {formatCPF(xmlFormData.cpfTrab)}
                                    </small>
                                )}
                            </div>
                            <div style={{ marginBottom: '20px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Número do Processo: *
                                </label>
                                <select
                                    name="processo"
                                    value={xmlFormData.processo}
                                    onChange={handleXmlFormChange}
                                    required
                                    disabled={!xmlFormData.cpfTrab}
                                    style={{ 
                                        width: '100%', 
                                        padding: '10px', 
                                        fontSize: '14px',
                                        backgroundColor: !xmlFormData.cpfTrab ? '#f5f5f5' : (availableProcesses.length === 1 ? '#E3F2FD' : 'white'),
                                        cursor: !xmlFormData.cpfTrab ? 'not-allowed' : 'pointer',
                                        borderLeft: availableProcesses.length === 1 ? '4px solid #2196F3' : '1px solid #ccc'
                                    }}
                                >
                                    <option value="">
                                        {!xmlFormData.cpfTrab ? '-- Selecione um CPF primeiro --' : '-- Selecione um processo --'}
                                    </option>
                                    {availableProcesses.map((process) => (
                                        <option key={process.nrProc} value={process.nrProc}>
                                            {formatProcesso(process.nrProc)} {process.tpProc ? `(Tipo: ${process.tpProc})` : ''}
                                        </option>
                                    ))}
                                </select>
                                {xmlFormData.cpfTrab && availableProcesses.length === 0 && (
                                    <small style={{ color: '#FF9800', display: 'block', marginTop: '5px', fontWeight: '500' }}>
                                        ⚠️ Nenhum processo encontrado para este CPF
                                    </small>
                                )}
                                {availableProcesses.length === 1 && (
                                    <small style={{ color: '#2196F3', display: 'block', marginTop: '5px', fontWeight: '500' }}>
                                        ✅ Processo único selecionado automaticamente
                                    </small>
                                )}
                                {availableProcesses.length > 1 && (
                                    <small style={{ color: '#666', display: 'block', marginTop: '5px' }}>
                                        {availableProcesses.length} processo(s) disponível(is)
                                    </small>
                                )}
                            </div>
                            
                            {/* Aviso informativo */}
                            <div style={{
                                backgroundColor: '#E3F2FD',
                                padding: '15px',
                                borderRadius: '8px',
                                marginBottom: '20px',
                                border: '2px solid #2196F3'
                            }}>
                                <h4 style={{ margin: '0 0 10px 0', color: '#1565C0', fontSize: '14px' }}>
                                    💡 Como funciona
                                </h4>
                                <ul style={{ margin: '5px 0', paddingLeft: '20px', fontSize: '13px', color: '#555' }}>
                                    <li>Selecione o CPF do trabalhador</li>
                                    <li>Os processos serão carregados automaticamente</li>
                                    <li>Se houver apenas um processo, será selecionado automaticamente</li>
                                </ul>
                            </div>
                            
                                <div className="repos-modal-footer">
                                    <button
                                        type="button"
                                        onClick={() => setShowXmlModal(false)}
                                        className="gradient-button delete-button"
                                        disabled={loading}
                                    >
                                        Cancelar
                                    </button>
                                    <button
                                        type="submit"
                                        className="gradient-button"
                                        style={{ background: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)' }}
                                        disabled={loading}
                                    >
                                        {loading ? 'Gerando...' : '📄 Gerar XML'}
                                    </button>
                                </div>
                            </form>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal de Gerar XML S-3500 - Exclusão */}
            {showS3500Modal && (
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
                        maxWidth: '600px',
                        width: '90%',
                        maxHeight: '90vh',
                        overflowY: 'auto'
                    }}>
                        <h3 style={{ color: '#FF5722', marginBottom: '10px' }}>🗑️ Gerar XML S-3500 - Exclusão de Eventos</h3>
                        <p style={{ color: '#666', fontSize: '14px', marginBottom: '20px' }}>
                            Preencha os dados para gerar o XML de exclusão de um evento eSocial.
                        </p>

                        {/* Seletor de Assinante */}
                        <AssinanteSelector 
                            onChange={setS3500AssinanteData}
                            value={s3500AssinanteData}
                        />

                        <form onSubmit={handleS3500Submit}>
                            {/* Tipo de Evento */}
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Tipo de Evento a Excluir: *
                                </label>
                                <select
                                    name="tp_evento"
                                    value={s3500FormData.tp_evento}
                                    onChange={handleS3500FormChange}
                                    required
                                    style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                >
                                    <option value="S-2500">S-2500 - Processo Trabalhista</option>
                                    <option value="S-2501">S-2501 - Tributos Decorrentes de Processo Trabalhista</option>
                                    <option value="S-2555">S-2555 - Tributos Devidos pela Justiça do Trabalho</option>
                                </select>
                            </div>

                            {/* CPF e botão de buscar */}
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    CPF do Trabalhador: {s3500FormData.tp_evento === 'S-2500' && '*'}
                                </label>
                                <div style={{ display: 'flex', gap: '10px' }}>
                                    <input
                                        type="text"
                                        name="cpf_trab"
                                        value={s3500FormData.cpf_trab}
                                        onChange={handleS3500FormChange}
                                        placeholder="000.000.000-00"
                                        style={{ flex: 1, padding: '10px', fontSize: '14px' }}
                                        required={s3500FormData.tp_evento === 'S-2500'}
                                    />
                                    <button
                                        type="button"
                                        onClick={handleBuscarUltimoRecibo}
                                        className="gradient-button"
                                        style={{ padding: '10px 20px', fontSize: '14px', whiteSpace: 'nowrap' }}
                                        disabled={loading}
                                    >
                                        🔍 Buscar Último Recibo
                                    </button>
                                </div>
                                <small style={{ color: '#666', display: 'block', marginTop: '5px' }}>
                                    Digite o CPF e clique em "Buscar Último Recibo" para preencher automaticamente os dados.
                                </small>
                            </div>

                            {/* Número do Recibo */}
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Número do Recibo (a excluir): *
                                </label>
                                <input
                                    type="text"
                                    name="nr_rec_evt"
                                    value={s3500FormData.nr_rec_evt}
                                    onChange={handleS3500FormChange}
                                    placeholder="1.1.0000000000000000000"
                                    required
                                    style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                    maxLength="23"
                                />
                            </div>

                            {/* Número do Processo */}
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Número do Processo: *
                                </label>
                                <input
                                    type="text"
                                    name="nr_proc_trab"
                                    value={s3500FormData.nr_proc_trab}
                                    onChange={handleS3500FormChange}
                                    placeholder="00000000000000000000"
                                    required
                                    style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                    maxLength="20"
                                />
                            </div>

                            {/* Período de Apuração (obrigatório para S-2501 e S-2555) */}
                            {(s3500FormData.tp_evento === 'S-2501' || s3500FormData.tp_evento === 'S-2555') && (
                                <div style={{ marginBottom: '15px' }}>
                                    <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                        Período de Apuração (YYYY-MM): *
                                    </label>
                                    <input
                                        type="text"
                                        name="per_apur_pgto"
                                        value={s3500FormData.per_apur_pgto}
                                        onChange={handleS3500FormChange}
                                        placeholder="2023-08"
                                        required={s3500FormData.tp_evento === 'S-2501' || s3500FormData.tp_evento === 'S-2555'}
                                        style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                        maxLength="7"
                                    />
                                </div>
                            )}

                            {/* Identificador Sequencial (opcional para S-2501) */}
                            {s3500FormData.tp_evento === 'S-2501' && (
                                <div style={{ marginBottom: '15px' }}>
                                    <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                        Identificador Sequencial (opcional):
                                    </label>
                                    <input
                                        type="number"
                                        name="ide_seq_proc"
                                        value={s3500FormData.ide_seq_proc}
                                        onChange={handleS3500FormChange}
                                        placeholder="1"
                                        min="1"
                                        max="999"
                                        style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                    />
                                    <small style={{ color: '#666', display: 'block', marginTop: '5px' }}>
                                        Usar apenas se o evento original teve múltiplos envios para o mesmo período.
                                    </small>
                                </div>
                            )}

                            {/* Informação do último recibo encontrado */}
                            {lastRecibo && (
                                <div style={{ 
                                    marginBottom: '20px', 
                                    padding: '15px', 
                                    backgroundColor: '#e8f5e9', 
                                    borderRadius: '8px',
                                    border: '2px solid #4CAF50'
                                }}>
                                    <h4 style={{ margin: '0 0 10px 0', color: '#2e7d32' }}>✅ Último Recibo Encontrado</h4>
                                    <div style={{ fontSize: '14px', color: '#333' }}>
                                        <p style={{ margin: '5px 0' }}><strong>Recibo:</strong> {lastRecibo.nrorecibo}</p>
                                        <p style={{ margin: '5px 0' }}><strong>Processo:</strong> {lastRecibo.processo || 'N/A'}</p>
                                        <p style={{ margin: '5px 0' }}><strong>Data:</strong> {new Date(lastRecibo.dtenvio).toLocaleString('pt-BR')}</p>
                                        <p style={{ margin: '5px 0' }}><strong>Tipo Evento:</strong> {lastRecibo.tipo_evento || 'N/A'}</p>
                                    </div>
                                </div>
                            )}

                            <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                                <button
                                    type="button"
                                    onClick={() => setShowS3500Modal(false)}
                                    className="gradient-button delete-button"
                                    disabled={loading}
                                >
                                    Cancelar
                                </button>
                                <button
                                    type="submit"
                                    className="gradient-button"
                                    style={{ background: 'linear-gradient(135deg, #FF5722 0%, #E64A19 100%)' }}
                                    disabled={loading}
                                >
                                    {loading ? 'Gerando...' : '🗑️ Gerar XML S-3500'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Modal S-2555 - Consolidação de Informações de Tributos */}
            {showS2555Modal && (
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
                        borderRadius: '12px',
                        width: '90%',
                        maxWidth: '600px',
                        maxHeight: '90vh',
                        overflowY: 'auto',
                        boxShadow: '0 4px 20px rgba(0,0,0,0.15)'
                    }}>
                        <h3 style={{ 
                            marginTop: 0, 
                            marginBottom: '20px',
                            color: '#9C27B0',
                            fontSize: '20px',
                            borderBottom: '2px solid #9C27B0',
                            paddingBottom: '10px'
                        }}>
                            📊 Gerar XML S-2555 - Consolidação de Tributos
                        </h3>
                        
                        <form onSubmit={(e) => { e.preventDefault(); handleGenerateS2555(); }}>
                            {/* Campo de busca de CPF com autocomplete */}
                            <div style={{ marginBottom: '15px', position: 'relative' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    CPF do Trabalhador: * 🔍
                                </label>
                                <input
                                    type="text"
                                    value={s2555CpfSearchTerm}
                                    onChange={(e) => handleS2555CpfSearch(e.target.value)}
                                    onFocus={() => setS2555ShowCpfDropdown(true)}
                                    placeholder="Digite para buscar CPF..."
                                    style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                    maxLength="11"
                                />
                                {s2555ShowCpfDropdown && s2555CpfOptions.filter(cpf => 
                                    cpf.includes(s2555CpfSearchTerm)
                                ).length > 0 && (
                                    <div style={{
                                        position: 'absolute',
                                        top: '100%',
                                        left: 0,
                                        right: 0,
                                        backgroundColor: 'white',
                                        border: '1px solid #ccc',
                                        borderRadius: '4px',
                                        maxHeight: '200px',
                                        overflowY: 'auto',
                                        zIndex: 1000,
                                        boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
                                    }}>
                                        {s2555CpfOptions
                                            .filter(cpf => cpf.includes(s2555CpfSearchTerm))
                                            .map(cpf => (
                                                <div
                                                    key={cpf}
                                                    onClick={() => handleS2555SelectCpf(cpf)}
                                                    style={{
                                                        padding: '10px',
                                                        cursor: 'pointer',
                                                        borderBottom: '1px solid #eee',
                                                        ':hover': { backgroundColor: '#f5f5f5' }
                                                    }}
                                                    onMouseEnter={(e) => e.target.style.backgroundColor = '#f5f5f5'}
                                                    onMouseLeave={(e) => e.target.style.backgroundColor = 'white'}
                                                >
                                                    {formatCPF(cpf)}
                                                </div>
                                            ))
                                        }
                                    </div>
                                )}
                                <small style={{ color: '#666', fontSize: '12px', display: 'block', marginTop: '5px' }}>
                                    {s2555FormData.cpf_trab && `✅ CPF selecionado: ${formatCPF(s2555FormData.cpf_trab)}`}
                                </small>
                            </div>

                            {/* Dropdown de processos (aparece após selecionar CPF) */}
                            {s2555ProcessoOptions.length > 0 && (
                                <div style={{ marginBottom: '15px' }}>
                                    <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                        Selecione o Processo: *
                                    </label>
                                    <select
                                        value={s2555FormData.processo}
                                        onChange={(e) => {
                                            const processo = e.target.value;
                                            const processoData = s2555ProcessoOptions.find(p => p.processo === processo);
                                            if (processoData) {
                                                handleS2555SelectProcesso(processo, processoData.cnpj, processoData.dtenvio);
                                            }
                                        }}
                                        style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                        required
                                    >
                                        <option value="">-- Selecione um processo --</option>
                                        {s2555ProcessoOptions.map((p, idx) => (
                                            <option key={idx} value={p.processo}>
                                                {formatProcesso(p.processo)} {p.cnpj && `(CNPJ: ${formatCNPJ(p.cnpj)})`}
                                            </option>
                                        ))}
                                    </select>
                                </div>
                            )}

                            {/* Número do Processo (somente leitura se selecionado da lista) */}
                            {s2555FormData.processo && (
                                <div style={{ marginBottom: '15px' }}>
                                    <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                        Número do Processo: *
                                    </label>
                                    <input
                                        type="text"
                                        value={formatProcesso(s2555FormData.processo)}
                                        readOnly
                                        style={{ 
                                            width: '100%', 
                                            padding: '10px', 
                                            fontSize: '14px',
                                            backgroundColor: '#f5f5f5',
                                            cursor: 'not-allowed',
                                            color: '#333',
                                            fontWeight: '500'
                                        }}
                                    />
                                </div>
                            )}

                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Período de Apuração do Pagamento (MM/AAAA): *
                                </label>
                                <input
                                    type="text"
                                    name="per_apur_pgto"
                                    value={(() => {
                                        if (!s2555FormData.per_apur_pgto) return '';
                                        // Se está no formato YYYY-MM, converter para MM/YYYY
                                        if (s2555FormData.per_apur_pgto.includes('-')) {
                                            const [ano, mes] = s2555FormData.per_apur_pgto.split('-');
                                            return `${mes}/${ano}`;
                                        }
                                        // Caso contrário, formatar normalmente
                                        return formatPeriodo(s2555FormData.per_apur_pgto);
                                    })()}
                                    onChange={(e) => {
                                        const formatted = formatPeriodo(e.target.value);
                                        const numbers = unformatValue(formatted);
                                        if (numbers.length === 6) {
                                            const mes = numbers.slice(0, 2);
                                            const ano = numbers.slice(2, 6);
                                            handleS2555FormChange({ 
                                                target: { 
                                                    name: 'per_apur_pgto', 
                                                    value: `${ano}-${mes}` 
                                                } 
                                            });
                                        } else {
                                            handleS2555FormChange({ 
                                                target: { 
                                                    name: 'per_apur_pgto', 
                                                    value: formatted 
                                                } 
                                            });
                                        }
                                    }}
                                    placeholder="11/2025"
                                    required
                                    style={{ 
                                        width: '100%', 
                                        padding: '10px', 
                                        fontSize: '14px',
                                        backgroundColor: s2555FormData.processo ? '#FFF9C4' : 'white',
                                        borderLeft: s2555FormData.processo ? '4px solid #F9A825' : '1px solid #ccc',
                                        fontWeight: s2555FormData.processo ? '500' : 'normal'
                                    }}
                                    maxLength="7"
                                />
                                <small style={{ color: s2555FormData.processo ? '#F57C00' : '#666', fontSize: '12px', fontWeight: s2555FormData.processo ? '500' : 'normal' }}>
                                    {s2555FormData.processo ? 
                                        '📅 Período carregado do cadastro original' : 
                                        'Mês/ano em que é devida a obrigação de pagar a parcela'
                                    }
                                </small>
                            </div>

                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Tipo de Inscrição do Empregador: *
                                </label>
                                <select
                                    name="tp_insc"
                                    value={s2555FormData.tp_insc}
                                    onChange={handleS2555FormChange}
                                    required
                                    disabled={s2555FormData.processo !== ''}
                                    style={{ 
                                        width: '100%', 
                                        padding: '10px', 
                                        fontSize: '14px',
                                        backgroundColor: s2555FormData.processo !== '' ? '#f5f5f5' : 'white',
                                        cursor: s2555FormData.processo !== '' ? 'not-allowed' : 'pointer'
                                    }}
                                >
                                    <option value="1">1 - CNPJ</option>
                                    <option value="2">2 - CPF</option>
                                </select>
                                {s2555FormData.processo !== '' && (
                                    <small style={{ color: '#666', fontSize: '12px', display: 'block', marginTop: '5px' }}>
                                        ✅ Preenchido automaticamente
                                    </small>
                                )}
                            </div>

                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Número de Inscrição do Empregador (CNPJ/CPF): *
                                </label>
                                <input
                                    type="text"
                                    name="nr_insc"
                                    value={s2555FormData.nr_insc ? 
                                        (s2555FormData.tp_insc === '1' ? formatCNPJ(s2555FormData.nr_insc) : formatCPF(s2555FormData.nr_insc))
                                        : ''
                                    }
                                    onChange={(e) => {
                                        const formatted = s2555FormData.tp_insc === '1' ? 
                                            formatCNPJ(e.target.value) : 
                                            formatCPF(e.target.value);
                                        handleS2555FormChange({ 
                                            target: { 
                                                name: 'nr_insc', 
                                                value: unformatValue(formatted)
                                            } 
                                        });
                                    }}
                                    placeholder={s2555FormData.tp_insc === '1' ? '00.000.000/0000-00' : '000.000.000-00'}
                                    required
                                    readOnly={s2555FormData.processo !== ''}
                                    style={{ 
                                        width: '100%', 
                                        padding: '10px', 
                                        fontSize: '14px',
                                        backgroundColor: s2555FormData.processo !== '' ? '#f5f5f5' : 'white',
                                        cursor: s2555FormData.processo !== '' ? 'not-allowed' : 'text',
                                        fontWeight: s2555FormData.processo !== '' ? '500' : 'normal'
                                    }}
                                    maxLength={s2555FormData.tp_insc === '1' ? '18' : '14'}
                                />
                                {s2555FormData.processo !== '' && (
                                    <small style={{ color: '#666', fontSize: '12px', display: 'block', marginTop: '5px' }}>
                                        ✅ Preenchido automaticamente
                                    </small>
                                )}
                            </div>

                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                                    Ambiente: *
                                </label>
                                <select
                                    name="tp_amb"
                                    value={s2555FormData.tp_amb}
                                    onChange={handleS2555FormChange}
                                    required
                                    style={{ width: '100%', padding: '10px', fontSize: '14px' }}
                                >
                                    <option value="1">1 - Produção</option>
                                    <option value="2">2 - Homologação</option>
                                </select>
                            </div>

                            {/* Aviso informativo com destaque para busca automática */}
                            <div style={{
                                backgroundColor: '#E1F5FE',
                                padding: '15px',
                                borderRadius: '8px',
                                marginBottom: '20px',
                                border: '2px solid #0288D1'
                            }}>
                                <h4 style={{ margin: '0 0 10px 0', color: '#01579B', fontSize: '14px' }}>
                                    💡 Como funciona
                                </h4>
                                <ul style={{ margin: '5px 0', paddingLeft: '20px', fontSize: '13px', color: '#555' }}>
                                    <li>Digite o CPF e selecione da lista</li>
                                    <li>Os processos relacionados serão carregados automaticamente</li>
                                    <li>Selecione o processo desejado</li>
                                    <li>CNPJ e período serão preenchidos automaticamente</li>
                                </ul>
                            </div>

                            <div style={{
                                backgroundColor: '#f5f5f5',
                                padding: '15px',
                                borderRadius: '8px',
                                marginBottom: '20px',
                                border: '1px solid #9C27B0'
                            }}>
                                <h4 style={{ margin: '0 0 10px 0', color: '#7B1FA2', fontSize: '14px' }}>
                                    ℹ️ Sobre o S-2555
                                </h4>
                                <p style={{ margin: '5px 0', fontSize: '13px', color: '#555' }}>
                                    Este evento solicita a consolidação das informações de tributos 
                                    decorrentes de processo trabalhista, gerando o retorno S-5501 
                                    com os totalizadores de contribuições e IRRF.
                                </p>
                            </div>

                            <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                                <button
                                    type="button"
                                    onClick={() => setShowS2555Modal(false)}
                                    className="gradient-button delete-button"
                                    disabled={loading}
                                >
                                    Cancelar
                                </button>
                                <button
                                    type="submit"
                                    className="gradient-button"
                                    style={{ background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)' }}
                                    disabled={loading}
                                >
                                    {loading ? 'Gerando...' : '📊 Gerar XML S-2555'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Modal de Preview XML */}
            {showXmlPreview && (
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
                        maxWidth: '900px',
                        width: '90%',
                        maxHeight: '90vh',
                        display: 'flex',
                        flexDirection: 'column'
                    }}>
                        <h3>👁️ Visualizar XML</h3>
                        <div style={{
                            flex: 1,
                            overflowY: 'auto',
                            backgroundColor: '#f5f5f5',
                            padding: '15px',
                            borderRadius: '4px',
                            marginTop: '15px',
                            marginBottom: '15px',
                            fontFamily: 'monospace',
                            fontSize: '12px',
                            whiteSpace: 'pre-wrap',
                            wordBreak: 'break-all'
                        }}>
                            {xmlPreviewContent}
                        </div>
                        <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                            <button
                                onClick={() => setShowXmlPreview(false)}
                                className="gradient-button"
                            >
                                Fechar
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal de Assinatura Digital */}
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
                        <h3>🔏 Assinar XML Digitalmente</h3>
                        <p style={{ color: '#666', fontSize: '14px', marginBottom: '20px' }}>
                            O XML será assinado digitalmente usando o certificado importado.
                            A senha já foi validada na importação do certificado.
                        </p>
                        <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
                            <button
                                onClick={() => setShowSignModal(false)}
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

            {/* Modal de Envio para eSocial */}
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
                        <h3>📤 Enviar para eSocial</h3>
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
                                onClick={() => setShowSendModal(false)}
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

            {/* Modal de Visualização S-5501 */}
            {showS5501Modal && (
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
                    zIndex: 1000,
                    overflow: 'auto',
                    padding: '20px'
                }}>
                    {s5501Loading || !s5501Data || !s5501Data.resumo ? (
                        <div style={{
                            backgroundColor: 'white',
                            padding: '50px',
                            borderRadius: '8px',
                            textAlign: 'center'
                        }}>
                            <h3>⏳ Carregando dados S-5501...</h3>
                            <p style={{ color: '#666' }}>Aguarde enquanto processamos as informações.</p>
                        </div>
                    ) : (
                        <div style={{
                            backgroundColor: 'white',
                            padding: '30px',
                            borderRadius: '8px',
                            maxWidth: '1200px',
                            width: '95%',
                            maxHeight: '90vh',
                            overflow: 'auto'
                        }}>
                        <div style={{ marginBottom: '20px' }}>
                            <h3 style={{ margin: 0, marginBottom: '10px' }}>📊 Retorno S-5501 - Tributos Processo Trabalhista</h3>
                            <div style={{ 
                                backgroundColor: '#f5f5f5', 
                                padding: '15px', 
                                borderRadius: '6px',
                                display: 'grid',
                                gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                                gap: '15px'
                            }}>
                                <div>
                                    <strong>📋 Processo:</strong><br/>
                                    <span style={{ fontSize: '14px' }}>{s5501Data.resumo.nr_proc_trab || '-'}</span>
                                </div>
                                <div>
                                    <strong>🧾 Recibo Base:</strong><br/>
                                    <span style={{ fontSize: '14px' }}>{s5501Data.resumo.nr_recibo_arquivo_base || '-'}</span>
                                </div>
                                <div>
                                    <strong>📅 Período Apuração:</strong><br/>
                                    <span style={{ fontSize: '14px' }}>{formatPeriod(s5501Data.resumo.per_apur)}</span>
                                </div>
                                <div>
                                    <strong>📊 Total Períodos:</strong><br/>
                                    <span style={{ fontSize: '16px', fontWeight: 'bold', color: '#2196F3' }}>{s5501Data.resumo.total_periodos || 0}</span>
                                </div>
                                <div>
                                    <strong>💰 Total Contribuições:</strong><br/>
                                    <span style={{ fontSize: '16px', fontWeight: 'bold', color: '#4CAF50' }}>{s5501Data.resumo.total_contribuicoes || 0}</span>
                                </div>
                                <div>
                                    <strong>💵 Valor Total Contrib:</strong><br/>
                                    <span style={{ fontSize: '16px', fontWeight: 'bold', color: '#FF9800' }}>{formatCurrency(s5501Data.resumo.valor_total_contrib)}</span>
                                </div>
                                {s5501Data.resumo.total_irrf > 0 && (
                                    <>
                                        <div>
                                            <strong>📄 Total IRRF:</strong><br/>
                                            <span style={{ fontSize: '16px', fontWeight: 'bold', color: '#9C27B0' }}>{s5501Data.resumo.total_irrf}</span>
                                        </div>
                                        <div>
                                            <strong>💵 Valor Total IRRF:</strong><br/>
                                            <span style={{ fontSize: '16px', fontWeight: 'bold', color: '#E91E63' }}>{formatCurrency(s5501Data.resumo.valor_total_irrf)}</span>
                                        </div>
                                    </>
                                )}
                                <div>
                                    <strong>💸 Valor Total Geral:</strong><br/>
                                    <span style={{ fontSize: '18px', fontWeight: 'bold', color: '#F44336' }}>{formatCurrency(s5501Data.resumo.valor_total)}</span>
                                </div>
                            </div>
                        </div>

                        {/* Seção IRRF Global */}
                        {s5501Data.irrf && s5501Data.irrf.length > 0 && (
                            <div style={{ marginTop: '25px', marginBottom: '15px' }}>
                                <h4 style={{ marginBottom: '15px' }}>📄 IRRF - Imposto de Renda Retido na Fonte</h4>
                                {s5501Data.irrf.map((ir, idx) => (
                                    <div key={idx} style={{
                                        border: '1px solid #e0e0e0',
                                        borderRadius: '6px',
                                        overflow: 'hidden',
                                        backgroundColor: '#f3e5f5',
                                        marginBottom: idx < s5501Data.irrf.length - 1 ? '15px' : '0'
                                    }}>
                                        {/* Cabeçalho Principal */}
                                        <div style={{
                                            backgroundColor: '#9C27B0',
                                            color: 'white',
                                            padding: '12px 15px',
                                            fontWeight: 'bold',
                                            fontSize: '14px'
                                        }}>
                                            Código CR: {ir.tp_cr} | Valor Total: {formatCurrency(ir.vr_cr)}
                                        </div>

                                        {/* InfoIR - Informações de Imposto de Renda */}
                                        {(ir.vr_juros_mora || ir.vr_juros_mora_13 || ir.vr_prev_oficial || 
                                          ir.vr_prev_oficial_13 || ir.vr_rend_trib) && (
                                            <div style={{ padding: '15px', borderBottom: '1px solid #e0e0e0' }}>
                                                <h5 style={{ 
                                                    margin: '0 0 12px 0', 
                                                    color: '#7B1FA2',
                                                    fontSize: '13px',
                                                    fontWeight: 'bold'
                                                }}>
                                                    💰 Informações de Imposto de Renda
                                                </h5>
                                                <table style={{
                                                    width: '100%',
                                                    fontSize: '12px',
                                                    borderCollapse: 'collapse'
                                                }}>
                                                    <tbody>
                                                        {ir.vr_juros_mora && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Juros de Mora:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {formatCurrency(ir.vr_juros_mora)}
                                                                </td>
                                                            </tr>
                                                        )}
                                                        {ir.vr_juros_mora_13 && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Juros de Mora 13º:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {formatCurrency(ir.vr_juros_mora_13)}
                                                                </td>
                                                            </tr>
                                                        )}
                                                        {ir.vr_prev_oficial && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Previdência Oficial:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {formatCurrency(ir.vr_prev_oficial)}
                                                                </td>
                                                            </tr>
                                                        )}
                                                        {ir.vr_prev_oficial_13 && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Previdência Oficial 13º:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {formatCurrency(ir.vr_prev_oficial_13)}
                                                                </td>
                                                            </tr>
                                                        )}
                                                        {ir.vr_rend_trib && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Rendimento Tributável:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {formatCurrency(ir.vr_rend_trib)}
                                                                </td>
                                                            </tr>
                                                        )}
                                                    </tbody>
                                                </table>
                                            </div>
                                        )}

                                        {/* InfoRRA - Informações de RRA */}
                                        {(ir.desc_rra || ir.qtd_meses_rra || ir.vlr_desp_advogados || ir.vlr_desp_custas) && (
                                            <div style={{ padding: '15px' }}>
                                                <h5 style={{ 
                                                    margin: '0 0 12px 0', 
                                                    color: '#7B1FA2',
                                                    fontSize: '13px',
                                                    fontWeight: 'bold'
                                                }}>
                                                    📋 Informações de RRA (Rendimentos Recebidos Acumuladamente)
                                                </h5>
                                                <table style={{
                                                    width: '100%',
                                                    fontSize: '12px',
                                                    borderCollapse: 'collapse'
                                                }}>
                                                    <tbody>
                                                        {ir.desc_rra && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Descrição:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {ir.desc_rra}
                                                                </td>
                                                            </tr>
                                                        )}
                                                        {ir.qtd_meses_rra && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Quantidade de Meses:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {ir.qtd_meses_rra} meses
                                                                </td>
                                                            </tr>
                                                        )}
                                                        {ir.vlr_desp_advogados && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Despesas com Advogados:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {formatCurrency(ir.vlr_desp_advogados)}
                                                                </td>
                                                            </tr>
                                                        )}
                                                        {ir.vlr_desp_custas && (
                                                            <tr>
                                                                <td style={{ padding: '6px 0', color: '#555' }}>
                                                                    Despesas com Custas Judiciais:
                                                                </td>
                                                                <td style={{ 
                                                                    padding: '6px 0', 
                                                                    textAlign: 'right', 
                                                                    fontWeight: 'bold',
                                                                    color: '#7B1FA2'
                                                                }}>
                                                                    {formatCurrency(ir.vlr_desp_custas)}
                                                                </td>
                                                            </tr>
                                                        )}
                                                    </tbody>
                                                </table>
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>
                        )}

                        <h4 style={{ marginTop: '25px', marginBottom: '15px' }}>📋 Detalhamento por Período</h4>
                        {s5501Data.tributos && s5501Data.tributos.length > 0 ? (
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                                {s5501Data.tributos.map((tributo, index) => (
                                    <div key={index} style={{
                                        border: '1px solid #e0e0e0',
                                        borderRadius: '6px',
                                        overflow: 'hidden'
                                    }}>
                                        <div style={{
                                            backgroundColor: '#2196F3',
                                            color: 'white',
                                            padding: '10px 15px',
                                            fontWeight: 'bold',
                                            display: 'flex',
                                            justifyContent: 'space-between',
                                            alignItems: 'center'
                                        }}>
                                            <span>📅 Período: {formatPeriod(tributo.per_ref)}</span>
                                            <span style={{ fontSize: '14px' }}>
                                                {tributo.contribuicoes?.length || 0} contribuições
                                            </span>
                                        </div>
                                        
                                        {/* Tabela de Contribuições */}
                                        {tributo.contribuicoes && tributo.contribuicoes.length > 0 && (
                                            <div style={{ padding: '15px' }}>
                                                <h5 style={{ margin: '0 0 10px 0', color: '#4CAF50' }}>💰 Contribuições Previdenciárias</h5>
                                                <table style={{
                                                    width: '100%',
                                                    borderCollapse: 'collapse',
                                                    fontSize: '13px'
                                                }}>
                                                    <thead>
                                                        <tr style={{ backgroundColor: '#f5f5f5' }}>
                                                            <th style={{ padding: '8px', textAlign: 'left', borderBottom: '2px solid #ddd' }}>Código CR</th>
                                                            <th style={{ padding: '8px', textAlign: 'right', borderBottom: '2px solid #ddd' }}>Valor</th>
                                                        </tr>
                                                    </thead>
                                                    <tbody>
                                                        {tributo.contribuicoes.map((contrib, cidx) => (
                                                            <tr key={cidx} style={{ borderBottom: '1px solid #eee' }}>
                                                                <td style={{ padding: '8px' }}>{contrib.tp_cr}</td>
                                                                <td style={{ padding: '8px', textAlign: 'right', fontWeight: 'bold', color: '#4CAF50' }}>
                                                                    {formatCurrency(contrib.vr_cr)}
                                                                </td>
                                                            </tr>
                                                        ))}
                                                    </tbody>
                                                    <tfoot>
                                                        <tr style={{ backgroundColor: '#e8f5e9', fontWeight: 'bold' }}>
                                                            <td style={{ padding: '8px' }}>SUBTOTAL</td>
                                                            <td style={{ padding: '8px', textAlign: 'right', color: '#2E7D32' }}>
                                                                {formatCurrency(
                                                                    tributo.contribuicoes.reduce((sum, c) => sum + parseFloat(c.vr_cr), 0)
                                                                )}
                                                            </td>
                                                        </tr>
                                                    </tfoot>
                                                </table>
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div style={{ 
                                padding: '30px', 
                                textAlign: 'center', 
                                color: '#999',
                                backgroundColor: '#f9f9f9',
                                borderRadius: '6px'
                            }}>
                                Nenhum período de tributo encontrado
                            </div>
                        )}

                        <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end', marginTop: '25px' }}>
                            <button
                                onClick={() => {
                                    setShowS5501Modal(false);
                                    setS5501Data(null);
                                }}
                                className="gradient-button"
                                style={{ padding: '10px 20px' }}
                            >
                                ✖️ Fechar
                            </button>
                        </div>
                        </div>
                    )}
                </div>
            )}

            {/* Modal de Logs do Scheduler */}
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
                        padding: '30px',
                        borderRadius: '12px',
                        width: '90%',
                        maxWidth: '900px',
                        maxHeight: '85vh',
                        overflowY: 'auto',
                        boxShadow: '0 4px 20px rgba(0,0,0,0.15)'
                    }}>
                        <div style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            marginBottom: '20px',
                            borderBottom: '2px solid #673AB7',
                            paddingBottom: '10px'
                        }}>
                            <h3 style={{ 
                                margin: 0,
                                color: '#673AB7',
                                fontSize: '20px'
                            }}>
                                📋 Logs do Robô Automático S-5501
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
                                                                    {formatCPF(proc.cpf)}
                                                                </td>
                                                                <td style={{ padding: '8px', borderBottom: '1px solid #eee', fontSize: '11px' }}>
                                                                    {formatProcesso(proc.processo)}
                                                                </td>
                                                                <td style={{ padding: '8px', borderBottom: '1px solid #eee' }}>
                                                                    <span style={{
                                                                        padding: '3px 8px',
                                                                        borderRadius: '10px',
                                                                        fontSize: '11px',
                                                                        fontWeight: 'bold',
                                                                        backgroundColor: 
                                                                            proc.status === 'sucesso' ? '#4caf50' :
                                                                            proc.status === 'aguardando_s5501' ? '#ff9800' :
                                                                            proc.status === 'rejeitado' ? '#f44336' :
                                                                            '#2196F3',
                                                                        color: 'white'
                                                                    }}>
                                                                        {proc.status === 'sucesso' ? '✅' : 
                                                                         proc.status === 'aguardando_s5501' ? '⏳ aguardando s5501' :
                                                                         proc.status === 'rejeitado' ? '❌ rejeitado' :
                                                                         '🔄'} {proc.status !== 'aguardando_s5501' && proc.status !== 'rejeitado' ? proc.status : ''}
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
                                🔍 Log Técnico do Scheduler S-5501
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
                                            linha.includes('ERROR') || linha.includes('❌') ? '#f85149' :
                                            linha.includes('WARNING') || linha.includes('⚠️') ? '#d29922' :
                                            linha.includes('INFO') || linha.includes('✅') ? '#58a6ff' :
                                            linha.includes('⏳') ? '#f0883e' :
                                            '#c9d1d9'
                                    }}>
                                        {linha}
                                    </div>
                                ))
                            )}
                        </div>

                        <div style={{ 
                            marginTop: '15px',
                            padding: '10px',
                            backgroundColor: '#161b22',
                            borderRadius: '6px',
                            fontSize: '11px',
                            color: '#8b949e'
                        }}>
                            <strong>ℹ️ Dica:</strong> Exibindo as últimas 500 linhas do arquivo s5501_scheduler.log
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default ReposWebService;
