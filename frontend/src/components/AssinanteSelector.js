import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './AssinanteSelector.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

const AssinanteSelector = ({ onChange, value }) => {
    const [certificado, setCertificado] = useState(null);
    const [procuracoes, setProcuracoes] = useState([]);
    const [tipoAssinante, setTipoAssinante] = useState(value?.tipo || 'titular');
    const [procuracaoSelecionada, setProcuracaoSelecionada] = useState(value?.procuracao_id || null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadDados();
    }, []);

    // Auto-selecionar titular quando carregar certificado
    useEffect(() => {
        if (certificado && !value) {
            // Se não tem valor inicial, selecionar titular automaticamente
            setTipoAssinante('titular');
        }
    }, [certificado]);

    useEffect(() => {
        // Notificar componente pai quando mudar
        if (tipoAssinante === 'titular' && certificado) {
            const dados = {
                tipo: 'titular',
                tpInsc: '2', // CPF
                nrInsc: certificado.cpf_titular,
                nome: certificado.nome_titular,
                procuracao_id: null
            };
            console.log('✅ AssinanteSelector notificando pai (Titular):', dados);
            onChange(dados);
        } else if (tipoAssinante === 'procuracao' && procuracaoSelecionada) {
            const proc = procuracoes.find(p => p.id === parseInt(procuracaoSelecionada));
            if (proc) {
                const dados = {
                    tipo: 'procuracao',
                    tpInsc: proc.tipo_outorgante === 'PJ' ? '1' : '2', // 1=CNPJ, 2=CPF
                    nrInsc: proc.cnpj_cpf_outorgante,
                    nome: proc.nome_outorgante,
                    procuracao_id: proc.id
                };
                console.log('✅ AssinanteSelector notificando pai (Procuração):', dados);
                onChange(dados);
            }
        }
    }, [tipoAssinante, procuracaoSelecionada, certificado, procuracoes]);

    const loadDados = async () => {
        try {
            const token = localStorage.getItem('access_token');
            
            // Buscar certificado ativo
            const certResponse = await axios.get(`${API_URL}/api/certificado/ativo`, {
                headers: { Authorization: `Bearer ${token}` }
            });

            console.log('📋 Certificado carregado:', certResponse.data);

            if (certResponse.data.success) {
                setCertificado(certResponse.data.certificado);
            }

            // Buscar procurações
            const procResponse = await axios.get(`${API_URL}/api/certificado/procuracoes`, {
                headers: { Authorization: `Bearer ${token}` }
            });

            console.log('📋 Procurações carregadas:', procResponse.data);

            if (procResponse.data.success) {
                setProcuracoes(procResponse.data.procuracoes || []);
            }

        } catch (error) {
            console.error('❌ Erro ao carregar dados AssinanteSelector:', error);
            console.error('Detalhes:', error.response?.data);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="assinante-selector">
                <div className="assinante-loading">⏳ Carregando...</div>
            </div>
        );
    }

    if (!certificado) {
        return (
            <div className="assinante-selector">
                <div className="assinante-error">
                    ⚠️ Nenhum certificado ativo encontrado. Cadastre um certificado primeiro.
                </div>
            </div>
        );
    }

    return (
        <div className="assinante-selector">
            <div className="assinante-header">
                <div className="assinante-icon">🔐</div>
                <div>
                    <h3 className="assinante-title">Assinante do XML</h3>
                    <p className="assinante-subtitle">Selecione quem está enviando o evento ao eSocial</p>
                </div>
            </div>

            <div className="assinante-options">
                {/* Opção 1: Titular do Certificado */}
                <div 
                    className={`assinante-option ${tipoAssinante === 'titular' ? 'selected' : ''}`}
                    onClick={() => {
                        console.log('🖱️ Clicou em Titular');
                        setTipoAssinante('titular');
                    }}
                >
                    <div className="assinante-option-radio">
                        {tipoAssinante === 'titular' ? '🔘' : '⭕'}
                    </div>
                    <div className="assinante-option-content">
                        <div className="assinante-option-title">
                            👤 Titular do Certificado
                        </div>
                        <div className="assinante-option-subtitle">
                            {certificado.nome_titular}
                        </div>
                        <div className="assinante-option-doc">
                            CPF: {certificado.cpf_titular?.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4') || 'Não extraído'}
                        </div>
                        <div className="assinante-option-hint">
                            Use quando o certificado pertence à empresa/pessoa que está enviando
                        </div>
                    </div>
                </div>

                {/* Opção 2: Procuração Eletrônica */}
                <div 
                    className={`assinante-option ${tipoAssinante === 'procuracao' ? 'selected' : ''}`}
                    onClick={() => {
                        console.log('🖱️ Clicou em Procuração');
                        setTipoAssinante('procuracao');
                    }}
                >
                    <div className="assinante-option-radio">
                        {tipoAssinante === 'procuracao' ? '🔘' : '⭕'}
                    </div>
                    <div className="assinante-option-content">
                        <div className="assinante-option-title">
                            🏢 Procuração Eletrônica
                        </div>
                        <div className="assinante-option-subtitle">
                            Representando outra empresa
                        </div>
                        <div className="assinante-option-hint">
                            Use quando está enviando em nome de uma empresa que você representa
                        </div>

                        {tipoAssinante === 'procuracao' && (
                            <div className="assinante-procuracao-select">
                                {procuracoes.length === 0 ? (
                                    <div className="assinante-no-proc">
                                        ⚠️ Nenhuma procuração cadastrada. 
                                        <a href="/certificado" style={{marginLeft: '5px'}}>
                                            Cadastre uma procuração
                                        </a>
                                    </div>
                                ) : (
                                    <select
                                        value={procuracaoSelecionada || ''}
                                        onChange={(e) => setProcuracaoSelecionada(e.target.value)}
                                        className="assinante-select"
                                        onClick={(e) => e.stopPropagation()}
                                    >
                                        <option value="">Selecione uma empresa</option>
                                        {procuracoes.map(proc => (
                                            <option key={proc.id} value={proc.id}>
                                                {proc.nome_outorgante} - {proc.tipo_outorgante}: {proc.cnpj_cpf_outorgante}
                                            </option>
                                        ))}
                                    </select>
                                )}
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {/* Resumo da seleção */}
            <div className="assinante-summary">
                <strong>📤 XML será enviado como:</strong>
                {tipoAssinante === 'titular' && certificado && (
                    <div>
                        👤 <strong>{certificado.nome_titular}</strong> 
                        <span style={{marginLeft: '10px', color: '#666'}}>
                            (CPF: {certificado.cpf_titular?.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4')})
                        </span>
                    </div>
                )}
                {tipoAssinante === 'procuracao' && procuracaoSelecionada && (
                    <div>
                        {(() => {
                            const proc = procuracoes.find(p => p.id === parseInt(procuracaoSelecionada));
                            return proc ? (
                                <>
                                    🏢 <strong>{proc.nome_outorgante}</strong>
                                    <span style={{marginLeft: '10px', color: '#666'}}>
                                        ({proc.tipo_outorgante}: {proc.cnpj_cpf_outorgante})
                                    </span>
                                    <div style={{fontSize: '0.85em', color: '#999', marginTop: '5px'}}>
                                        ✍️ Assinado por: {certificado.nome_titular} (Procurador)
                                    </div>
                                </>
                            ) : 'Selecione uma empresa';
                        })()}
                    </div>
                )}
                {tipoAssinante === 'procuracao' && !procuracaoSelecionada && (
                    <div style={{color: '#f59e0b'}}>⚠️ Selecione uma empresa acima</div>
                )}
            </div>
        </div>
    );
};

export default AssinanteSelector;
