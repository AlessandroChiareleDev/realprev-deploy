import React, { useState } from 'react';

/**
 * Card que exibe informações do processo consultado via API Datajud (CNJ).
 * Mostra dados extras como nome da vara, classe processual, assuntos, etc.
 * Permite selecionar data de decisão para preencher dtSent.
 */
export default function ProcessoConsultaCard({ dados, onClose, onSelecionarData }) {
  const [dataSelecionada, setDataSelecionada] = useState(null);
  if (!dados) return null;

  const styles = {
    card: {
      backgroundColor: '#f0f7ff',
      border: '1px solid #90caf9',
      borderLeft: '4px solid #1976d2',
      borderRadius: '8px',
      padding: '20px',
      marginTop: '16px',
      position: 'relative'
    },
    header: {
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center',
      marginBottom: '16px'
    },
    title: {
      fontSize: '15px',
      fontWeight: '600',
      color: '#1565c0',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    closeBtn: {
      background: 'none',
      border: 'none',
      fontSize: '18px',
      cursor: 'pointer',
      color: '#999',
      padding: '4px 8px',
      borderRadius: '4px'
    },
    grid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
      gap: '12px'
    },
    field: {
      display: 'flex',
      flexDirection: 'column',
      gap: '2px'
    },
    label: {
      fontSize: '11px',
      fontWeight: '600',
      color: '#666',
      textTransform: 'uppercase',
      letterSpacing: '0.5px'
    },
    value: {
      fontSize: '14px',
      color: '#333',
      fontWeight: '500'
    },
    assuntos: {
      display: 'flex',
      flexWrap: 'wrap',
      gap: '6px',
      marginTop: '2px'
    },
    tag: {
      backgroundColor: '#e3f2fd',
      color: '#1565c0',
      padding: '3px 10px',
      borderRadius: '12px',
      fontSize: '12px',
      fontWeight: '500'
    },
    autoFillBadge: {
      backgroundColor: '#e8f5e9',
      color: '#2e7d32',
      padding: '6px 12px',
      borderRadius: '6px',
      fontSize: '12px',
      fontWeight: '500',
      display: 'flex',
      alignItems: 'center',
      gap: '6px',
      marginTop: '12px',
      border: '1px solid #c8e6c9'
    },
    fullWidth: {
      gridColumn: '1 / -1'
    },
    datasSection: {
      marginTop: '16px',
      padding: '14px',
      backgroundColor: '#fff8e1',
      border: '1px solid #ffe082',
      borderRadius: '8px'
    },
    datasTitle: {
      fontSize: '13px',
      fontWeight: '600',
      color: '#e65100',
      marginBottom: '10px',
      display: 'flex',
      alignItems: 'center',
      gap: '6px'
    },
    dataOption: {
      display: 'flex',
      alignItems: 'center',
      gap: '8px',
      padding: '8px 12px',
      marginBottom: '6px',
      borderRadius: '6px',
      cursor: 'pointer',
      border: '1px solid transparent',
      transition: 'all 0.15s ease'
    },
    dataOptionSelected: {
      backgroundColor: '#e3f2fd',
      border: '1px solid #90caf9'
    },
    dataOptionHover: {
      backgroundColor: '#f5f5f5'
    },
    radioCircle: {
      width: '16px',
      height: '16px',
      borderRadius: '50%',
      border: '2px solid #999',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      flexShrink: 0
    },
    radioCircleSelected: {
      borderColor: '#1976d2'
    },
    radioDot: {
      width: '8px',
      height: '8px',
      borderRadius: '50%',
      backgroundColor: '#1976d2'
    },
    dataTipo: {
      fontSize: '13px',
      fontWeight: '500',
      color: '#333'
    },
    dataDate: {
      fontSize: '13px',
      fontWeight: '600',
      color: '#1565c0',
      marginLeft: 'auto'
    },
    datasNenhuma: {
      fontSize: '13px',
      color: '#777',
      fontStyle: 'italic'
    },
    aplicarBtn: {
      marginTop: '8px',
      padding: '6px 16px',
      backgroundColor: '#1976d2',
      color: '#fff',
      border: 'none',
      borderRadius: '6px',
      fontSize: '13px',
      fontWeight: '500',
      cursor: 'pointer'
    },
    aplicarBtnDisabled: {
      backgroundColor: '#bbb',
      cursor: 'default'
    },
    naoUsarBtn: {
      marginTop: '8px',
      marginLeft: '8px',
      padding: '6px 16px',
      backgroundColor: 'transparent',
      color: '#666',
      border: '1px solid #ccc',
      borderRadius: '6px',
      fontSize: '13px',
      cursor: 'pointer'
    }
  };

  // Formatar data ISO para dd/mm/aaaa
  const formatDate = (isoDate) => {
    if (!isoDate) return '—';
    try {
      const d = new Date(isoDate);
      return d.toLocaleDateString('pt-BR');
    } catch {
      return isoDate;
    }
  };

  return (
    <div style={styles.card}>
      <div style={styles.header}>
        <span style={styles.title}>
          ✅ Dados do Processo (Datajud/CNJ)
        </span>
        {onClose && (
          <button style={styles.closeBtn} onClick={onClose} title="Fechar">
            ✕
          </button>
        )}
      </div>

      <div style={styles.grid}>
        {/* Vara */}
        <div style={styles.field}>
          <span style={styles.label}>Vara / Serventia</span>
          <span style={styles.value}>{dados.nomeVara || '—'}</span>
        </div>

        {/* Tribunal */}
        <div style={styles.field}>
          <span style={styles.label}>Tribunal</span>
          <span style={styles.value}>
            {dados.tribunal || '—'}
            {dados.trtRegiao ? ` (${dados.trtRegiao}ª Região)` : ''}
          </span>
        </div>

        {/* Classe Processual */}
        <div style={styles.field}>
          <span style={styles.label}>Classe Processual</span>
          <span style={styles.value}>{dados.classeProcessual || '—'}</span>
        </div>

        {/* Data Ajuizamento */}
        <div style={styles.field}>
          <span style={styles.label}>Data de Ajuizamento</span>
          <span style={styles.value}>{formatDate(dados.dataAjuizamento)}</span>
        </div>

        {/* Grau */}
        <div style={styles.field}>
          <span style={styles.label}>Grau / Instância</span>
          <span style={styles.value}>{dados.grau || '—'}</span>
        </div>

        {/* Formato */}
        <div style={styles.field}>
          <span style={styles.label}>Formato</span>
          <span style={styles.value}>{dados.formato || '—'}</span>
        </div>

        {/* Assuntos */}
        {dados.assuntos && dados.assuntos.length > 0 && (
          <div style={{ ...styles.field, ...styles.fullWidth }}>
            <span style={styles.label}>Assuntos</span>
            <div style={styles.assuntos}>
              {dados.assuntos.map((assunto, i) => (
                <span key={i} style={styles.tag}>{assunto}</span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Seção de datas de decisão */}
      {dados.datasDecisao && dados.datasDecisao.length > 0 ? (
        <div style={styles.datasSection}>
          <div style={styles.datasTitle}>
            📋 Datas de Decisão encontradas — selecione para preencher "Data da Sentença":
          </div>
          {dados.datasDecisao.map((dd, i) => {
            const isSelected = dataSelecionada === i;
            return (
              <div
                key={i}
                style={{
                  ...styles.dataOption,
                  ...(isSelected ? styles.dataOptionSelected : {})
                }}
                onClick={() => setDataSelecionada(i)}
              >
                <div style={{
                  ...styles.radioCircle,
                  ...(isSelected ? styles.radioCircleSelected : {})
                }}>
                  {isSelected && <div style={styles.radioDot} />}
                </div>
                <span style={styles.dataTipo}>
                  {dd.tipo}
                  <span style={{ fontSize: '11px', color: '#999', marginLeft: '6px' }}>
                    (cód. {dd.codigo})
                  </span>
                </span>
                <span style={styles.dataDate}>{dd.data}</span>
              </div>
            );
          })}
          <div style={{ display: 'flex', alignItems: 'center', marginTop: '4px' }}>
            <button
              style={{
                ...styles.aplicarBtn,
                ...(dataSelecionada === null ? styles.aplicarBtnDisabled : {})
              }}
              disabled={dataSelecionada === null}
              onClick={() => {
                if (dataSelecionada !== null && onSelecionarData) {
                  onSelecionarData(dados.datasDecisao[dataSelecionada].dataValor);
                }
              }}
            >
              ✓ Aplicar como Data da Sentença
            </button>
            <button
              style={styles.naoUsarBtn}
              onClick={() => setDataSelecionada(null)}
            >
              Limpar seleção
            </button>
          </div>
        </div>
      ) : (
        <div style={{ ...styles.datasSection, backgroundColor: '#f5f5f5', borderColor: '#e0e0e0' }}>
          <span style={styles.datasNenhuma}>
            ℹ️ Nenhuma data de decisão/sentença encontrada nos movimentos deste processo.
            Preencha manualmente o campo "Data da Sentença".
          </span>
        </div>
      )}

      <div style={styles.autoFillBadge}>
        ✅ Campos UF da Vara, Município e ID da Vara preenchidos automaticamente
        {dataSelecionada !== null && (
          <span style={{ marginLeft: '8px' }}>
            | 📅 Data da Sentença: {dados.datasDecisao[dataSelecionada].data}
          </span>
        )}
      </div>
    </div>
  );
}
