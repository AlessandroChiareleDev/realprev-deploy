import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';

/**
 * Componente de Autocomplete para busca de municípios IBGE
 * Permite buscar por nome e retorna o código IBGE
 */
export default function MunicipioAutocomplete({ value, onChange, uf, style, required }) {
    const [searchTerm, setSearchTerm] = useState('');
    const [municipios, setMunicipios] = useState([]);
    const [showDropdown, setShowDropdown] = useState(false);
    const [loading, setLoading] = useState(false);
    const [selectedMunicipio, setSelectedMunicipio] = useState(null);
    const wrapperRef = useRef(null);

    // Log quando UF mudar
    useEffect(() => {
        console.log('🌍 MunicipioAutocomplete - UF mudou para:', uf);
    }, [uf]);

    // Buscar nome do município quando código é informado externamente
    useEffect(() => {
        if (value && value.length === 7 && !selectedMunicipio) {
            fetchMunicipioByCode(value);
        }
    }, [value]);

    // Fechar dropdown ao clicar fora
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (wrapperRef.current && !wrapperRef.current.contains(event.target)) {
                setShowDropdown(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    // Buscar município por código
    const fetchMunicipioByCode = async (codigo) => {
        try {
            const response = await axios.get(`/api/ibge/municipio/${codigo}`);
            if (response.data) {
                setSelectedMunicipio(response.data);
            }
        } catch (error) {
            console.error('Erro ao buscar município por código:', error);
        }
    };

    // Buscar municípios por nome
    const searchMunicipios = async (term) => {
        console.log('🔍 searchMunicipios iniciado:', { term, length: term?.length, uf, hasUF: !!uf });
        
        if (!term || term.length < 2) {
            console.log('⚠️ Termo muito curto, abortando busca');
            setMunicipios([]);
            return;
        }

        console.log('🔍 Iniciando busca na API:', { term, uf });

        setLoading(true);
        try {
            const params = { q: term };
            if (uf) {
                params.uf = uf;
            }

            console.log('📡 Chamando API IBGE:', '/api/ibge/municipios', 'params:', JSON.stringify(params));
            const response = await axios.get('/api/ibge/municipios', { params });
            console.log('✅ Resposta da API:', response.data.length, 'municípios encontrados');
            console.log('📦 Primeiros dados:', response.data.slice(0, 3));
            
            setMunicipios(response.data.slice(0, 10)); // Limitar a 10 resultados
        } catch (error) {
            console.error('❌ Erro ao buscar municípios:', error);
            setMunicipios([]);
        } finally {
            setLoading(false);
        }
    };

    // Debounce da busca
    useEffect(() => {
        console.log('⏱️ Debounce effect:', { searchTerm, uf });
        const timer = setTimeout(() => {
            console.log('⏱️ Timeout executando busca...');
            searchMunicipios(searchTerm);
        }, 300);

        return () => {
            console.log('🧹 Limpando timeout');
            clearTimeout(timer);
        };
    }, [searchTerm, uf]);

    // Log quando dropdown for exibido
    useEffect(() => {
        if (showDropdown && searchTerm.length >= 2) {
            console.log('🎨 Dropdown visível:', { 
                searchTerm, 
                loading, 
                municipiosCount: municipios.length,
                uf 
            });
        }
    }, [showDropdown, searchTerm, loading, municipios.length, uf]);

    const handleInputChange = (e) => {
        const term = e.target.value;
        console.log('⌨️ handleInputChange:', { term, length: term.length });
        setSearchTerm(term);
        setShowDropdown(true);
        
        // Se usuário limpar o campo, limpar seleção
        if (!term) {
            setSelectedMunicipio(null);
            onChange('');
        }
    };

    const handleSelectMunicipio = (municipio) => {
        setSelectedMunicipio(municipio);
        setSearchTerm('');
        setShowDropdown(false);
        onChange(municipio.codigo);
    };

    const handleCodeChange = (e) => {
        const code = e.target.value.replace(/\D/g, '').slice(0, 7);
        onChange(code);
        
        if (code.length === 7) {
            fetchMunicipioByCode(code);
        } else {
            setSelectedMunicipio(null);
        }
    };

    const styles = {
        wrapper: {
            position: 'relative',
            ...style
        },
        inputGroup: {
            display: 'flex',
            gap: '8px',
            marginBottom: '4px'
        },
        codeInput: {
            flex: '0 0 120px',
            padding: '10px',
            border: '1px solid #ddd',
            borderRadius: '6px',
            fontSize: '14px',
            fontFamily: 'monospace',
            fontWeight: '600'
        },
        searchInput: {
            flex: '1',
            padding: '10px',
            border: '1px solid #ddd',
            borderRadius: '6px',
            fontSize: '14px'
        },
        dropdown: {
            position: 'absolute',
            top: '100%',
            left: '0',
            right: '0',
            marginTop: '4px',
            backgroundColor: 'white',
            border: '1px solid #ddd',
            borderRadius: '6px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
            maxHeight: '300px',
            overflowY: 'auto',
            zIndex: 1000
        },
        dropdownItem: {
            padding: '12px',
            cursor: 'pointer',
            borderBottom: '1px solid #f0f0f0',
            transition: 'background-color 0.2s'
        },
        dropdownItemHover: {
            backgroundColor: '#f5f5f5'
        },
        municipioName: {
            fontWeight: '600',
            color: '#333',
            marginBottom: '2px'
        },
        municipioInfo: {
            fontSize: '12px',
            color: '#666'
        },
        selectedInfo: {
            marginTop: '8px',
            padding: '10px',
            backgroundColor: '#e8f5e9',
            border: '1px solid #4caf50',
            borderRadius: '6px',
            fontSize: '13px'
        },
        selectedName: {
            fontWeight: '600',
            color: '#2e7d32',
            marginBottom: '4px'
        },
        selectedDetails: {
            color: '#555',
            fontSize: '12px'
        },
        loading: {
            padding: '12px',
            textAlign: 'center',
            color: '#666',
            fontSize: '13px'
        },
        noResults: {
            padding: '12px',
            textAlign: 'center',
            color: '#999',
            fontSize: '13px'
        },
        hint: {
            fontSize: '12px',
            color: '#666',
            marginTop: '4px',
            display: 'block'
        }
    };

    return (
        <div ref={wrapperRef} style={styles.wrapper}>
            <div style={styles.inputGroup}>
                <input
                    type="text"
                    style={styles.codeInput}
                    value={value || ''}
                    onChange={handleCodeChange}
                    placeholder="Código"
                    maxLength={7}
                    required={required}
                    title="Código IBGE (7 dígitos)"
                />
                <input
                    type="text"
                    style={styles.searchInput}
                    value={searchTerm}
                    onChange={handleInputChange}
                    onFocus={() => setShowDropdown(true)}
                    placeholder="🔍 Buscar município por nome..."
                    autoComplete="off"
                />
            </div>

            {/* Dropdown de resultados */}
            {showDropdown && searchTerm.length >= 2 && (
                <div style={styles.dropdown}>
                    {loading && (
                        <div style={styles.loading}>
                            🔄 Buscando municípios...
                        </div>
                    )}
                    
                    {!loading && municipios.length === 0 && (
                        <div style={styles.noResults}>
                            {!uf ? (
                                <>⚠️ Selecione o UF primeiro</>
                            ) : (
                                <>Nenhum município encontrado</>
                            )}
                        </div>
                    )}
                    
                    {!loading && municipios.map((mun) => (
                        <div
                            key={mun.codigo}
                            style={styles.dropdownItem}
                            onClick={() => handleSelectMunicipio(mun)}
                            onMouseEnter={(e) => {
                                e.currentTarget.style.backgroundColor = '#f5f5f5';
                            }}
                            onMouseLeave={(e) => {
                                e.currentTarget.style.backgroundColor = 'white';
                            }}
                        >
                            <div style={styles.municipioName}>
                                {mun.nome}
                            </div>
                            <div style={styles.municipioInfo}>
                                {mun.microrregiao?.mesorregiao?.UF?.sigla || mun.uf} • Código: {mun.codigo}
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {/* Informação do município selecionado */}
            {selectedMunicipio && !showDropdown && (
                <div style={styles.selectedInfo}>
                    <div style={styles.selectedName}>
                        📍 {selectedMunicipio.nome}
                    </div>
                    <div style={styles.selectedDetails}>
                        {selectedMunicipio.microrregiao?.mesorregiao?.UF?.nome || 'Estado'} • 
                        Código IBGE: {selectedMunicipio.codigo}
                    </div>
                </div>
            )}

            {!selectedMunicipio && (
                <span style={styles.hint}>
                    Digite o código IBGE ou busque pelo nome do município
                </span>
            )}
        </div>
    );
}
