import { useState, useCallback } from 'react';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

/**
 * Mapeia step index (0-based) para o endpoint e seção do formData correspondente.
 */
const STEP_CONFIG = {
  0: { endpoint: 'ide-empregador', section: 'ideEmpregador', label: 'Empregador' },
  1: { endpoint: 'info-processo',  section: 'infoProcesso',  label: 'Processo' },
  2: { endpoint: 'ide-trab',       section: 'ideTrab',        label: 'Trabalhador' },
  3: { endpoint: 'info-contr',     section: 'infoContr',      label: 'Contrato' },
  4: { endpoint: 'periodos',       section: null,             label: 'Períodos' },  // tratamento especial
  5: { endpoint: null,             section: 'validacao',      label: 'Validação' },  // não salva
  6: { endpoint: null,             section: null,             label: 'Repositório' }, // não salva
};

/**
 * Hook para salvar dados do S-2500 por step, direto nas tabelas normalizadas.
 * Substitui o useAutoSave (que salvava JSON blob inteiro).
 *
 * @param {Object} formData - Dados completos do wizard
 * @param {Number|String} companyId - ID da empresa
 * @param {Number|String} employeeId - ID do funcionário
 * @returns {Object} - { isSaving, lastSaved, saveError, processoId, createProcesso, saveStep, saveAll, saveIdeEvento }
 */
export const useStepSave = (formData, companyId, employeeId) => {
  const [isSaving, setIsSaving] = useState(false);
  const [lastSaved, setLastSaved] = useState(null);
  const [saveError, setSaveError] = useState(null);
  const [processoId, setProcessoId] = useState(null);

  const getHeaders = useCallback(() => {
    const token = localStorage.getItem('access_token');
    return {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json'
    };
  }, []);

  /**
   * Cria um processo S-2500 vazio no backend e retorna o ID.
   * Deve ser chamado ao abrir o wizard pela primeira vez (sem draft existente).
   */
  const createProcesso = useCallback(async () => {
    if (processoId) return processoId; // Já foi criado

    try {
      setIsSaving(true);
      setSaveError(null);

      const response = await axios.post(
        `${API_URL}/api/s2500/processos`,
        { company_id: companyId, employee_id: employeeId },
        { headers: getHeaders() }
      );

      const newId = response.data.id || response.data.processo_id;
      setProcessoId(newId);
      console.log(`[StepSave] Processo criado: ${newId}`);
      return newId;
    } catch (error) {
      console.error('[StepSave] Erro ao criar processo:', error);
      setSaveError(error.response?.data?.detail || error.message);
      return null;
    } finally {
      setIsSaving(false);
    }
  }, [processoId, companyId, employeeId, getHeaders]);

  /**
   * Salva ideEvento (step implícito — dados automáticos, não editáveis).
   * Chamado automaticamente após criar o processo.
   */
  const saveIdeEvento = useCallback(async (pid) => {
    const id = pid || processoId;
    if (!id) return;

    try {
      await axios.post(
        `${API_URL}/api/s2500/${id}/ide-evento`,
        formData.ideEvento || { indRetif: '1', tpAmb: '2', procEmi: '1', verProc: '1.0' },
        { headers: getHeaders() }
      );
      console.log(`[StepSave] ideEvento salvo para processo ${id}`);
    } catch (error) {
      console.warn('[StepSave] Erro ao salvar ideEvento:', error);
    }
  }, [processoId, formData, getHeaders]);

  /**
   * Salva um step específico do wizard.
   * 
   * @param {Number} stepIndex - Índice do step (0-based)
   * @returns {Object} - { success, processoId }
   */
  const saveStep = useCallback(async (stepIndex) => {
    const config = STEP_CONFIG[stepIndex];
    if (!config || !config.endpoint) {
      console.log(`[StepSave] Step ${stepIndex} (${config?.label}) não precisa de save`);
      return { success: true, reason: 'no_save_needed' };
    }

    setIsSaving(true);
    setSaveError(null);

    try {
      // Garantir que o processo existe
      let pid = processoId;
      if (!pid) {
        pid = await createProcesso();
        if (!pid) {
          return { success: false, error: 'Falha ao criar processo' };
        }
        // Salvar ideEvento automaticamente ao criar processo
        await saveIdeEvento(pid);
      }

      // Montar payload baseado no step
      let payload;
      if (stepIndex === 4) {
        // Step periodos — extrair do infoContr.ideEstab.infoVlr.idePeriodo
        const periodos = formData.infoContr?.ideEstab?.infoVlr?.idePeriodo || [];
        payload = { periodos };
      } else {
        payload = formData[config.section] || {};
      }

      console.log(`[StepSave] Salvando step ${stepIndex} (${config.label})...`);

      const response = await axios.post(
        `${API_URL}/api/s2500/${pid}/${config.endpoint}`,
        payload,
        { headers: getHeaders() }
      );

      setLastSaved(new Date());
      console.log(`[StepSave] ✅ Step ${stepIndex} (${config.label}) salvo com sucesso`);
      return { success: true, processoId: pid, data: response.data };

    } catch (error) {
      console.error(`[StepSave] Erro ao salvar step ${stepIndex}:`, error);
      const errorMsg = error.response?.data?.detail || error.message;
      setSaveError(errorMsg);
      return { success: false, error: errorMsg };
    } finally {
      setIsSaving(false);
    }
  }, [formData, processoId, createProcesso, saveIdeEvento, getHeaders]);

  /**
   * Salva TODOS os steps de uma vez (útil para botão "Salvar" geral).
   * Usa o endpoint save-all que grava direto nas tabelas sem JSON blob.
   */
  const saveAll = useCallback(async () => {
    setIsSaving(true);
    setSaveError(null);

    try {
      // Garantir que o processo existe
      let pid = processoId;
      if (!pid) {
        pid = await createProcesso();
        if (!pid) {
          return { success: false, error: 'Falha ao criar processo' };
        }
      }

      const response = await axios.post(
        `${API_URL}/api/s2500/${pid}/save-all`,
        { formData, status: formData.xmlGerado ? 'generated' : 'rascunho' },
        { headers: getHeaders() }
      );

      setLastSaved(new Date());
      console.log(`[StepSave] ✅ Todos os steps salvos para processo ${pid}`);
      return {
        success: true,
        processoId: pid,
        draftId: response.data.draft_id || String(pid)
      };
    } catch (error) {
      console.error('[StepSave] Erro ao salvar todos os steps:', error);
      const errorMsg = error.response?.data?.detail || error.message;
      setSaveError(errorMsg);
      return { success: false, error: errorMsg };
    } finally {
      setIsSaving(false);
    }
  }, [formData, processoId, createProcesso, getHeaders]);

  /**
   * Define um processoId existente (quando carrega um draft/processo já existente).
   * Passar null/undefined para limpar (reset/delete).
   */
  const setExistingProcessoId = useCallback((id) => {
    if (id) {
      setProcessoId(typeof id === 'string' ? parseInt(id, 10) : id);
    } else {
      setProcessoId(null);
    }
  }, []);

  return {
    isSaving,
    lastSaved,
    saveError,
    processoId,
    setProcessoId: setExistingProcessoId,
    createProcesso,
    saveStep,
    saveAll,
    saveIdeEvento,
    savedDraftId: processoId ? String(processoId) : null
  };
};
