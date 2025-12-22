import React, { useState, useEffect } from 'react';
import axios from 'axios';
import '../App.css';

const ReposWebService = () => {
    const [records, setRecords] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [filterCpf, setFilterCpf] = useState('');
    const [showAddModal, setShowAddModal] = useState(false);
    const [editingId, setEditingId] = useState(null);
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

    useEffect(() => {
        loadRecords();
    }, []);

    const loadRecords = async (cpf = '') => {
        setLoading(true);
        setError('');
        try {
            const url = cpf 
                ? `http://localhost:8000/repos-webservice/${cpf}`
                : 'http://localhost:8000/repos-webservice/';
            const response = await axios.get(url);
            setRecords(Array.isArray(response.data) ? response.data : [response.data]);
        } catch (err) {
            setError('Erro ao carregar registros: ' + (err.response?.data?.detail || err.message));
            setRecords([]);
        } finally {
            setLoading(false);
        }
    };

    const handleFilter = () => {
        loadRecords(filterCpf);
    };

    const handleClearFilter = () => {
        setFilterCpf('');
        loadRecords();
    };

    const formatCPF = (cpf) => {
        const cleaned = ('' + cpf).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,3})(\d{0,3})(\d{0,3})(\d{0,2})$/);
        if (!match) return cpf;
        return !match[2] ? match[1] :
            match[1] + '.' + match[2] + (match[3] ? '.' + match[3] : '') + (match[4] ? '-' + match[4] : '');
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
            return `${day}/${month}/${year} ${hours}:${minutes}`;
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
            await axios.delete(`http://localhost:8000/repos-webservice/${id}`);
            loadRecords(filterCpf);
        } catch (err) {
            alert('Erro ao excluir: ' + (err.response?.data?.detail || err.message));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        
        try {
            const submitData = {
                ...formData,
                dtenvio: formData.dtenvio ? new Date(formData.dtenvio).toISOString() : null,
                dtrecep: formData.dtrecep ? new Date(formData.dtrecep).toISOString() : null
            };

            if (editingId) {
                await axios.put(`http://localhost:8000/repos-webservice/${editingId}`, submitData);
            } else {
                await axios.post('http://localhost:8000/repos-webservice/', submitData);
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
    };

    return (
        <div className="repos-webservice-container">
            <h2>Repositório WebService</h2>
            
            {/* Filtros e Ações */}
            <div className="repos-filters" style={{ marginBottom: '20px', display: 'flex', gap: '10px', alignItems: 'center' }}>
                <input
                    type="text"
                    placeholder="Filtrar por CPF"
                    value={filterCpf}
                    onChange={(e) => setFilterCpf(e.target.value)}
                    style={{ padding: '8px', width: '200px' }}
                />
                <button onClick={handleFilter} className="gradient-button">Filtrar</button>
                <button onClick={handleClearFilter} className="gradient-button">Limpar Filtro</button>
                <button onClick={handleAdd} className="gradient-button" style={{ marginLeft: 'auto', background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)' }}>
                    + Novo Registro
                </button>
            </div>

            {error && <div style={{ color: 'red', marginBottom: '10px' }}>{error}</div>}
            {loading && <div>Carregando...</div>}

            {/* Tabela */}
            <div style={{ overflowX: 'auto' }}>
                <table className="repos-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>CNPJ Empr.</th>
                            <th>CPF Trab.</th>
                            <th>Processo</th>
                            <th style={{ textAlign: 'center' }}>Tipo</th>
                            <th>Nº Recibo</th>
                            <th>Data Envio</th>
                            <th>Data Recepção</th>
                            <th style={{ textAlign: 'center' }}>Status</th>
                            <th>Ocorrências</th>
                            <th style={{ textAlign: 'center' }}>Ações</th>
                        </tr>
                    </thead>
                    <tbody>
                        {records.length === 0 ? (
                            <tr>
                                <td colSpan="11" style={{ padding: '20px', textAlign: 'center', color: '#666' }}>
                                    Nenhum registro encontrado
                                </td>
                            </tr>
                        ) : (
                            records.map((record) => (
                                <tr key={record.id}>
                                    <td>{record.id}</td>
                                    <td>{record.cnpjEmpr || '-'}</td>
                                    <td>{formatCPF(record.cpfTrab)}</td>
                                    <td>{record.processo || '-'}</td>
                                    <td style={{ textAlign: 'center' }}>
                                        <span style={{ 
                                            padding: '2px 8px', 
                                            borderRadius: '3px',
                                            backgroundColor: record.tipo === 'E' ? '#e3f2fd' : record.tipo === 'R' ? '#fff3e0' : '#f3e5f5',
                                            fontSize: '12px'
                                        }}>
                                            {record.tipo}
                                        </span>
                                    </td>
                                    <td>{record.nrorecibo || '-'}</td>
                                    <td>{formatDateTime(record.dtenvio)}</td>
                                    <td>{formatDateTime(record.dtrecep)}</td>
                                    <td style={{ textAlign: 'center' }}>
                                        <span style={{ 
                                            padding: '2px 8px', 
                                            borderRadius: '3px',
                                            backgroundColor: record.status === 'S' ? '#c8e6c9' : '#ffcdd2',
                                            fontSize: '12px'
                                        }}>
                                            {record.status}
                                        </span>
                                    </td>
                                    <td style={{ maxWidth: '200px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={record.ocorr}>
                                        {record.ocorr || '-'}
                                    </td>
                                    <td style={{ textAlign: 'center' }}>
                                        <button 
                                            onClick={() => handleEdit(record)}
                                            className="gradient-button"
                                            style={{ padding: '6px 12px', marginRight: '8px', fontSize: '13px' }}
                                        >
                                            Editar
                                        </button>
                                        <button 
                                            onClick={() => handleDelete(record.id)}
                                            className="gradient-button delete-button"
                                            style={{ padding: '6px 12px', fontSize: '13px' }}
                                        >
                                            Excluir
                                        </button>
                                    </td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>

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
                                    style={{ width: '100%', padding: '8px' }}
                                />
                            </div>
                            <div style={{ marginBottom: '15px' }}>
                                <label style={{ display: 'block', marginBottom: '5px' }}>CPF Trabalhador: *</label>
                                <input
                                    type="text"
                                    name="cpfTrab"
                                    value={formData.cpfTrab}
                                    onChange={handleInputChange}
                                    required
                                    style={{ width: '100%', padding: '8px' }}
                                />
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
        </div>
    );
};

export default ReposWebService;
