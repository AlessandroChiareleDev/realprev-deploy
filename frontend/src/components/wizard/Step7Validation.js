import React, { useEffect, useState, useCallback, useRef } from 'react';
import { useWizard } from './WizardContext';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

/**
 * Step 7: Revisão Final e Salvamento S-2500
 * MEGA GLOW UP - Design moderno com resumo completo
 */
export default function Step7Validation() {
  const { formData, companyId, employeeId, processoId, setProcessoId } = useWizard();
  const [validationResult, setValidationResult] = useState({ errors: [], warnings: [], isValid: false });
  const [isSaving, setIsSaving] = useState(false);
  const [saveResult, setSaveResult] = useState(null);
  const hasValidated = useRef(false);

  // ============================================================================
  // VALIDAÇÕES
  // ============================================================================
  const validateForm = useCallback(() => {
    const errors = [];
    const warnings = [];

    // Step 1 - Empregador
    if (!formData.ideEmpregador?.nrInsc) {
      errors.push({ step: 1, field: 'nrInsc', message: 'CNPJ/CPF do empregador é obrigatório' });
    }

    // Step 2 - Processo
    if (!formData.infoProcesso?.nrProcTrab) {
      errors.push({ step: 2, field: 'nrProcTrab', message: 'Número do processo é obrigatório' });
    }

    // Step 3 - Trabalhador
    if (!formData.ideTrab?.cpfTrab) {
      errors.push({ step: 3, field: 'cpfTrab', message: 'CPF do trabalhador é obrigatório' });
    }
    if (!formData.ideTrab?.nmTrab) {
      errors.push({ step: 3, field: 'nmTrab', message: 'Nome do trabalhador é obrigatório' });
    }

    // Step 4 - Contrato
    if (!formData.infoContr?.tpContr) {
      errors.push({ step: 4, field: 'tpContr', message: 'Tipo de contrato é obrigatório' });
    }
    if (!formData.infoContr?.codCateg) {
      errors.push({ step: 4, field: 'codCateg', message: 'Categoria do trabalhador é obrigatória' });
    }

    const isValid = errors.length === 0;
    setValidationResult({ errors, warnings, isValid });
  }, [formData]);

  // Validar apenas uma vez ao montar o componente
  useEffect(() => {
    if (!hasValidated.current) {
      hasValidated.current = true;
      validateForm();
    }
  }, [validateForm]);

  // ============================================================================
  // SALVAR VIA TABELAS NORMALIZADAS (sem JSON blob)
  // ============================================================================
  const handleSave = async () => {
    setIsSaving(true);
    setSaveResult(null);

    try {
      const token = localStorage.getItem('access_token');
      const headers = {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      };

      // Garantir que o processo existe
      let pid = processoId;
      if (!pid) {
        // Criar processo vazio
        const createResponse = await fetch(`${API_URL}/api/s2500/processos`, {
          method: 'POST',
          headers,
          body: JSON.stringify({
            company_id: companyId ? parseInt(companyId) : null,
            employee_id: employeeId ? parseInt(employeeId) : null
          })
        });
        if (!createResponse.ok) {
          const err = await createResponse.json();
          throw new Error(err.detail || 'Falha ao criar processo');
        }
        const createData = await createResponse.json();
        pid = createData.id || createData.processo_id;
        if (pid) setProcessoId(pid);
      }

      // Salvar TODOS os steps via endpoint save-all (tabelas normalizadas)
      const response = await fetch(`${API_URL}/api/s2500/${pid}/save-all`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          formData,
          status: 'rascunho'
        })
      });

      if (response.ok) {
        const data = await response.json();
        const savedId = data.draft_id || String(pid);
        setSaveResult({ 
          success: true, 
          message: `✅ Salvo com sucesso! ID: ${String(savedId).slice(-8) || 'OK'}` 
        });
      } else {
        const error = await response.json();
        setSaveResult({ 
          success: false, 
          message: `❌ Erro: ${error.detail || 'Falha ao salvar'}` 
        });
      }
    } catch (error) {
      setSaveResult({ 
        success: false, 
        message: `❌ Erro de conexão: ${error.message}` 
      });
    } finally {
      setIsSaving(false);
    }
  };

  // ============================================================================
  // FORMATTERS
  // ============================================================================
  const formatCPF = (cpf) => {
    if (!cpf) return '-';
    const d = cpf.replace(/\D/g, '');
    return d.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
  };

  const formatCNPJ = (cnpj) => {
    if (!cnpj) return '-';
    const d = cnpj.replace(/\D/g, '');
    if (d.length === 14) {
      return d.replace(/(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})/, '$1.$2.$3/$4-$5');
    }
    return formatCPF(cnpj);
  };

  const formatDateBR = (dateStr) => {
    if (!dateStr) return '-';
    const parts = dateStr.split('-');
    if (parts.length === 3) return `${parts[2]}/${parts[1]}/${parts[0]}`;
    return dateStr;
  };

  const formatCompBR = (compStr) => {
    if (!compStr) return '-';
    const parts = compStr.split('-');
    if (parts.length === 2) return `${parts[1]}/${parts[0]}`;
    return compStr;
  };

  const formatMoney = (value) => {
    if (!value) return 'R$ 0,00';
    const num = parseFloat(value);
    return num.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
  };

  // ============================================================================
  // DADOS PARA EXIBIÇÃO
  // ============================================================================
  const getOrigemLabel = () => {
    const origem = formData.infoProcesso?.origem;
    const map = {
      '1': '⚖️ Justiça do Trabalho',
      '2': '🤝 CCP/NINTER'
    };
    return map[origem] || '-';
  };

  const getTpContrLabel = () => {
    const tp = formData.infoContr?.tpContr;
    const map = {
      '1': '1 - Trabalhador com vínculo formalizado',
      '2': '2 - Trabalhador sem vínculo (TSVE)',
      '3': '3 - Estabilidade',
      '4': '4 - Alteração data admissão',
      '5': '5 - Reconhecimento de vínculo',
      '6': '6 - TSVE sem vínculo',
      '7': '7 - Demais tipos',
      '8': '8 - Responsabilidade indireta',
      '9': '9 - Unicidade contratual'
    };
    return map[tp] || tp || '-';
  };

  const getAmbienteLabel = () => {
    // ideEvento automático — tpAmb vem do config do servidor (padrão S-2501)
    return '🟢 Homologação/Testes (automático)';
  };

  const getTipoEventoLabel = () => {
    // ideEvento automático — indRetif determinado na geração do XML
    return '📄 Original (automático)';
  };

  const getTotalPeriodos = () => {
    return formData.infoContr?.ideEstab?.infoVlr?.idePeriodo?.length || 0;
  };

  const getTotalBcCp = () => {
    const periodos = formData.infoContr?.ideEstab?.infoVlr?.idePeriodo || [];
    let total = 0;
    periodos.forEach(p => {
      total += parseFloat(p.baseCalculo?.vrBcCpMensal || 0);
      total += parseFloat(p.baseCalculo?.vrBcCp13 || 0);
    });
    return total;
  };

  // ============================================================================
  // STYLES
  // ============================================================================
  const styles = {
    container: {
      padding: '0'
    },
    header: {
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      borderRadius: '16px',
      padding: '24px 32px',
      marginBottom: '24px',
      color: 'white',
      boxShadow: '0 8px 32px rgba(102, 126, 234, 0.3)'
    },
    headerTitle: {
      fontSize: '24px',
      fontWeight: '700',
      margin: '0 0 8px 0',
      display: 'flex',
      alignItems: 'center',
      gap: '12px'
    },
    headerSubtitle: {
      fontSize: '14px',
      opacity: 0.9,
      margin: 0
    },
    statusBanner: {
      display: 'flex',
      alignItems: 'center',
      gap: '16px',
      padding: '20px 24px',
      borderRadius: '12px',
      marginBottom: '24px'
    },
    statusValid: {
      background: 'linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%)',
      border: '2px solid #28a745'
    },
    statusInvalid: {
      background: 'linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%)',
      border: '2px solid #dc3545'
    },
    statusIcon: {
      fontSize: '48px'
    },
    statusText: {
      fontSize: '18px',
      fontWeight: '600'
    },
    grid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
      gap: '20px',
      marginBottom: '24px'
    },
    card: {
      background: 'white',
      borderRadius: '12px',
      padding: '20px',
      boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
      border: '1px solid #e8e8e8'
    },
    cardTitle: {
      fontSize: '16px',
      fontWeight: '600',
      color: '#333',
      marginBottom: '16px',
      paddingBottom: '12px',
      borderBottom: '2px solid #667eea',
      display: 'flex',
      alignItems: 'center',
      gap: '10px'
    },
    cardRow: {
      display: 'flex',
      justifyContent: 'space-between',
      padding: '10px 0',
      borderBottom: '1px solid #f0f0f0',
      fontSize: '14px'
    },
    cardLabel: {
      color: '#666',
      fontWeight: '500'
    },
    cardValue: {
      color: '#333',
      fontWeight: '600',
      textAlign: 'right',
      maxWidth: '200px',
      wordBreak: 'break-word'
    },
    errorSection: {
      background: '#fff5f5',
      borderRadius: '12px',
      padding: '20px',
      marginBottom: '24px',
      border: '1px solid #fed7d7'
    },
    warningSection: {
      background: '#fffaf0',
      borderRadius: '12px',
      padding: '20px',
      marginBottom: '24px',
      border: '1px solid #feebc8'
    },
    errorItem: {
      display: 'flex',
      alignItems: 'center',
      gap: '12px',
      padding: '12px',
      background: 'white',
      borderRadius: '8px',
      marginBottom: '8px',
      border: '1px solid #fed7d7'
    },
    warningItem: {
      display: 'flex',
      alignItems: 'center',
      gap: '12px',
      padding: '12px',
      background: 'white',
      borderRadius: '8px',
      marginBottom: '8px',
      border: '1px solid #feebc8'
    },
    badge: {
      padding: '4px 10px',
      borderRadius: '20px',
      fontSize: '11px',
      fontWeight: '600',
      color: 'white'
    },
    badgeError: {
      background: '#dc3545'
    },
    badgeWarning: {
      background: '#ff9800'
    },
    saveSection: {
      background: 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)',
      borderRadius: '16px',
      padding: '32px',
      textAlign: 'center',
      border: '2px dashed #dee2e6',
      marginTop: '24px'
    },
    saveButton: {
      background: 'linear-gradient(135deg, #28a745 0%, #20c997 100%)',
      color: 'white',
      border: 'none',
      padding: '16px 48px',
      fontSize: '18px',
      fontWeight: '700',
      borderRadius: '12px',
      cursor: 'pointer',
      display: 'inline-flex',
      alignItems: 'center',
      gap: '12px',
      boxShadow: '0 4px 15px rgba(40, 167, 69, 0.4)',
      transition: 'all 0.3s ease'
    },
    saveButtonDisabled: {
      background: '#6c757d',
      cursor: 'not-allowed',
      boxShadow: 'none'
    },
    saveResult: {
      marginTop: '20px',
      padding: '16px 24px',
      borderRadius: '8px',
      fontSize: '16px',
      fontWeight: '600'
    },
    saveSuccess: {
      background: '#d4edda',
      color: '#155724',
      border: '1px solid #c3e6cb'
    },
    saveError: {
      background: '#f8d7da',
      color: '#721c24',
      border: '1px solid #f5c6cb'
    },
    infoBox: {
      background: '#e3f2fd',
      borderRadius: '8px',
      padding: '16px',
      marginTop: '20px',
      fontSize: '14px',
      color: '#1565c0',
      lineHeight: '1.6'
    },
    highlightValue: {
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      color: 'white',
      padding: '4px 12px',
      borderRadius: '6px',
      fontWeight: '700'
    }
  };

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <h2 style={styles.headerTitle}>
          📋 Resumo do Processo Trabalhista S-2500
        </h2>
        <p style={styles.headerSubtitle}>
          Revise todas as informações antes de salvar no repositório
        </p>
      </div>

      {/* Status Banner */}
      <div style={{
        ...styles.statusBanner,
        ...(validationResult.isValid ? styles.statusValid : styles.statusInvalid)
      }}>
        <div style={styles.statusIcon}>
          {validationResult.isValid ? '✅' : '❌'}
        </div>
        <div>
          <div style={{ ...styles.statusText, color: validationResult.isValid ? '#155724' : '#721c24' }}>
            {validationResult.isValid 
              ? 'Dados válidos! Pronto para salvar.' 
              : `${validationResult.errors.length} erro(s) encontrado(s)`}
          </div>
          <div style={{ fontSize: '13px', color: '#666', marginTop: '4px' }}>
            {validationResult.warnings.length > 0 && `${validationResult.warnings.length} aviso(s)`}
          </div>
        </div>
      </div>

      {/* Erros */}
      {validationResult.errors.length > 0 && (
        <div style={styles.errorSection}>
          <h3 style={{ margin: '0 0 16px 0', color: '#c53030', fontSize: '16px' }}>
            ❌ Erros que impedem o salvamento
          </h3>
          {validationResult.errors.map((error, idx) => (
            <div key={idx} style={styles.errorItem}>
              <span style={{ ...styles.badge, ...styles.badgeError }}>Step {error.step}</span>
              <span style={{ color: '#c53030' }}>{error.message}</span>
            </div>
          ))}
        </div>
      )}

      {/* Avisos */}
      {validationResult.warnings.length > 0 && (
        <div style={styles.warningSection}>
          <h3 style={{ margin: '0 0 16px 0', color: '#c05621', fontSize: '16px' }}>
            ⚠️ Avisos importantes
          </h3>
          {validationResult.warnings.map((warning, idx) => (
            <div key={idx} style={styles.warningItem}>
              <span style={{ ...styles.badge, ...styles.badgeWarning }}>Step {warning.step}</span>
              <span style={{ color: '#c05621' }}>{warning.message}</span>
            </div>
          ))}
        </div>
      )}

      {/* Cards de Resumo */}
      <div style={styles.grid}>
        {/* Empregador */}
        <div style={styles.card}>
          <div style={styles.cardTitle}>🏢 Empregador</div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>CNPJ/CPF</span>
            <span style={styles.cardValue}>
              {formData.ideEmpregador?.tpInsc === '1' 
                ? formatCNPJ(formData.ideEmpregador?.nrInsc)
                : formatCPF(formData.ideEmpregador?.nrInsc)}
            </span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Tipo Inscrição</span>
            <span style={styles.cardValue}>
              {formData.ideEmpregador?.tpInsc === '1' ? 'CNPJ' : 'CPF'}
            </span>
          </div>
        </div>

        {/* Trabalhador */}
        <div style={styles.card}>
          <div style={styles.cardTitle}>👤 Trabalhador</div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Nome</span>
            <span style={styles.cardValue}>{formData.ideTrab?.nmTrab || '-'}</span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>CPF</span>
            <span style={styles.cardValue}>{formatCPF(formData.ideTrab?.cpfTrab)}</span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Nascimento</span>
            <span style={styles.cardValue}>{formatDateBR(formData.ideTrab?.dtNascto)}</span>
          </div>
        </div>

        {/* Processo */}
        <div style={styles.card}>
          <div style={styles.cardTitle}>⚖️ Processo Trabalhista</div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Número</span>
            <span style={styles.cardValue}>{formData.infoProcesso?.nrProcTrab || '-'}</span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Origem</span>
            <span style={styles.cardValue}>{getOrigemLabel()}</span>
          </div>
          {formData.infoProcesso?.origem === '1' && (
            <>
              <div style={styles.cardRow}>
                <span style={styles.cardLabel}>Data Sentença</span>
                <span style={styles.cardValue}>
                  {formatDateBR(formData.infoProcesso?.dadosCompl?.infoProcJud?.dtSent)}
                </span>
              </div>
              <div style={styles.cardRow}>
                <span style={styles.cardLabel}>Vara</span>
                <span style={styles.cardValue}>
                  {formData.infoProcesso?.dadosCompl?.infoProcJud?.idVara || '-'}
                </span>
              </div>
            </>
          )}
        </div>

        {/* Contrato */}
        <div style={styles.card}>
          <div style={styles.cardTitle}>📄 Contrato</div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Tipo</span>
            <span style={styles.cardValue}>{getTpContrLabel()}</span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Categoria</span>
            <span style={styles.cardValue}>{formData.infoContr?.codCateg || '-'}</span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Matrícula</span>
            <span style={styles.cardValue}>{formData.infoContr?.matricula || '-'}</span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>No eSocial?</span>
            <span style={styles.cardValue}>
              {formData.infoContr?.indContr === 'S' ? '✅ Sim' : '❌ Não'}
            </span>
          </div>
        </div>

        {/* Evento */}
        <div style={styles.card}>
          <div style={styles.cardTitle}>📋 Evento</div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Tipo</span>
            <span style={styles.cardValue}>{getTipoEventoLabel()}</span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Ambiente</span>
            <span style={styles.cardValue}>{getAmbienteLabel()}</span>
          </div>

        </div>

        {/* Valores */}
        <div style={styles.card}>
          <div style={styles.cardTitle}>💰 Valores e Tributos</div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Períodos</span>
            <span style={{ ...styles.cardValue, ...styles.highlightValue }}>
              {getTotalPeriodos()} mês(es)
            </span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Total BC CP</span>
            <span style={styles.cardValue}>{formatMoney(getTotalBcCp())}</span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Comp. Inicial</span>
            <span style={styles.cardValue}>
              {formatCompBR(formData.infoContr?.ideEstab?.infoVlr?.compIni)}
            </span>
          </div>
          <div style={styles.cardRow}>
            <span style={styles.cardLabel}>Comp. Final</span>
            <span style={styles.cardValue}>
              {formatCompBR(formData.infoContr?.ideEstab?.infoVlr?.compFim)}
            </span>
          </div>
        </div>
      </div>

      {/* Seção de Salvamento */}
      <div style={styles.saveSection}>
        <h3 style={{ margin: '0 0 16px 0', fontSize: '20px', color: '#333' }}>
          💾 Salvar no Repositório
        </h3>
        <p style={{ margin: '0 0 24px 0', color: '#666', fontSize: '14px' }}>
          Os dados serão salvos e ficarão disponíveis no Repositório WebService S-2500
        </p>
        
        <button
          onClick={handleSave}
          disabled={!validationResult.isValid || isSaving}
          style={{
            ...styles.saveButton,
            ...(!validationResult.isValid || isSaving ? styles.saveButtonDisabled : {})
          }}
        >
          {isSaving ? (
            <>⏳ Salvando...</>
          ) : (
            <>💾 SALVAR NO REPOSITÓRIO</>
          )}
        </button>

        {saveResult && (
          <div style={{
            ...styles.saveResult,
            ...(saveResult.success ? styles.saveSuccess : styles.saveError)
          }}>
            {saveResult.message}
          </div>
        )}

        <div style={styles.infoBox}>
          <strong>📍 Próximos passos após salvar:</strong><br/>
          1. Clique em <strong>"Próximo"</strong> para ir ao <strong>Step 8 - Repositório</strong><br/>
          2. Visualize todos os eventos S-2500 gerados<br/>
          3. Gere XML, assine digitalmente e envie para o eSocial
        </div>
      </div>
    </div>
  );
}
