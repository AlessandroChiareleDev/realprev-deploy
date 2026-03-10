import React, { useState, useEffect } from 'react';

/**
 * Componente para selecionar e importar dados de S-2500 para S-2501
 */
export default function S2500Selector({ onSelect, onClose }) {
  const [processos, setProcessos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [converting, setConverting] = useState(null);

  useEffect(() => {
    loadProcessos();
  }, []);

  const loadProcessos = async () => {
    setLoading(true);
    setError(null);
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch('/api/s2500/processos', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (!response.ok) throw new Error('Erro ao carregar processos');
      
      const data = await response.json();
      setProcessos(data.processos || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSelect = async (proc) => {
    setConverting(proc.id);
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(`/api/s2500-to-s2501/${proc.id}`, {
        method: 'POST',
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (!response.ok) throw new Error('Erro ao converter dados');
      
      const data = await response.json();
      onSelect(data.s2501Data);
    } catch (err) {
      alert(`Erro: ${err.message}`);
    } finally {
      setConverting(null);
    }
  };

  const filteredProcessos = processos.filter(proc => {
    const term = searchTerm.toLowerCase();
    return (
      (proc.nrProcTrab || '').toLowerCase().includes(term) ||
      (proc.cpfTrab || '').includes(term) ||
      (proc.nmTrab || '').toLowerCase().includes(term) ||
      (proc.nrInsc || '').includes(term)
    );
  });

  const formatCPF = (cpf) => {
    if (!cpf) return '-';
    const digits = cpf.replace(/\D/g, '');
    if (digits.length !== 11) return cpf;
    return digits.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
  };

  const formatCNPJ = (cnpj) => {
    if (!cnpj) return '-';
    const digits = cnpj.replace(/\D/g, '');
    if (digits.length !== 14) return cnpj;
    return digits.replace(/(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})/, '$1.$2.$3/$4-$5');
  };

  const styles = {
    overlay: {
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      backgroundColor: 'rgba(0, 0, 0, 0.5)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000
    },
    modal: {
      backgroundColor: 'white',
      borderRadius: '12px',
      width: '90%',
      maxWidth: '900px',
      maxHeight: '80vh',
      display: 'flex',
      flexDirection: 'column',
      boxShadow: '0 4px 20px rgba(0,0,0,0.15)'
    },
    header: {
      padding: '20px 24px',
      borderBottom: '1px solid #e0e0e0',
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center'
    },
    title: {
      margin: 0,
      fontSize: '18px',
      fontWeight: '600',
      color: '#1976d2',
      display: 'flex',
      alignItems: 'center',
      gap: '10px'
    },
    closeBtn: {
      background: 'none',
      border: 'none',
      fontSize: '24px',
      cursor: 'pointer',
      color: '#666',
      padding: '4px'
    },
    searchBox: {
      padding: '16px 24px',
      borderBottom: '1px solid #e0e0e0'
    },
    searchInput: {
      width: '100%',
      padding: '12px 16px',
      border: '1px solid #ddd',
      borderRadius: '8px',
      fontSize: '14px',
      boxSizing: 'border-box'
    },
    content: {
      flex: 1,
      overflow: 'auto',
      padding: '16px 24px'
    },
    table: {
      width: '100%',
      borderCollapse: 'collapse'
    },
    th: {
      textAlign: 'left',
      padding: '12px 8px',
      borderBottom: '2px solid #e0e0e0',
      fontSize: '12px',
      fontWeight: '600',
      color: '#666',
      textTransform: 'uppercase'
    },
    td: {
      padding: '12px 8px',
      borderBottom: '1px solid #f0f0f0',
      fontSize: '13px'
    },
    row: {
      cursor: 'pointer',
      transition: 'background-color 0.2s'
    },
    selectBtn: {
      padding: '6px 16px',
      backgroundColor: '#1976d2',
      color: 'white',
      border: 'none',
      borderRadius: '6px',
      cursor: 'pointer',
      fontSize: '12px',
      fontWeight: '500'
    },
    statusBadge: {
      padding: '4px 8px',
      borderRadius: '12px',
      fontSize: '11px',
      fontWeight: '500'
    },
    statusRascunho: {
      backgroundColor: '#fff3e0',
      color: '#e65100'
    },
    statusCompleted: {
      backgroundColor: '#e8f5e9',
      color: '#2e7d32'
    },
    statusSqlite: {
      backgroundColor: '#e3f2fd',
      color: '#1565c0'
    },
    emptyState: {
      textAlign: 'center',
      padding: '60px 20px',
      color: '#666'
    },
    emptyIcon: {
      fontSize: '48px',
      marginBottom: '16px',
      opacity: 0.5
    },
    loadingState: {
      textAlign: 'center',
      padding: '40px'
    },
    footer: {
      padding: '16px 24px',
      borderTop: '1px solid #e0e0e0',
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center'
    },
    footerInfo: {
      fontSize: '13px',
      color: '#666'
    },
    cancelBtn: {
      padding: '10px 24px',
      backgroundColor: '#f5f5f5',
      color: '#333',
      border: '1px solid #ddd',
      borderRadius: '8px',
      cursor: 'pointer',
      fontSize: '14px'
    }
  };

  return (
    <div style={styles.overlay} onClick={onClose}>
      <div style={styles.modal} onClick={e => e.stopPropagation()}>
        {/* Header */}
        <div style={styles.header}>
          <h2 style={styles.title}>
            <span>⚖️</span>
            Importar do S-2500
          </h2>
          <button style={styles.closeBtn} onClick={onClose}>×</button>
        </div>

        {/* Search */}
        <div style={styles.searchBox}>
          <input
            type="text"
            placeholder="Buscar por nº processo, CPF, nome ou CNPJ..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={styles.searchInput}
          />
        </div>

        {/* Content */}
        <div style={styles.content}>
          {loading ? (
            <div style={styles.loadingState}>
              <p>⏳ Carregando processos S-2500...</p>
            </div>
          ) : error ? (
            <div style={{ ...styles.emptyState, color: '#c62828' }}>
              <div style={styles.emptyIcon}>❌</div>
              <p>{error}</p>
              <button onClick={loadProcessos} style={styles.selectBtn}>
                Tentar novamente
              </button>
            </div>
          ) : filteredProcessos.length === 0 ? (
            <div style={styles.emptyState}>
              <div style={styles.emptyIcon}>📋</div>
              <p>Nenhum processo S-2500 encontrado</p>
              <p style={{ fontSize: '13px', marginTop: '8px' }}>
                Use o formulário S-2500 para criar um novo processo
              </p>
            </div>
          ) : (
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Nº Processo</th>
                  <th style={styles.th}>CPF Trabalhador</th>
                  <th style={styles.th}>Nome</th>
                  <th style={styles.th}>CNPJ Empregador</th>
                  <th style={styles.th}>Períodos</th>
                  <th style={styles.th}>Status</th>
                  <th style={styles.th}>Ação</th>
                </tr>
              </thead>
              <tbody>
                {filteredProcessos.map((proc) => (
                  <tr 
                    key={proc.id} 
                    style={styles.row}
                    onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#f5f5f5'}
                    onMouseOut={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                  >
                    <td style={styles.td}>
                      <strong>{proc.nrProcTrab || '-'}</strong>
                    </td>
                    <td style={styles.td}>{formatCPF(proc.cpfTrab)}</td>
                    <td style={styles.td}>{proc.nmTrab || '-'}</td>
                    <td style={styles.td}>{formatCNPJ(proc.nrInsc)}</td>
                    <td style={styles.td}>{proc.periodos || 0}</td>
                    <td style={styles.td}>
                      <span style={{
                        ...styles.statusBadge,
                        ...(proc.status === 'completed' ? styles.statusCompleted :
                            proc.status === 'sqlite' ? styles.statusSqlite :
                            styles.statusRascunho)
                      }}>
                        {proc.status === 'completed' ? 'Completo' :
                         proc.status === 'sqlite' ? 'SQLite' : 'Rascunho'}
                      </span>
                    </td>
                    <td style={styles.td}>
                      <button
                        style={{
                          ...styles.selectBtn,
                          ...(converting === proc.id ? { opacity: 0.7 } : {})
                        }}
                        onClick={() => handleSelect(proc)}
                        disabled={converting === proc.id}
                      >
                        {converting === proc.id ? '⏳' : '📥'} Importar
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Footer */}
        <div style={styles.footer}>
          <span style={styles.footerInfo}>
            {filteredProcessos.length} registro(s) encontrado(s)
          </span>
          <button style={styles.cancelBtn} onClick={onClose}>
            Cancelar
          </button>
        </div>
      </div>
    </div>
  );
}
