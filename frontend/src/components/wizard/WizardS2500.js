import React, { useEffect, useState, useCallback } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';
import { WizardProvider, useWizard } from './WizardContext';
import WizardStepper from './WizardStepper';
import Step2EmployerInfo from './Step2EmployerInfo';
import Step3ProcessInfo from './Step3ProcessInfo';
import Step4WorkerInfo from './Step4WorkerInfo';
import Step5ContractInfo from './Step5ContractInfo';
import Step6BaseTributos from './Step6BaseTributos';
import Step7Validation from './Step7Validation';
import Step8Repository from './Step8Repository';
import { useStepSave } from '../../hooks/useStepSave';
import eSocialLogo from '../../image2.png';
import Dialog from '@mui/material/Dialog';
import DialogTitle from '@mui/material/DialogTitle';
import DialogContent from '@mui/material/DialogContent';
import DialogActions from '@mui/material/DialogActions';
import Button from '@mui/material/Button';
import Table from '@mui/material/Table';
import TableBody from '@mui/material/TableBody';
import TableCell from '@mui/material/TableCell';
import TableContainer from '@mui/material/TableContainer';
import TableHead from '@mui/material/TableHead';
import TableRow from '@mui/material/TableRow';
import Paper from '@mui/material/Paper';
import TextField from '@mui/material/TextField';
import InputAdornment from '@mui/material/InputAdornment';
import SearchIcon from '@mui/icons-material/Search';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

/**
 * Main S-2500 Component
 */
function WizardContent({ company, employee, existingProcesso }) {
  const { currentStep, nextStep, prevStep, steps: STEPS, updateFormData, setFormDataFull, formData, companyId, employeeId, resetWizard, processoId, setProcessoId, isEditing, setIsEditing } = useWizard();
  const [message, setMessage] = useState('');
  const [searchDialogOpen, setSearchDialogOpen] = useState(false);
  const [searchResults, setSearchResults] = useState([]);
  const [searchLoading, setSearchLoading] = useState(false);
  const [searchFilter, setSearchFilter] = useState('');

  // Hook de save — grava direto nas tabelas normalizadas (sem JSON blob)
  const { isSaving, savedProcessoId, saveAll, setProcessoId: setStepProcessoId } = useStepSave(formData, companyId, employeeId);

  // Sync savedProcessoId → context processoId
  useEffect(() => {
    if (savedProcessoId && savedProcessoId !== processoId) {
      setProcessoId(savedProcessoId);
    }
  }, [savedProcessoId, processoId, setProcessoId]);

  const getHeaders = useCallback(() => {
    const token = localStorage.getItem('access_token');
    return { Authorization: `Bearer ${token}` };
  }, []);

  // 💾 Save manual via toolbar — grava tudo nas tabelas normalizadas
  const handleSave = async () => {
    const result = await saveAll();
    if (result.success) {
      setIsEditing(false); // ✏️ Travar edição após salvar
      if (result.savedId && result.savedId !== processoId) {
        setProcessoId(result.savedId);
      }
      setMessage('✅ Dados salvos com sucesso!');
      setTimeout(() => setMessage(''), 3000);
    } else if (result.error) {
      setMessage(`❌ Erro ao salvar: ${result.error}`);
    }
  };

  // 🔍 Pesquisar — abre diálogo com todos os processos cadastrados
  const handleSearchByCPF = async () => {
    try {
      setSearchLoading(true);
      setSearchDialogOpen(true);
      setSearchFilter('');

      // Buscar todos os processos (opcionalmente filtrando por empresa se disponível)
      let url = `${API_URL}/api/s2500/processos`;
      const cid = companyId || company?.id;
      if (cid) url += `?company_id=${cid}`;

      const response = await axios.get(url, { headers: getHeaders() });
      setSearchResults(response.data.processos || []);
    } catch (error) {
      console.error('Erro ao buscar processos:', error);
      setMessage(`❌ Erro ao buscar registros: ${error.response?.data?.detail || error.message}`);
      setSearchDialogOpen(false);
    } finally {
      setSearchLoading(false);
    }
  };

  // Carregar processo selecionado no diálogo
  const handleSelectProcesso = async (proc) => {
    try {
      setSearchDialogOpen(false);
      setMessage('🔍 Carregando dados...');
      
      const response = await axios.get(
        `${API_URL}/api/s2500/draft/${proc.id}`,
        { headers: getHeaders() }
      );

      if (response.data && response.data.formData) {
        setFormDataFull(response.data.formData);
        setProcessoId(response.data.id);
        setStepProcessoId(response.data.id); // Sincronizar processoId para saves futuros
        setIsEditing(false); // ✏️ Travar edição após carregar processo
        setMessage(`✅ Dados carregados — CPF ${formatCPF(proc.cpfTrab)}, ${proc.nmTrab || 'N/A'} (Processo #${proc.id})`);
      } else {
        setMessage('⚠️ Processo encontrado mas sem dados de formulário.');
      }
    } catch (error) {
      console.error('Erro ao carregar processo:', error);
      setMessage(`❌ Erro ao carregar: ${error.response?.data?.detail || error.message}`);
    }
  };

  // Filtro local para o diálogo de pesquisa
  const filteredResults = searchResults.filter(d => {
    if (!searchFilter) return true;
    const term = searchFilter.toLowerCase();
    return (
      (d.cpfTrab || '').toLowerCase().includes(term) ||
      (d.nmTrab || '').toLowerCase().includes(term) ||
      (d.nrProcTrab || '').toLowerCase().includes(term)
    );
  });

  // 🗑️ Excluir processo
  const handleDelete = async () => {
    const currentProcessoId = processoId || savedProcessoId;
    const cpf = formData.ideTrab?.cpfTrab;

    if (!currentProcessoId) {
      setMessage('⚠️ Nenhum registro salvo para excluir. Salve primeiro ou pesquise um CPF.');
      return;
    }

    if (!window.confirm(
      `Tem certeza que deseja EXCLUIR o registro S-2500${cpf ? ` do CPF ${formatCPF(cpf)}` : ''} (Processo #${currentProcessoId})?\n\nEsta ação não pode ser desfeita.`
    )) return;

    try {
      setMessage('🗑️ Excluindo registro...');
      const response = await axios.delete(
        `${API_URL}/api/s2500/draft/${currentProcessoId}`,
        { headers: getHeaders() }
      );

      if (response.data.success) {
        setMessage('✅ Registro excluído com sucesso! Formulário será limpo...');
        setTimeout(() => {
          resetWizard();
          setProcessoId(null); // Limpar processoId para novo processo
          setStepProcessoId(null);
          setIsEditing(true); // ✏️ Destravar edição após excluir (novo formulário)
          // Repopular dados da empresa/funcionário
          if (company) {
            const tpInsc = company.tp_insc === 2 ? '2' : '1';
            const nrInsc = (company.cnpj || company.nrinsc || '').replace(/\D/g, '');
            updateFormData('ideEmpregador', { tpInsc, nrInsc });
          }
          if (employee) {
            updateFormData('ideTrab', {
              cpfTrab: employee.cpf?.replace(/\D/g, '') || '',
              nmTrab: employee.nome || '',
              dtNascto: employee.data_nascimento || ''
            });
          }
          setMessage('Formulário limpo. Pronto para novo lançamento.');
        }, 1500);
      }
    } catch (error) {
      console.error('Erro ao excluir:', error);
      setMessage(`❌ Erro ao excluir: ${error.response?.data?.detail || error.message}`);
    }
  };

  // ✨ Limpar formulário para novo lançamento
  const handleClearForm = () => {
    if (!window.confirm('Deseja limpar o formulário para um novo lançamento?\n\nOs dados salvos no sistema permanecem intactos.')) return;
    
    resetWizard();
    setProcessoId(null); // Limpar processoId para novo processo
    setStepProcessoId(null);
    setIsEditing(true); // ✏️ Destravar edição para novo lançamento
    // Repopular dados da empresa/funcionário (mesma empresa, mesmo funcionário)
    if (company) {
      const tpInsc = company.tp_insc === 2 ? '2' : '1';
      const nrInsc = (company.cnpj || company.nrinsc || '').replace(/\D/g, '');
      updateFormData('ideEmpregador', { tpInsc, nrInsc });
    }
    if (employee) {
      updateFormData('ideTrab', {
        cpfTrab: employee.cpf?.replace(/\D/g, '') || '',
        nmTrab: employee.nome || '',
        dtNascto: employee.data_nascimento || ''
      });
    }
    setMessage('✨ Formulário limpo para novo lançamento.');
  };

  // Carregar dados do processo existente
  useEffect(() => {
    if (existingProcesso && existingProcesso.formData) {
      setFormDataFull(existingProcesso.formData);
      setStepProcessoId(existingProcesso.id); // Sincronizar processoId para saves futuros
      setIsEditing(false); // ✏️ Travar edição ao carregar processo existente via URL
      return; // Não sobrescrever com dados da empresa/funcionário se já tem processo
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
  }, [company, employee, existingProcesso, updateFormData, setFormDataFull]);

  const renderStep = () => {
    switch (currentStep) {
      case 0:
        return <Step2EmployerInfo />;
      case 1:
        return <Step3ProcessInfo />;
      case 2:
        return <Step4WorkerInfo />;
      case 3:
        return <Step5ContractInfo />;
      case 4:
        return <Step6BaseTributos />;
      case 5:
        return <Step7Validation />;
      case 6:
        return <Step8Repository />;
      default:
        return <Step2EmployerInfo />;
    }
  };

  const styles = {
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
    <div className="form-container">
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
        <button 
          type="button" 
          className="gradient-button icon-btn" 
          onClick={() => setIsEditing(true)}
          disabled={isEditing}
          title={isEditing ? "Já está em modo de edição" : "Habilitar edição"}
        >
          ✏️
        </button>
        <button 
          type="button" 
          className="gradient-button icon-btn" 
          onClick={handleSearchByCPF}
          title="Pesquisar por CPF"
        >
          🔍
        </button>
        <button 
          type="button" 
          onClick={handleDelete} 
          className="gradient-button delete-button icon-btn" 
          title="Excluir Cadastro"
        >
          🗑️
        </button>
        {formData.ideTrab?.cpfTrab && (
          <button 
            type="button" 
            onClick={handleClearForm} 
            className="gradient-button icon-btn" 
            title="Limpar formulário para novo lançamento"
            style={{ background: 'linear-gradient(135deg, #17a2b8 0%, #138496 100%)' }}
          >
            ✨
          </button>
        )}
      </div>

      {/* Mensagem de feedback */}
      {message && (
        <div style={{
          padding: '8px 16px',
          marginBottom: '10px',
          borderRadius: '6px',
          fontSize: '14px',
          backgroundColor: message.startsWith('✅') ? '#d4edda' : message.startsWith('❌') ? '#f8d7da' : '#fff3cd',
          color: message.startsWith('✅') ? '#155724' : message.startsWith('❌') ? '#721c24' : '#856404',
          border: `1px solid ${message.startsWith('✅') ? '#c3e6cb' : message.startsWith('❌') ? '#f5c6cb' : '#ffeeba'}`
        }}>
          {message}
        </div>
      )}

      {/* Stepper/Tabs */}
      <WizardStepper />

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

      {/* Step Content */}
      {currentStep !== 6 ? (
        <fieldset disabled={!isEditing && currentStep <= 4}>
          <legend>{currentStepInfo.id}. {currentStepInfo.title}</legend>
          {renderStep()}
        </fieldset>
      ) : (
        renderStep()
      )}

      {/* Navigation - mesmo padrão do S-2501 */}
      <div className="button-group tab-navigation">
        <button
          type="button"
          className="gradient-button"
          onClick={prevStep}
          disabled={currentStep === 0}
        >
          ◄ Anterior
        </button>

        {currentStep < STEPS.length - 1 && (
          <button
            type="button"
            className="gradient-button"
            onClick={nextStep}
          >
            Próximo ►
          </button>
        )}
      </div>

      {/* 🔍 Diálogo de Pesquisa — lista todos os processos S-2500 cadastrados */}
      <Dialog
        open={searchDialogOpen}
        onClose={() => setSearchDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle sx={{ fontWeight: 'bold' }}>🔍 Registros S-2500 Cadastrados</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            fullWidth
            size="small"
            placeholder="Filtrar por CPF, nome ou nº processo..."
            value={searchFilter}
            onChange={(e) => setSearchFilter(e.target.value)}
            sx={{ mb: 2, mt: 1 }}
            InputProps={{
              startAdornment: (
                <InputAdornment position="start">
                  <SearchIcon />
                </InputAdornment>
              )
            }}
          />
          {searchLoading ? (
            <p style={{ textAlign: 'center', padding: '20px' }}>⏳ Carregando registros...</p>
          ) : filteredResults.length === 0 ? (
            <p style={{ textAlign: 'center', padding: '20px', color: '#666' }}>
              {searchResults.length === 0 ? 'Nenhum registro S-2500 cadastrado ainda.' : 'Nenhum resultado para o filtro informado.'}
            </p>
          ) : (
            <TableContainer component={Paper} sx={{ maxHeight: 400 }}>
              <Table stickyHeader size="small">
                <TableHead>
                  <TableRow>
                    <TableCell sx={{ fontWeight: 'bold' }}>#</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>CPF</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Nome</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Nº Processo</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Status</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Atualizado</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Ação</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {filteredResults.map((proc) => (
                    <TableRow key={proc.id} hover sx={{ cursor: 'pointer' }} onClick={() => handleSelectProcesso(proc)}>
                      <TableCell>{proc.id}</TableCell>
                      <TableCell>{formatCPF(proc.cpfTrab)}</TableCell>
                      <TableCell>{proc.nmTrab || '—'}</TableCell>
                      <TableCell>{proc.nrProcTrab || '—'}</TableCell>
                      <TableCell>
                        <span style={{
                          padding: '2px 8px',
                          borderRadius: '12px',
                          fontSize: '12px',
                          fontWeight: '600',
                          backgroundColor: proc.status === 'enviado' ? '#d4edda' : proc.status === 'assinado' ? '#cce5ff' : '#fff3cd',
                          color: proc.status === 'enviado' ? '#155724' : proc.status === 'assinado' ? '#004085' : '#856404'
                        }}>
                          {proc.status || 'rascunho'}
                        </span>
                      </TableCell>
                      <TableCell>{proc.updatedAt ? new Date(proc.updatedAt).toLocaleDateString('pt-BR') : '—'}</TableCell>
                      <TableCell>
                        <Button size="small" variant="outlined" onClick={(e) => { e.stopPropagation(); handleSelectProcesso(proc); }}>
                          Carregar
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSearchDialogOpen(false)}>Fechar</Button>
        </DialogActions>
      </Dialog>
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
  const [existingProcesso, setExistingProcesso] = useState(null);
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
        console.warn('⚠️ IDs não fornecidos — modo direto (sem empresa/funcionário):', { companyId, employeeId });
        setLoading(false);
        return; // Continua sem dados company/employee — o formulário funciona normalmente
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
        
        // Se tem draftId (da URL), carregar também o processo existente
        if (draftId && isValidId(draftId)) {
          console.log('✅ draftId válido - adicionando requisição do processo');
          requests.push(
            axios.get(`${API_URL}/api/s2500/draft/${draftId}`, { headers: getHeaders() })
          );
        } else {
          console.log('❌ draftId inválido ou ausente - NÃO vai buscar processo');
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
          console.log('📥 Processo recebido:', responses[2].data);
          console.log('  - ID:', responses[2].data.id);
          console.log('  - formData exists?', !!responses[2].data.formData);
          console.log('  - formData keys:', responses[2].data.formData ? Object.keys(responses[2].data.formData) : 'N/A');
          
          setExistingProcesso(responses[2].data);
          console.log('✅ setExistingProcesso chamado com:', responses[2].data.id);
        } else {
          console.log('⚠️ Nenhum processo para carregar', { draftId, hasResponse: !!responses[2] });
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
    <WizardProvider companyId={companyId} employeeId={employeeId} existingProcesso={existingProcesso}>
      <WizardContent company={company} employee={employee} existingProcesso={existingProcesso} />
    </WizardProvider>
  );
}
