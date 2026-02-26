import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';
import { WizardProvider, useWizard } from './WizardContext';
import WizardStepper from './WizardStepper';
import Step1EventInfo from './Step1EventInfo';
import Step2EmployerInfo from './Step2EmployerInfo';
import Step3ProcessInfo from './Step3ProcessInfo';
import Step4WorkerInfo from './Step4WorkerInfo';
import Step5ContractInfo from './Step5ContractInfo';
import Step6BaseTributos from './Step6BaseTributos';
import Step7Validation from './Step7Validation';
import Step8Repository from './Step8Repository';
import { useAutoSave } from '../../hooks/useAutoSave';
import eSocialLogo from '../../image2.png';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

/**
 * Main S-2500 Component
 */
function WizardContent({ company, employee, existingDraft }) {
  const { currentStep, nextStep, prevStep, steps: STEPS, updateFormData, setFormDataFull, formData, companyId, employeeId } = useWizard();

  // Hook de auto-save (salva a cada 30s se houver mudanças)
  const { isSaving, lastSaved, saveDraft, saveError } = useAutoSave(formData, companyId, employeeId, 30000);

  // Save manual via toolbar
  const handleSave = async () => {
    const result = await saveDraft(false);
    if (result.success) {
      alert('✅ Dados salvos com sucesso!');
    } else if (result.reason === 'insufficient_data') {
      alert('⚠️ Preencha ao menos alguns campos antes de salvar.');
    } else if (result.error) {
      alert(`❌ Erro ao salvar: ${result.error}`);
    }
  };

  // Carregar dados do rascunho existente
  useEffect(() => {
    if (existingDraft && existingDraft.formData) {
      setFormDataFull(existingDraft.formData);
      return; // Não sobrescrever com dados da empresa/funcionário se já tem rascunho
    }
    
    // Preencher dados automaticamente se empresa/funcionário vierem da URL (novo rascunho)
    if (company) {
      // Determinar tipo de inscrição: 1=CNPJ (PJ), 2=CPF (PF/Doméstico)
      const tpInsc = company.tp_insc === 2 ? '2' : '1';
      const nrInsc = (company.cnpj || company.nrinsc || '').replace(/\D/g, '');
      
      updateFormData('ideEmpregador', {
        tpInsc: tpInsc,
        nrInsc: nrInsc
      });
    }
    if (employee) {
      updateFormData('ideTrab', {
        cpfTrab: employee.cpf?.replace(/\D/g, '') || '',
        nmTrab: employee.nome || '',
        dtNascto: employee.data_nascimento || ''
      });
    }
  }, [company, employee, existingDraft, updateFormData, setFormDataFull]);

  const renderStep = () => {
    switch (currentStep) {
      case 0:
        return <Step1EventInfo />;
      case 1:
        return <Step2EmployerInfo />;
      case 2:
        return <Step3ProcessInfo />;
      case 3:
        return <Step4WorkerInfo />;
      case 4:
        return <Step5ContractInfo />;
      case 5:
        return <Step6BaseTributos />;
      case 6:
        return <Step7Validation />;
      case 7:
        return <Step8Repository />;
      default:
        return <Step1EventInfo />;
    }
  };

  const styles = {
    container: {
      maxWidth: '1200px',
      margin: '0 auto',
      padding: '20px'
    },
    content: {
      backgroundColor: '#f5f5f5',
      padding: '24px',
      borderRadius: '0 0 12px 12px',
      minHeight: '500px'
    },
    stepContent: {
      backgroundColor: '#fff',
      borderRadius: '8px',
      padding: '24px',
      marginTop: '20px',
      boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
    },
    stepTitle: {
      fontSize: '18px',
      fontWeight: '600',
      color: '#333',
      marginBottom: '20px',
      paddingBottom: '12px',
      borderBottom: '2px solid #e3f2fd',
      display: 'flex',
      alignItems: 'center',
      gap: '10px'
    },
    navigation: {
      display: 'flex',
      justifyContent: 'space-between',
      marginTop: '24px',
      paddingTop: '20px',
      borderTop: '1px solid #e0e0e0'
    },
    navButton: {
      padding: '12px 32px',
      border: 'none',
      borderRadius: '8px',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '600',
      display: 'flex',
      alignItems: 'center',
      gap: '8px',
      transition: 'all 0.2s ease'
    },
    prevButton: {
      backgroundColor: '#f5f5f5',
      color: '#666',
      border: '1px solid #ddd'
    },
    nextButton: {
      backgroundColor: '#1976d2',
      color: 'white'
    },
    disabledButton: {
      opacity: 0.5,
      cursor: 'not-allowed'
    },
    invisibleButton: {
      visibility: 'hidden'
    },
    contextBanner: {
      backgroundColor: '#e3f2fd',
      padding: '12px 20px',
      borderRadius: '8px',
      marginBottom: '20px',
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center',
      flexWrap: 'wrap',
      gap: '15px'
    },
    contextItem: {
      display: 'flex',
      alignItems: 'center',
      gap: '8px',
      fontSize: '14px'
    },
    contextLabel: {
      fontWeight: '600',
      color: '#1565c0'
    },
    contextValue: {
      color: '#333'
    }
  };

  const currentStepInfo = STEPS[currentStep];

  // Formatação de CPF/CNPJ para exibição
  const formatCPF = (value) => {
    if (!value) return '';
    const digits = value.replace(/\D/g, '').slice(0, 11);
    return digits
      .replace(/(\d{3})(\d)/, '$1.$2')
      .replace(/(\d{3})(\d)/, '$1.$2')
      .replace(/(\d{3})(\d{1,2})$/, '$1-$2');
  };

  const formatCNPJ = (value) => {
    if (!value) return '';
    const digits = value.replace(/\D/g, '').slice(0, 14);
    return digits
      .replace(/^(\d{2})(\d)/, '$1.$2')
      .replace(/^(\d{2})\.(\d{3})(\d)/, '$1.$2.$3')
      .replace(/\.(\d{3})(\d)/, '.$1/$2')
      .replace(/(\d{4})(\d)/, '$1-$2');
  };

  return (
    <div style={styles.container}>
      {/* Banner de contexto - empresa e funcionário */}
      {(company || employee) && (
        <div style={styles.contextBanner}>
          {company && (
            <div style={styles.contextItem}>
              <span>🏢</span>
              <span style={styles.contextLabel}>Empregador:</span>
              <span style={styles.contextValue}>
                {company.razao_social || company.nome_fantasia} ({company.tp_insc === 2 ? formatCPF(company.cnpj) : formatCNPJ(company.cnpj)})
              </span>
            </div>
          )}
          {employee && (
            <div style={styles.contextItem}>
              <span>👤</span>
              <span style={styles.contextLabel}>Funcionário:</span>
              <span style={styles.contextValue}>
                {employee.nome} ({formatCPF(employee.cpf)})
              </span>
            </div>
          )}
        </div>
      )}

      {/* Header - alinhado com S-2501 */}
      <h2 className="form-title">
        <img src={eSocialLogo} alt="eSocial Logo" />
        <span>PROCESSO TRABALHISTA - S2500</span>
      </h2>

      {/* Toolbar - mesmo padrão do S-2501 */}
      <div className="button-group top-actions">
        <button 
          type="button" 
          className="gradient-button icon-btn" 
          onClick={handleSave} 
          disabled={isSaving}
          title={isSaving ? "Salvando..." : "Salvar"}
        >
          {isSaving ? "⏳" : "💾"}
        </button>
        {lastSaved && (
          <span style={{ fontSize: '12px', color: '#666', alignSelf: 'center' }}>
            Salvo: {lastSaved.toLocaleTimeString('pt-BR')}
          </span>
        )}
        {saveError && (
          <span style={{ fontSize: '12px', color: '#dc3545', alignSelf: 'center' }}>
            ⚠️ Erro ao salvar
          </span>
        )}
      </div>

      {/* Content */}
      <div style={styles.content}>
        {/* Stepper */}
        <WizardStepper />

        {/* Step Content */}
        <div style={styles.stepContent}>
          <h2 style={styles.stepTitle}>
            {currentStepInfo.id}. {currentStepInfo.title}
          </h2>
          
          {renderStep()}

          {/* Navigation */}
          <div style={styles.navigation}>
            <button
              onClick={prevStep}
              disabled={currentStep === 0}
              style={{
                ...styles.navButton,
                ...styles.prevButton,
                ...(currentStep === 0 ? styles.invisibleButton : {})
              }}
            >
              ← Anterior
            </button>

            {currentStep < STEPS.length - 1 ? (
              <button
                onClick={nextStep}
                style={{
                  ...styles.navButton,
                  ...styles.nextButton
                }}
              >
                Próximo →
              </button>
            ) : (
              <div style={{ width: '120px' }} /> // Placeholder for last step
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

/**
 * S2500 - Wrapper with Provider
 */
export default function WizardS2500() {
  const { companyId, employeeId, draftId } = useParams();
  const [company, setCompany] = useState(null);
  const [employee, setEmployee] = useState(null);
  const [existingDraft, setExistingDraft] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const getHeaders = () => {
    const token = localStorage.getItem('access_token');
    return { Authorization: `Bearer ${token}` };
  };

  // Carregar dados da empresa, funcionário e rascunho existente
  useEffect(() => {
    const loadData = async () => {
      // Validar se os IDs são válidos (não são 'null', 'default', 'undefined', etc)
      const isValidId = (id) => {
        if (!id || id === 'null' || id === 'undefined' || id === 'default') {
          return false;
        }
        
        // Aceitar IDs numéricos (SQLite: company_id, employee_id)
        if (!isNaN(Number(id))) {
          return true;
        }
        
        // Aceitar IDs hexadecimais legados (24 caracteres)
        if (/^[0-9a-fA-F]{24}$/.test(id)) {
          return true;
        }
        
        return false;
      };

      if (!isValidId(companyId) || !isValidId(employeeId)) {
        console.warn('⚠️ IDs inválidos:', { companyId, employeeId });
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        
        console.log('🔍 S2500 loadData - Parâmetros:');
        console.log('  - companyId:', companyId);
        console.log('  - employeeId:', employeeId);
        console.log('  - draftId:', draftId);
        console.log('  - isValidId(companyId):', isValidId(companyId));
        console.log('  - isValidId(employeeId):', isValidId(employeeId));
        console.log('  - isValidId(draftId):', draftId ? isValidId(draftId) : 'N/A (draftId is null)');
        
        const requests = [
          axios.get(`${API_URL}/api/companies/${companyId}`, { headers: getHeaders() }),
          axios.get(`${API_URL}/api/employees/${employeeId}`, { headers: getHeaders() })
        ];
        
        // Se tem draftId, carregar também o rascunho existente
        if (draftId && isValidId(draftId)) {
          console.log('✅ draftId válido - adicionando requisição do draft');
          requests.push(
            axios.get(`${API_URL}/api/s2500/draft/${draftId}`, { headers: getHeaders() })
          );
        } else {
          console.log('❌ draftId inválido ou ausente - NÃO vai buscar draft');
          console.log('  - draftId value:', draftId);
          console.log('  - draftId type:', typeof draftId);
        }
        
        const responses = await Promise.all(requests);
        setCompany(responses[0].data);
        setEmployee(responses[1].data);
        
        console.log('✅ Company e Employee carregados:', {
          company: responses[0].data,
          employee: responses[1].data
        });
        
        if (draftId && responses[2]) {
          console.log('📥 Draft recebido:', responses[2].data);
          console.log('  - ID:', responses[2].data.id);
          console.log('  - formData exists?', !!responses[2].data.formData);
          console.log('  - formData keys:', responses[2].data.formData ? Object.keys(responses[2].data.formData) : 'N/A');
          
          setExistingDraft(responses[2].data);
          console.log('✅ setExistingDraft chamado com:', responses[2].data.id);
        } else {
          console.log('⚠️ Nenhum draft para carregar', { draftId, hasResponse: !!responses[2] });
        }
      } catch (err) {
        console.error('Erro ao carregar dados:', err);
        setError('Erro ao carregar dados da empresa, funcionário ou rascunho');
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [companyId, employeeId, draftId]);

  if (loading) {
    return (
      <div style={{ padding: '40px', textAlign: 'center' }}>
        <p>⏳ Carregando dados...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ padding: '40px', textAlign: 'center', color: '#dc3545' }}>
        <p>❌ {error}</p>
      </div>
    );
  }

  return (
    <WizardProvider companyId={companyId} employeeId={employeeId} existingDraft={existingDraft}>
      <WizardContent company={company} employee={employee} existingDraft={existingDraft} />
    </WizardProvider>
  );
}
