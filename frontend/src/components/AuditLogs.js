import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { jsPDF } from 'jspdf';
import autoTable from 'jspdf-autotable';
import './DashboardLayout.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

const AuditLogs = () => {
  const [username, setUsername] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [logs, setLogs] = useState([]);
  const [selectedLogs, setSelectedLogs] = useState([]);
  const [total, setTotal] = useState(0);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [isAdmin, setIsAdmin] = useState(false);
  
  // Para limpeza
  const [cleanStartDate, setCleanStartDate] = useState('');
  const [cleanEndDate, setCleanEndDate] = useState('');

  const token = localStorage.getItem('access_token');

  // Verificar se o usuário é admin
  useEffect(() => {
    try {
      if (token) {
        const parts = token.split('.');
        if (parts.length === 3) {
          const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
          const jsonPayload = decodeURIComponent(atob(base64).split('').map(function(c) {
            return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
          }).join(''));
          const payload = JSON.parse(jsonPayload);
          setIsAdmin(payload.role === 'admin');
        }
      }
    } catch (e) {
      setIsAdmin(false);
    }
  }, [token]);

  const handleSearch = async () => {
    setMessage('');
    setLoading(true);
    
    try {
      const params = {};
      if (username) params.username = username;
      if (startDate) params.start_date = startDate;
      if (endDate) params.end_date = endDate;
      
      const response = await axios.get(`${API_URL}/user-logs/`, {
        params,
        headers: { Authorization: `Bearer ${token}` }
      });
      
      setLogs(response.data.logs || []);
      setTotal(response.data.total || 0);
      setMessage(`${response.data.total || 0} registros encontrados.`);
    } catch (error) {
      setMessage(`Erro ao consultar logs: ${error.response?.data?.detail || error.message}`);
      setLogs([]);
      setTotal(0);
    } finally {
      setLoading(false);
    }
  };

  const handleClean = async () => {
    if (!cleanStartDate && !cleanEndDate) {
      setMessage('Informe pelo menos uma data para limpeza.');
      return;
    }

    if (!window.confirm(`Tem certeza que deseja excluir os logs do período de ${cleanStartDate || 'início'} até ${cleanEndDate || 'fim'}? Esta ação não pode ser desfeita.`)) {
      return;
    }

    setMessage('');
    setLoading(true);

    try {
      const params = {};
      if (cleanStartDate) params.start_date = cleanStartDate;
      if (cleanEndDate) params.end_date = cleanEndDate;

      const response = await axios.delete(`${API_URL}/user-logs/`, {
        params,
        headers: { Authorization: `Bearer ${token}` }
      });

      setMessage(response.data.message || 'Logs excluídos com sucesso.');
      setCleanStartDate('');
      setCleanEndDate('');
      
      // Recarregar logs se houver uma pesquisa ativa
      if (username || startDate || endDate) {
        setTimeout(() => handleSearch(), 1000);
      }
    } catch (error) {
      setMessage(`Erro ao limpar logs: ${error.response?.data?.detail || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const formatDateTime = (isoString) => {
    if (!isoString) return '-';
    const date = new Date(isoString);
    return date.toLocaleString('pt-BR');
  };

  const handleSelectLog = (logId) => {
    setSelectedLogs(prev => {
      if (prev.includes(logId)) {
        return prev.filter(id => id !== logId);
      } else {
        return [...prev, logId];
      }
    });
  };

  const handleSelectAll = () => {
    if (selectedLogs.length === logs.length) {
      setSelectedLogs([]);
    } else {
      setSelectedLogs(logs.map(log => log.id));
    }
  };

  const handleExportPDF = () => {
    if (selectedLogs.length === 0) {
      alert('Selecione pelo menos um log para exportar.');
      return;
    }

    const selectedLogsData = logs.filter(log => selectedLogs.includes(log.id));
    
    const doc = new jsPDF('l', 'mm', 'a4'); // landscape orientation
    
    // Título
    doc.setFontSize(16);
    doc.setFont('helvetica', 'bold');
    doc.text('Relatório de Logs de Auditoria', 14, 15);
    
    // Informações do relatório
    doc.setFontSize(10);
    doc.setFont('helvetica', 'normal');
    doc.text(`Data de geração: ${new Date().toLocaleString('pt-BR')}`, 14, 22);
    doc.text(`Total de registros: ${selectedLogsData.length}`, 14, 27);
    
    // Tabela
    const tableData = selectedLogsData.map(log => [
      log.id,
      log.username,
      formatDateTime(log.timestamp),
      log.action,
      log.description || '-'
    ]);
    
    autoTable(doc, {
      startY: 32,
      head: [['ID', 'Usuário', 'Data/Hora', 'Ação', 'Descrição']],
      body: tableData,
      styles: { 
        fontSize: 8, 
        cellPadding: 2,
        overflow: 'linebreak',
        cellWidth: 'wrap'
      },
      headStyles: { fillColor: [66, 139, 202], textColor: 255, fontStyle: 'bold' },
      alternateRowStyles: { fillColor: [245, 245, 245] },
      columnStyles: {
        0: { cellWidth: 15 },
        1: { cellWidth: 30 },
        2: { cellWidth: 40 },
        3: { cellWidth: 25 },
        4: { cellWidth: 'auto', overflow: 'linebreak', halign: 'left' }
      },
      margin: { left: 14, right: 14 }
    });
    
    // Salvar PDF
    const filename = `logs_auditoria_${new Date().toISOString().split('T')[0]}.pdf`;
    doc.save(filename);
    
    setMessage(`PDF gerado com sucesso: ${selectedLogsData.length} registros exportados.`);
  };

  return (
    <div className="settings-container">
      <h2 className="form-title">Logs de Auditoria</h2>

      {/* Seção de Consulta */}
      <div className="card" style={{ marginBottom: '20px' }}>
        <h3 className="card-title">Consultar Logs</h3>
        
        <div className="form-row">
          <div className="form-group">
            <label>Usuário</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Pesquisar por usuário"
            />
          </div>
          <div className="form-group">
            <label>Data Início</label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>Data Fim</label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>
        </div>

        <div className="button-group" style={{ marginTop: '1rem' }}>
          <button 
            className="gradient-button" 
            onClick={handleSearch}
            disabled={loading}
          >
            {loading ? 'Consultando...' : '🔍 Consultar'}
          </button>
          {logs.length > 0 && (
            <button 
              className="gradient-button" 
              onClick={handleExportPDF}
              disabled={selectedLogs.length === 0}
              style={{ marginLeft: '10px' }}
            >
              📄 Exportar Selecionados para PDF ({selectedLogs.length})
            </button>
          )}
        </div>
      </div>

      {/* Seção de Limpeza - Apenas para Admin */}
      {isAdmin && (
        <div className="card" style={{ marginBottom: '20px' }}>
          <h3 className="card-title">Limpar Logs</h3>
          
          <div className="form-row">
            <div className="form-group">
              <label>Data Início</label>
              <input
                type="date"
                value={cleanStartDate}
                onChange={(e) => setCleanStartDate(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Data Fim</label>
              <input
                type="date"
                value={cleanEndDate}
                onChange={(e) => setCleanEndDate(e.target.value)}
              />
            </div>
          </div>

          <div className="button-group" style={{ marginTop: '1rem' }}>
            <button 
              className="gradient-button delete-button" 
              onClick={handleClean}
              disabled={loading}
            >
              {loading ? 'Limpando...' : '🗑️ Limpar Logs'}
            </button>
          </div>
          
          <p style={{ marginTop: '0.5rem', fontSize: '0.9em', color: '#666' }}>
            Informe pelo menos uma data (início ou fim) para limpar os logs.
          </p>
        </div>
      )}

      {/* Mensagem */}
      {message && (
        <div className="card" style={{ marginBottom: '20px', padding: '10px', backgroundColor: '#f0f9ff' }}>
          <p style={{ margin: 0, fontWeight: 'bold' }}>{message}</p>
        </div>
      )}

      {/* Tabela de Resultados */}
      {logs.length > 0 && (
        <div className="card">
          <h3 className="card-title">Resultados ({total} total)</h3>
          
          <div style={{ marginBottom: '10px' }}>
            <label style={{ cursor: 'pointer', fontWeight: 'bold' }}>
              <input
                type="checkbox"
                checked={selectedLogs.length === logs.length && logs.length > 0}
                onChange={handleSelectAll}
                style={{ marginRight: '5px' }}
              />
              Selecionar Todos
            </label>
          </div>
          
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9em' }}>
              <thead>
                <tr style={{ backgroundColor: '#f5f5f5' }}>
                  <th style={{ padding: '10px', border: '1px solid #ddd', textAlign: 'center', width: '40px' }}>
                    <input
                      type="checkbox"
                      checked={selectedLogs.length === logs.length && logs.length > 0}
                      onChange={handleSelectAll}
                    />
                  </th>
                  <th style={{ padding: '10px', border: '1px solid #ddd', textAlign: 'left' }}>ID</th>
                  <th style={{ padding: '10px', border: '1px solid #ddd', textAlign: 'left' }}>Usuário</th>
                  <th style={{ padding: '10px', border: '1px solid #ddd', textAlign: 'left' }}>Data/Hora</th>
                  <th style={{ padding: '10px', border: '1px solid #ddd', textAlign: 'left' }}>Ação</th>
                  <th style={{ padding: '10px', border: '1px solid #ddd', textAlign: 'left' }}>Descrição</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id} style={{ backgroundColor: selectedLogs.includes(log.id) ? '#e3f2fd' : 'transparent' }}>
                    <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center' }}>
                      <input
                        type="checkbox"
                        checked={selectedLogs.includes(log.id)}
                        onChange={() => handleSelectLog(log.id)}
                      />
                    </td>
                    <td style={{ padding: '8px', border: '1px solid #ddd' }}>{log.id}</td>
                    <td style={{ padding: '8px', border: '1px solid #ddd' }}>{log.username}</td>
                    <td style={{ padding: '8px', border: '1px solid #ddd' }}>{formatDateTime(log.timestamp)}</td>
                    <td style={{ padding: '8px', border: '1px solid #ddd' }}>
                      <span style={{ 
                        padding: '3px 8px', 
                        borderRadius: '4px', 
                        backgroundColor: 
                          log.action === 'login' ? '#e3f2fd' : 
                          log.action === 'create' ? '#e8f5e9' :
                          log.action === 'delete' ? '#ffebee' :
                          log.action === 'calculate' ? '#fff3e0' : '#f5f5f5',
                        fontSize: '0.85em'
                      }}>
                        {log.action}
                      </span>
                    </td>
                    <td style={{ padding: '8px', border: '1px solid #ddd' }}>{log.description || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default AuditLogs;
