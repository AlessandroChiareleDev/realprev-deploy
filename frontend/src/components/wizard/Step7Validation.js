import React, { useEffect, useState } from 'react';
import { useWizard } from './WizardContext';

/**
 * Step 7: Validação e Revisão S-2500
 */
export default function Step7Validation() {
  const { formData, updateFormData } = useWizard();
  const [validationResult, setValidationResult] = useState({ errors: [], warnings: [], isValid: false });

  useEffect(() => {
    validateForm();
  }, [formData]);

  const validateForm = () => {
    const errors = [];
    const warnings = [];

    // Validar Step 1 - Evento
    if (!formData.ideEvento?.indRetif) {
      errors.push({ step: 1, field: 'indRetif', message: 'Tipo de arquivo é obrigatório' });
    }
    if (!formData.ideEvento?.tpAmb) {
      errors.push({ step: 1, field: 'tpAmb', message: 'Ambiente é obrigatório' });
    }
    if (formData.ideEvento?.indRetif === '2' && !formData.ideEvento?.nrRecibo) {
      errors.push({ step: 1, field: 'nrRecibo', message: 'Número do recibo é obrigatório para retificação' });
    }

    // Validar Step 2 - Empregador
    if (!formData.ideEmpregador?.tpInsc) {
      errors.push({ step: 2, field: 'tpInsc', message: 'Tipo de inscrição do empregador é obrigatório' });
    }
    if (!formData.ideEmpregador?.nrInsc) {
      errors.push({ step: 2, field: 'nrInsc', message: 'Número de inscrição do empregador é obrigatório' });
    } else {
      const nrInsc = formData.ideEmpregador.nrInsc.replace(/\D/g, '');
      if (formData.ideEmpregador?.tpInsc === '1' && nrInsc.length !== 14) {
        errors.push({ step: 2, field: 'nrInsc', message: 'CNPJ deve ter 14 dígitos' });
      }
      if (formData.ideEmpregador?.tpInsc === '2' && nrInsc.length !== 11) {
        errors.push({ step: 2, field: 'nrInsc', message: 'CPF deve ter 11 dígitos' });
      }
    }

    // Validar Step 3 - Processo
    if (!formData.infoProcesso?.origem) {
      errors.push({ step: 3, field: 'origem', message: 'Origem do processo é obrigatória' });
    }
    if (!formData.infoProcesso?.nrProcTrab) {
      errors.push({ step: 3, field: 'nrProcTrab', message: 'Número do processo é obrigatório' });
    }
    if (formData.infoProcesso?.origem === '1') {
      if (!formData.infoProcesso?.dadosCompl?.infoProcJud?.dtSent) {
        errors.push({ step: 3, field: 'dtSent', message: 'Data da sentença é obrigatória' });
      }
      if (!formData.infoProcesso?.dadosCompl?.infoProcJud?.ufVara) {
        errors.push({ step: 3, field: 'ufVara', message: 'UF da vara é obrigatória' });
      }
    }

    // Validar Step 4 - Trabalhador
    if (!formData.ideTrab?.cpfTrab) {
      errors.push({ step: 4, field: 'cpfTrab', message: 'CPF do trabalhador é obrigatório' });
    } else if (formData.ideTrab.cpfTrab.replace(/\D/g, '').length !== 11) {
      errors.push({ step: 4, field: 'cpfTrab', message: 'CPF deve ter 11 dígitos' });
    }
    if (!formData.ideTrab?.nmTrab) {
      errors.push({ step: 4, field: 'nmTrab', message: 'Nome do trabalhador é obrigatório' });
    }

    // Validar Step 5 - Contrato
    if (!formData.infoContr?.tpContr) {
      errors.push({ step: 5, field: 'tpContr', message: 'Tipo de contrato é obrigatório' });
    }
    if (!formData.infoContr?.codCateg) {
      errors.push({ step: 5, field: 'codCateg', message: 'Categoria do trabalhador é obrigatória' });
    }

    // ============================================
    // REGRAS ESPECÍFICAS DO XSD S-2500
    // ============================================
    const tpContr = formData.infoContr?.tpContr;
    const indContr = formData.infoContr?.indContr;
    const ideResp = formData.ideEmpregador?.ideResp;
    const indReperc = formData.infoContr?.ideEstab?.infoVlr?.indReperc;
    const idePeriodo = formData.infoContr?.ideEstab?.infoVlr?.idePeriodo || [];
    const compIni = formData.infoContr?.ideEstab?.infoVlr?.compIni;
    const compFim = formData.infoContr?.ideEstab?.infoVlr?.compFim;

    // Regra: tpContr 1,2,3,4 exige indContr = S
    if (['1', '2', '3', '4'].includes(tpContr) && indContr !== 'S') {
      errors.push({ 
        step: 5, 
        field: 'indContr', 
        message: `Tipo de contrato ${tpContr} exige que o contrato esteja cadastrado no eSocial (indContr = S)` 
      });
    }

    // Regra: tpContr 8 exige indContr = N
    if (tpContr === '8' && indContr !== 'N') {
      errors.push({ 
        step: 5, 
        field: 'indContr', 
        message: 'Responsabilidade indireta (tpContr=8) exige indContr = N' 
      });
    }

    // Regra: tpContr 6 ou 8 exige grupo ideResp (responsável direto)
    if (['6', '8'].includes(tpContr)) {
      if (tpContr === '8' && !ideResp) {
        errors.push({ 
          step: 2, 
          field: 'ideResp', 
          message: 'Responsabilidade indireta (tpContr=8) exige informar o responsável direto (ideResp)' 
        });
      }
      if (tpContr === '6' && !ideResp) {
        warnings.push({ 
          step: 2, 
          message: 'TSVE sem vínculo (tpContr=6) pode exigir ideResp em alguns casos' 
        });
      }
    }

    // Regra: tpContr 2 ou 4 exige dtAdmOrig
    if (['2', '4'].includes(tpContr) && !formData.infoContr?.dtAdmOrig) {
      errors.push({ 
        step: 5, 
        field: 'dtAdmOrig', 
        message: 'Data de admissão original é obrigatória para alteração de data de admissão' 
      });
    }

    // Regra: indReperc 1 ou 5 exige idePeriodo
    if (['1', '5'].includes(indReperc)) {
      if (idePeriodo.length === 0) {
        errors.push({ 
          step: 6, 
          field: 'idePeriodo', 
          message: 'Decisão com repercussão tributária exige preenchimento dos períodos (idePeriodo)' 
        });
      }
      // Validar quantidade de períodos vs compIni/compFim
      if (compIni && compFim) {
        const calcMonths = (ini, fim) => {
          const [anoIni, mesIni] = ini.split('-').map(Number);
          const [anoFim, mesFim] = fim.split('-').map(Number);
          return (anoFim - anoIni) * 12 + (mesFim - mesIni) + 1;
        };
        const expectedMonths = calcMonths(compIni, compFim);
        if (idePeriodo.length !== expectedMonths) {
          warnings.push({ 
            step: 6, 
            message: `Período de ${compIni} a ${compFim} deveria ter ${expectedMonths} meses, mas há ${idePeriodo.length} períodos informados` 
          });
        }
      }
    }

    // Regra: indReperc 2,3,4 NÃO deve ter idePeriodo com bases
    if (['2', '3', '4'].includes(indReperc) && idePeriodo.length > 0) {
      warnings.push({ 
        step: 6, 
        message: 'Decisão sem repercussão tributária/FGTS não necessita de períodos detalhados' 
      });
    }

    // Regra: Categoria 111 (intermitente) exige infoInterm
    if (formData.infoContr?.codCateg === '111') {
      const hasInfoInterm = idePeriodo.some(p => p.infoInterm && p.infoInterm.length > 0);
      if (!hasInfoInterm && ['1', '5'].includes(indReperc)) {
        warnings.push({ 
          step: 6, 
          message: 'Trabalhador intermitente (cat. 111) deve informar dias trabalhados (infoInterm)' 
        });
      }
    }

    // Regra: tpContr 5 (reconhecimento vínculo) - warning sobre S-2200
    if (tpContr === '5' && indContr === 'N') {
      warnings.push({ 
        step: 5, 
        message: 'Reconhecimento de vínculo (tpContr=5): certifique-se de enviar S-2200 (admissão) antes do S-2500' 
      });
    }

    // ============================================
    // VALIDAÇÕES ADICIONAIS DO XSD
    // ============================================

    // Regra: tpContr 9 (unicidade contratual) exige unicContr
    const unicContr = formData.infoContr?.unicContr || [];
    if (tpContr === '9') {
      if (unicContr.length === 0) {
        errors.push({ 
          step: 5, 
          field: 'unicContr', 
          message: 'Unicidade contratual (tpContr=9) exige informar os contratos unificados' 
        });
      }
      // Cada unicContr precisa de matUnic, codCateg, dtInicio
      unicContr.forEach((uc, idx) => {
        if (!uc.matUnic) {
          errors.push({ step: 5, field: 'unicContr', message: `Contrato unificado #${idx+1}: matrícula é obrigatória` });
        }
        if (!uc.codCateg) {
          errors.push({ step: 5, field: 'unicContr', message: `Contrato unificado #${idx+1}: categoria é obrigatória` });
        }
        if (!uc.dtInicio) {
          errors.push({ step: 5, field: 'unicContr', message: `Contrato unificado #${idx+1}: data início é obrigatória` });
        }
      });
    }

    // Regra: indCateg=S ou indNatAtiv=S exige mudCategAtiv
    const indCateg = formData.infoContr?.indCateg;
    const indNatAtiv = formData.infoContr?.indNatAtiv;
    const mudCategAtiv = formData.infoContr?.mudCategAtiv || [];
    
    if (indCateg === 'S' || indNatAtiv === 'S') {
      if (mudCategAtiv.length === 0) {
        errors.push({ 
          step: 5, 
          field: 'mudCategAtiv', 
          message: 'Mudança de categoria/atividade exige informar ao menos uma alteração' 
        });
      }
      // Cada mudCategAtiv precisa de codCateg, natAtividade, dtMudCategAtiv
      mudCategAtiv.forEach((mc, idx) => {
        if (!mc.codCateg) {
          errors.push({ step: 5, field: 'mudCategAtiv', message: `Mudança #${idx+1}: categoria é obrigatória` });
        }
        if (!mc.natAtividade) {
          errors.push({ step: 5, field: 'mudCategAtiv', message: `Mudança #${idx+1}: natureza da atividade é obrigatória` });
        }
        if (!mc.dtMudCategAtiv) {
          errors.push({ step: 5, field: 'mudCategAtiv', message: `Mudança #${idx+1}: data da mudança é obrigatória` });
        }
      });
    }

    // Regra: ideResp obrigatório quando tpContr=8
    if (tpContr === '8') {
      if (!ideResp || !ideResp.tpInsc || !ideResp.nrInsc) {
        errors.push({ 
          step: 2, 
          field: 'ideResp', 
          message: 'Responsabilidade indireta (tpContr=8) exige informar o responsável direto completo (tpInsc e nrInsc)' 
        });
      }
    }

    // Regra: tpContr 6 não precisa de infoVinc
    if (tpContr === '6' && indContr === 'N') {
      // OK - não precisa de infoVinc para TSVE sem vínculo
    } else if (indContr === 'N' && tpContr !== '6') {
      // Verificar se infoCompl tem os campos obrigatórios
      const infoCompl = formData.infoContr?.infoCompl || {};
      if (!infoCompl.codCBO) {
        errors.push({ step: 5, field: 'codCBO', message: 'CBO é obrigatório quando contrato não está no eSocial' });
      }
      if (!infoCompl.natAtividade) {
        errors.push({ step: 5, field: 'natAtividade', message: 'Natureza da atividade é obrigatória quando contrato não está no eSocial' });
      }
      
      const infoVinc = infoCompl.infoVinc || {};
      if (!infoVinc.tpRegTrab) {
        errors.push({ step: 5, field: 'tpRegTrab', message: 'Regime trabalhista é obrigatório' });
      }
      if (!infoVinc.tpRegPrev) {
        errors.push({ step: 5, field: 'tpRegPrev', message: 'Regime previdenciário é obrigatório' });
      }
      if (!infoVinc.dtAdm) {
        errors.push({ step: 5, field: 'dtAdm', message: 'Data de admissão é obrigatória' });
      }
    }

    // Validar Step 6 - Períodos
    // idePeriodo já foi definido no início da função (linha 87)
    if (!idePeriodo || idePeriodo.length === 0) {
      // Só é erro se indReperc exigir
      if (['1', '5'].includes(indReperc)) {
        errors.push({ step: 6, field: 'periodos', message: 'Adicione pelo menos um período de apuração' });
      }
    }

    // Warnings
    if (formData.ideEvento?.tpAmb === '1') {
      warnings.push({ step: 1, message: 'Atenção: Evento será enviado para PRODUÇÃO' });
    }
    if (!formData.infoContr?.matricula && ['1', '2', '3', '4'].includes(tpContr)) {
      warnings.push({ step: 5, message: 'Matrícula não informada - recomendado para identificação' });
    }

    const isValid = errors.length === 0;
    setValidationResult({ errors, warnings, isValid });
    updateFormData('validacao', { errors, warnings, isValid });
  };

  const styles = {
    container: {
      padding: '20px'
    },
    section: {
      backgroundColor: '#fff',
      borderRadius: '8px',
      padding: '24px',
      marginBottom: '20px',
      border: '1px solid #e0e0e0'
    },
    sectionTitle: {
      fontSize: '16px',
      fontWeight: '600',
      color: '#1976d2',
      marginBottom: '20px',
      paddingBottom: '10px',
      borderBottom: '2px solid #e3f2fd'
    },
    statusBox: {
      padding: '20px',
      borderRadius: '8px',
      marginBottom: '20px',
      textAlign: 'center'
    },
    statusValid: {
      backgroundColor: '#e8f5e9',
      border: '2px solid #4caf50'
    },
    statusInvalid: {
      backgroundColor: '#ffebee',
      border: '2px solid #f44336'
    },
    statusIcon: {
      fontSize: '48px',
      marginBottom: '10px'
    },
    statusText: {
      fontSize: '18px',
      fontWeight: '600'
    },
    errorList: {
      listStyle: 'none',
      padding: 0,
      margin: 0
    },
    errorItem: {
      padding: '12px 16px',
      marginBottom: '8px',
      backgroundColor: '#ffebee',
      borderLeft: '4px solid #f44336',
      borderRadius: '4px',
      display: 'flex',
      alignItems: 'center',
      gap: '10px'
    },
    warningItem: {
      padding: '12px 16px',
      marginBottom: '8px',
      backgroundColor: '#fff3e0',
      borderLeft: '4px solid #ff9800',
      borderRadius: '4px',
      display: 'flex',
      alignItems: 'center',
      gap: '10px'
    },
    stepBadge: {
      backgroundColor: '#f44336',
      color: 'white',
      padding: '2px 8px',
      borderRadius: '12px',
      fontSize: '11px',
      fontWeight: '600'
    },
    stepBadgeWarning: {
      backgroundColor: '#ff9800',
      color: 'white',
      padding: '2px 8px',
      borderRadius: '12px',
      fontSize: '11px',
      fontWeight: '600'
    },
    reviewGrid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(2, 1fr)',
      gap: '20px'
    },
    reviewCard: {
      backgroundColor: '#f5f5f5',
      borderRadius: '8px',
      padding: '16px'
    },
    reviewTitle: {
      fontSize: '14px',
      fontWeight: '600',
      color: '#333',
      marginBottom: '12px',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    reviewItem: {
      display: 'flex',
      justifyContent: 'space-between',
      padding: '8px 0',
      borderBottom: '1px solid #e0e0e0',
      fontSize: '13px'
    },
    reviewLabel: {
      color: '#666'
    },
    reviewValue: {
      fontWeight: '500',
      color: '#333'
    }
  };

  const formatCPF = (cpf) => {
    if (!cpf) return '-';
    const digits = cpf.replace(/\D/g, '');
    return digits.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
  };

  return (
    <div>
      {/* Status da Validação */}
      <div style={{
        ...styles.statusBox,
        ...(validationResult.isValid ? styles.statusValid : styles.statusInvalid)
      }}>
        <div style={styles.statusIcon}>
          {validationResult.isValid ? '✅' : '❌'}
        </div>
        <div style={{ ...styles.statusText, color: validationResult.isValid ? '#2e7d32' : '#c62828' }}>
          {validationResult.isValid ? 'Evento válido para geração' : `${validationResult.errors.length} erro(s) encontrado(s)`}
        </div>
      </div>

      {/* Erros */}
      {validationResult.errors.length > 0 && (
        <div style={styles.section}>
          <h3 style={{ ...styles.sectionTitle, color: '#c62828' }}>❌ Erros de Validação</h3>
          <ul style={styles.errorList}>
            {validationResult.errors.map((error, index) => (
              <li key={index} style={styles.errorItem}>
                <span style={styles.stepBadge}>Step {error.step}</span>
                <span>{error.message}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Avisos */}
      {validationResult.warnings.length > 0 && (
        <div style={styles.section}>
          <h3 style={{ ...styles.sectionTitle, color: '#e65100' }}>⚠️ Avisos</h3>
          <ul style={styles.errorList}>
            {validationResult.warnings.map((warning, index) => (
              <li key={index} style={styles.warningItem}>
                <span style={styles.stepBadgeWarning}>Step {warning.step}</span>
                <span>{warning.message}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Resumo dos Dados */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📋 Resumo dos Dados</h3>
        
        <div style={styles.reviewGrid}>
          <div style={styles.reviewCard}>
            <div style={styles.reviewTitle}>📋 Evento</div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>Tipo:</span>
              <span style={styles.reviewValue}>
                {formData.ideEvento?.indRetif === '1' ? 'Original' : 'Retificação'}
              </span>
            </div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>Ambiente:</span>
              <span style={styles.reviewValue}>
                {formData.ideEvento?.tpAmb === '1' ? 'Produção' : 'Testes'}
              </span>
            </div>
          </div>

          <div style={styles.reviewCard}>
            <div style={styles.reviewTitle}>🏢 Empregador</div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>CNPJ/CPF:</span>
              <span style={styles.reviewValue}>{formData.ideEmpregador?.nrInsc || '-'}</span>
            </div>
          </div>

          <div style={styles.reviewCard}>
            <div style={styles.reviewTitle}>⚖️ Processo</div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>Número:</span>
              <span style={styles.reviewValue}>{formData.infoProcesso?.nrProcTrab || '-'}</span>
            </div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>Origem:</span>
              <span style={styles.reviewValue}>
                {formData.infoProcesso?.origem === '1' ? 'Judicial' : 
                 formData.infoProcesso?.origem === '2' ? 'CCP/NINTER' : '-'}
              </span>
            </div>
          </div>

          <div style={styles.reviewCard}>
            <div style={styles.reviewTitle}>👤 Trabalhador</div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>Nome:</span>
              <span style={styles.reviewValue}>{formData.ideTrab?.nmTrab || '-'}</span>
            </div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>CPF:</span>
              <span style={styles.reviewValue}>{formatCPF(formData.ideTrab?.cpfTrab)}</span>
            </div>
          </div>

          <div style={styles.reviewCard}>
            <div style={styles.reviewTitle}>📄 Contrato</div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>Categoria:</span>
              <span style={styles.reviewValue}>{formData.infoContr?.codCateg || '-'}</span>
            </div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>Tipo:</span>
              <span style={styles.reviewValue}>{formData.infoContr?.tpContr || '-'}</span>
            </div>
          </div>

          <div style={styles.reviewCard}>
            <div style={styles.reviewTitle}>💰 Períodos</div>
            <div style={styles.reviewItem}>
              <span style={styles.reviewLabel}>Quantidade:</span>
              <span style={styles.reviewValue}>
                {formData.infoContr?.ideEstab?.infoVlr?.idePeriodo?.length || 0} período(s)
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
