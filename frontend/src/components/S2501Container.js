import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, useSearchParams } from 'react-router-dom';
import axios from 'axios';
import MainForm from '../MainForm';
import './S2501Container.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

/**
 * S2501Container - Componente Container para S-2501
 * 
 * Responsável por:
 * 1. Detectar se está vindo do S-2500 (parâmetro from-s2500/:draftId)
 * 2. Buscar dados do S-2500 via API
 * 3. Fazer DE-PARA dos campos S-2500 → S-2501
 * 4. Adicionar campos virtuais (Razão Social, Nome, Data Nascimento)
 * 5. Passar dados pré-preenchidos para MainForm
 * 6. Controlar aba inicial via parâmetro URL (?tab=empregador|webservice)
 */
const S2501Container = () => {
    const { companyId, employeeId, draftId: fromS2500ProcessoId } = useParams();
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [s2500Data, setS2500Data] = useState(null);
    const [prefillData, setPrefillData] = useState(null);
    const [virtualFields, setVirtualFields] = useState({
        razaoSocial: '',
        nomeTrabalhador: '',
        dtNascimento: ''
    });
    
    // Ler parâmetro ?tab= da URL (empregador, webservice, calculos, tributos)
    // Se vem do S-2500, respeitar o ?tab= da URL (pode ser 'webservice' no retorno de correção)
    // Se não especificado, default é 'empregador' para primeiro preenchimento
    const initialTab = searchParams.get('tab') || 'empregador';
    console.log('📑 S2501Container - Vem do S-2500?', !!fromS2500ProcessoId);
    console.log('📑 S2501Container - Aba inicial:', initialTab);

    /**
     * Busca dados do S-2500 quando vindo via integração
     */
    useEffect(() => {
        if (fromS2500ProcessoId) {
            fetchS2500Data(fromS2500ProcessoId);
        }
    }, [fromS2500ProcessoId]);

    /**
     * Formata CNAE: 0000000 (7 dígitos sem formatação especial)
     * eSocial aceita CNAE sem máscara
     */
    const formatCNAE = (cnae) => {
        if (!cnae) return '';
        // Remove tudo que não é número
        const digits = cnae.replace(/\D/g, '');
        // CNAE tem 7 dígitos
        return digits.slice(0, 7);
    };

    /**
     * Formata Natureza Jurídica: 0000 (4 dígitos sem formatação especial)
     */
    const formatNatJur = (natJur) => {
        if (!natJur) return '';
        // Remove tudo que não é número
        const digits = natJur.replace(/\D/g, '');
        // Natureza Jurídica tem 4 dígitos
        return digits.slice(0, 4);
    };

    /**
     * Formata valor monetário para padrão brasileiro: 15.341,68
     * Entrada: "15341.68" ou 15341.68
     * Saída: "15.341,68"
     */
    const formatCurrency = (value) => {
        if (!value || value === '' || value === '0' || value === '0.00') return '';
        
        // Converter para string e remover tudo que não é número
        const stringValue = String(value);
        const cleaned = stringValue.replace(/\D/g, '');
        
        if (cleaned.length === 0 || cleaned === '0') return '';
        
        // Adicionar zeros à esquerda se necessário (mínimo 3 dígitos para ter centavos)
        const paddedValue = cleaned.padStart(3, '0');
        
        // Separar parte inteira e decimal
        const integerPart = paddedValue.slice(0, -2);
        const decimalPart = paddedValue.slice(-2);
        
        // Remover zeros à esquerda da parte inteira
        const formattedIntegerPart = integerPart.replace(/^0+/, '') || '0';
        
        // Adicionar separador de milhares
        const finalInteger = formattedIntegerPart.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
        
        return finalInteger + ',' + decimalPart;
    };

    /**
     * Formata CNPJ: 12.345.678/0001-90
     */
    const formatCNPJ = (cnpj) => {
        if (!cnpj) return '';
        const digits = cnpj.replace(/\D/g, '');
        if (digits.length !== 14) return cnpj;
        return `${digits.slice(0,2)}.${digits.slice(2,5)}.${digits.slice(5,8)}/${digits.slice(8,12)}-${digits.slice(12)}`;
    };

    /**
     * Formata CPF: 123.456.789-01
     */
    const formatCPF = (cpf) => {
        if (!cpf) return '';
        const digits = cpf.replace(/\D/g, '');
        if (digits.length !== 11) return cpf;
        return `${digits.slice(0,3)}.${digits.slice(3,6)}.${digits.slice(6,9)}-${digits.slice(9)}`;
    };

    /**
     * Formata data: dd/mm/aaaa
     */
    const formatDate = (dateStr) => {
        if (!dateStr) return '';
        // Se já está em dd/mm/aaaa
        if (/^\d{2}\/\d{2}\/\d{4}$/.test(dateStr)) return dateStr;
        // Se está em yyyy-mm-dd (ISO)
        if (/^\d{4}-\d{2}-\d{2}/.test(dateStr)) {
            const [year, month, day] = dateStr.split('-');
            return `${day}/${month}/${year}`;
        }
        return dateStr;
    };

    /**
     * Busca dados da empresa no backend SQLite
     */
    const fetchCompanyData = async (companyId) => {        // Se não tem companyId, retornar null sem fazer requisição
        if (!companyId || companyId === 'null' || companyId === 'undefined' || companyId === 'default') {
            console.log('⚠️ CompanyId inválido, pulando busca da empresa:', companyId);
            return null;
        }
                try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(
                `${API_URL}/api/companies/${companyId}`,
                { headers: { Authorization: `Bearer ${token}` } }
            );
            console.log('🏢 Dados da empresa recebidos:', response.data);
            return response.data;
        } catch (err) {
            console.error('Erro ao buscar dados da empresa:', err);
            return null;
        }
    };

    /**
     * Busca dados do processo S-2500
     */
    const fetchS2500Data = async (processoId) => {
        setLoading(true);
        setError(null);

        try {
            const token = localStorage.getItem('access_token');
            const response = await axios.get(
                `${API_URL}/api/s2500/draft/${processoId}`,
                {
                    headers: { Authorization: `Bearer ${token}` }
                }
            );

            if (response.data) {
                setS2500Data(response.data);
                console.log('📊 Dados S-2500 recebidos:', response.data);
                console.log('📊 formData S-2500:', response.data.formData);
                console.log('📊 ideEmpregador:', response.data.formData?.ideEmpregador);
                console.log('📊 infoProcesso:', response.data.formData?.infoProcesso);
                console.log('📊 infoContr:', response.data.formData?.infoContr);
                
                // Buscar dados da empresa (CNAE e Natureza Jurídica)
                let companyData = null;
                if (companyId) {
                    console.log('🔍 Buscando empresa com ID:', companyId);
                    companyData = await fetchCompanyData(companyId);
                    console.log('🏢 Company data retornado:', companyData);
                }
                
                const mapped = mapS2500ToS2501(response.data, companyData);
                console.log('🔄 Dados mapeados para S-2501:', mapped);
                console.log('🔄 ideEmpregador mapeado:', mapped.formData?.ideEmpregador);
                console.log('🔄 evtContProc mapeado:', mapped.formData?.evtContProc);
                console.log('🔄 calculoTributos mapeado:', mapped.formData?.calculoTributos);
                setPrefillData(mapped.formData);
                setVirtualFields(mapped.virtualFields);
            }
        } catch (err) {
            console.error('Erro ao buscar dados S-2500:', err);
            setError(
                err.response?.data?.detail || 
                'Erro ao carregar dados do processo S-2500. Verifique se o processo existe.'
            );
        } finally {
            setLoading(false);
        }
    };

    /**
     * DE-PARA: S-2500 → S-2501
     * 
     * Mapeamento conforme especificação:
     * 
     * S-2500                              →  S-2501
     * ─────────────────────────────────────────────────────────────
     * Tipo de Inscrição                   →  tplnsc (1=CNPJ, 2=CPF)
     * CNPJ do Empregador                  →  nrinsc (FORMATADO)
     * Razão Social                        →  VIRTUAL FIELD
     * CNAE (da empresa SQLite)            →  codCNAE
     * Natureza Jurídica (da empresa)      →  natJur
     * Origem do Processo                  →  tpProc (1=Judicial, 2=CCP)
     * Número do Processo                  →  nrProcTrab
     * Competência Inicial [mm/aaaa]       →  inicio (perIni)
     * Competência Final [mm/aaaa]         →  fim (perFim)
     * CPF do Trabalhador                  →  cpfTrab (FORMATADO)
     * Nome Completo                       →  VIRTUAL FIELD
     * Data de Nascimento                  →  VIRTUAL FIELD (FORMATADO)
     * Bases de Cálculo (idePeriodo)       →  calculoTributos[].periodo
     * Base CP Mensal                      →  calculoTributos[].vrBcCpMensal
     * INSS Salário                        →  calculoTributos[].vrinss
     * Base CP 13º                         →  calculoTributos[].vrBcCp13
     * INSS 13º                            →  calculoTributos[].vrinss13
     */
    const mapS2500ToS2501 = (s2500Processo, companyData = null) => {
        console.log('🔧 Iniciando mapeamento S2500 → S2501');
        console.log('🔧 s2500Processo recebido:', s2500Processo);
        console.log('🔧 companyData recebido:', companyData);
        
        // O processo retorna: { id, formData: {...}, status, ... }
        const formData = s2500Processo.formData || s2500Processo;
        
        console.log('🔧 formData extraído:', formData);
        
        // Extrair dados do S-2500
        const ideEmpregador = formData.ideEmpregador || {};
        const ideTrab = formData.ideTrab || {};
        const infoProcesso = formData.infoProcesso || {};
        const infoContr = formData.infoContr || {};
        const ideEstab = infoContr.ideEstab || {};
        const infoVlr = ideEstab.infoVlr || {};
        const idePeriodo = infoVlr.idePeriodo || [];
        const dadosCompl = infoProcesso.dadosCompl || {};
        const infoProcJud = dadosCompl.infoProcJud || {};
        
        console.log('🔧 Dados extraídos:');
        console.log('  - ideEmpregador:', ideEmpregador);
        console.log('  - ideTrab:', ideTrab);
        console.log('  - infoProcesso:', infoProcesso);
        console.log('  - infoContr:', infoContr);
        console.log('  - ideEstab:', ideEstab);
        console.log('  - infoVlr:', infoVlr);
        console.log('  - idePeriodo:', idePeriodo);
        console.log('  - dadosCompl:', dadosCompl);
        console.log('  - infoProcJud:', infoProcJud);
        
        // CAMPOS VIRTUAIS (não salvam no BD S-2501)
        const virtualFields = {
            razaoSocial: ideEmpregador.razaoSocial || ideEmpregador.nmRazao || '',
            nomeTrabalhador: ideTrab.nmTrab || '',
            dtNascimento: formatDate(ideTrab.dtNascto || '')
        };

        // MAPEAMENTO DE-PARA
        const mappedFormData = {
            ideEmpregador: {
                // Tipo de Inscrição: 1=CNPJ, 2=CPF
                tplnsc: ideEmpregador.tpInsc ? String(ideEmpregador.tpInsc) : '1',
                
                // Número de Inscrição (CNPJ ou CPF) - FORMATADO
                nrinsc: ideEmpregador.tpInsc === '1' 
                    ? formatCNPJ(ideEmpregador.nrInsc || '')
                    : formatCPF(ideEmpregador.nrInsc || ''),
                
                // Código CNAE (BUSCA DA EMPRESA NO SQLite) - FORMATADO
                codCNAE: formatCNAE(companyData?.cod_cnae || ''),
                
                // Natureza Jurídica (BUSCA DA EMPRESA NO SQLite) - FORMATADO
                natJur: formatNatJur(companyData?.nat_jur || ''),
                
                // FAE (não vem do S-2500, usuário precisa preencher)
                fae_id: ''
            },
            
            evtContProc: {
                // Tipo de Processo: origem do S-2500 → tpProc do S-2501
                // 1=Processo Judicial, 2=Demanda CCP/NINTER
                tpProc: infoProcesso.origem ? String(infoProcesso.origem) : '',
                
                // Número do Processo
                nrProcTrab: infoProcesso.nrProcTrab || '',
                
                // Competência Inicial [mm/aaaa] (perprocini no MainForm)
                perprocini: formatDateToMonthYear(infoVlr.compIni),
                
                // Competência Final [mm/aaaa] (perprocfim no MainForm)
                perprocfim: formatDateToMonthYear(infoVlr.compFim),
                
                // Data da Sentença (não tem campo específico no evtContProc)
                // dtSentenca: infoProcesso.origem === '1' ? formatDate(infoProcJud.dtSent || '') : '',
                
                // Observação (obs no MainForm)
                obs: infoProcesso.obsProcTrab || '',
                
                // Campos vazios (usuário preenche depois)
                perApurPgto: '',
                ideSeqProc: ''
            },
            
            ideTrab: {
                // CPF do Trabalhador (FORMATADO)
                cpfTrab: formatCPF(ideTrab.cpfTrab || ''),
                
                // Nome Completo do Trabalhador (campo virtual, só visualização)
                nmTrab: ideTrab.nmTrab || '',
                
                // Data de Nascimento (campo virtual, só visualização) - FORMATADO
                dtNascto: formatDate(ideTrab.dtNascto || '')
            },
            
            // Bases de Cálculo por Período
            calculoTributos: mapBasesCalculoS2500ToS2501(idePeriodo)
        };

        console.log('✅ Mapeamento concluído:');
        console.log('  - ideEmpregador mapeado:', mappedFormData.ideEmpregador);
        console.log('  - evtContProc mapeado:', mappedFormData.evtContProc);
        console.log('  - ideTrab mapeado:', mappedFormData.ideTrab);
        console.log('  - calculoTributos mapeado:', mappedFormData.calculoTributos);
        console.log('  - virtualFields:', virtualFields);

        return { formData: mappedFormData, virtualFields };
    };

    /**
     * Mapeia bases de cálculo do S-2500 para S-2501
     * 
     * S-2500: infoContr.ideEstab.infoVlr.idePeriodo[]
     * S-2501: calculoTributos[]
     */
    const mapBasesCalculoS2500ToS2501 = (periodos) => {
        console.log('🔍 Períodos recebidos para mapeamento:', periodos);
        
        if (!Array.isArray(periodos) || periodos.length === 0) {
            console.warn('⚠️ Nenhum período encontrado ou não é array');
            return [];
        }

        const mapped = periodos.map((periodo, index) => {
            // Frontend salva em "baseCalculo", XML espera "basesCp"
            const baseCalculo = periodo.baseCalculo || {};
            const basesCp = periodo.basesCp || {};
            
            // Tentar ambos (baseCalculo do frontend, basesCp do XML)
            const bc = Object.keys(baseCalculo).length > 0 ? baseCalculo : basesCp;
            
            // Calcular valores
            const vrBcCpMensal = bc.vrBcCpMensal || (
                parseFloat(bc.vrBcCp00 || 0) +
                parseFloat(bc.vrBcCp15 || 0) +
                parseFloat(bc.vrBcCp20 || 0) +
                parseFloat(bc.vrBcCp25 || 0)
            ).toFixed(2);
            
            const vrBcCp13 = bc.vrBcCp13 || (
                parseFloat(bc.vrBcCp00 || 0) +
                parseFloat(bc.vrBcCp15 || 0) +
                parseFloat(bc.vrBcCp20 || 0) +
                parseFloat(bc.vrBcCp25 || 0)
            ).toFixed(2);
            
            // Log detalhado dos primeiros 3 períodos
            if (index < 3) {
                console.log(`📊 Período ${index + 1}/${periodos.length}:`, {
                    perRef: periodo.perRef,
                    baseCalculo,
                    basesCp,
                    USADO: bc === baseCalculo ? 'baseCalculo' : 'basesCp',
                    CALCULADO_ORIGINAL: {
                        vrBcCpMensal,
                        vrBcCp13
                    },
                    FORMATADO_BRASIL: {
                        vrBcCpMensal: formatCurrency(vrBcCpMensal),
                        vrBcCp13: formatCurrency(vrBcCp13)
                    }
                });
            }
            
            // Extrair INSS do S-2500 (novos campos)
            const vrInss = bc.vrInss || '';
            const vrInss13 = bc.vrInss13 || '';
            
            // Log INSS nos primeiros 3 períodos
            if (index < 3) {
                console.log(`💰 INSS Período ${index + 1}: vrInss=${vrInss}, vrInss13=${vrInss13}`);
            }
            
            return {
                // Período [mm/aaaa] - MainForm espera "perRef", não "periodo"
                perRef: formatDateToMonthYear(periodo.perRef),
                
                // Base CP Mensal (formatado para padrão brasileiro)
                vrBcCpMensal: formatCurrency(vrBcCpMensal),
                
                // Base CP 13º (formatado para padrão brasileiro)
                vrBcCp13: formatCurrency(vrBcCp13),
                
                // INSS Salário (vindo do S-2500)
                vrinss: formatCurrency(vrInss),
                
                // INSS 13º (vindo do S-2500)
                vrinss13: formatCurrency(vrInss13),
                
                // Outros campos zerados (usuário preenche depois)
                vrBcCp13Final: '',
                vrDescCP: '',
                vrDescIRRF: '',
                vlrIRRFPagar: '',
                infoCRContrib: []
            };
        });
        
        console.log('✅ Bases de cálculo mapeadas:', mapped);
        console.log('✅ Primeiros 3 períodos mapeados:', mapped.slice(0, 3));
        return mapped;
    };

    /**
     * Formata data para mm/aaaa
     * @param {string} dateStr - Data em formato ISO ou mm/aaaa
     * @returns {string} Data formatada mm/aaaa
     */
    const formatDateToMonthYear = (dateStr) => {
        if (!dateStr) return '';
        
        // Se já está em formato mm/aaaa
        if (/^\d{2}\/\d{4}$/.test(dateStr)) {
            return dateStr;
        }
        
        // Se está em formato ISO (yyyy-mm-dd)
        if (/^\d{4}-\d{2}/.test(dateStr)) {
            const [year, month] = dateStr.split('-');
            return `${month}/${year}`;
        }
        
        return '';
    };

    /**
     * Renderização
     */
    if (loading) {
        return (
            <div className="s2501-container">
                <div className="loading-message">
                    <div className="spinner"></div>
                    <p>⏳ Carregando dados do processo S-2500...</p>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="s2501-container">
                <div className="error-message">
                    <h3>❌ Erro ao Carregar Dados</h3>
                    <p>{error}</p>
                    <button 
                        className="btn-retry"
                        onClick={() => navigate('/dashboard/employees')}
                    >
                        ← Voltar para Listagem
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="s2501-container">
            {/* Formulário S-2501 com dados pré-preenchidos */}
            <MainForm 
                initialData={(() => {
                    console.log('🎯 Passando initialData para MainForm:', prefillData);
                    console.log('🎯 Virtual Fields:', virtualFields);
                    console.log('🎯 s2500ProcessNumber:', s2500Data?.formData?.infoProcesso?.nrProcTrab);
                    console.log('🎯 Initial Tab:', initialTab);
                    return prefillData;
                })()}
                fromS2500ProcessoId={fromS2500ProcessoId}
                s2500ProcessNumber={s2500Data?.formData?.infoProcesso?.nrProcTrab}
                companyId={companyId}
                employeeId={employeeId}
                readOnlyFields={fromS2500ProcessoId ? ['tplnsc', 'nrinsc', 'cpfTrab', 'nrProcTrab', 'nmTrab', 'dtNascto'] : []}
                initialTab={initialTab}
            />
        </div>
    );
};

export default S2501Container;
