import { useState, useEffect, useRef, useCallback } from 'react';
import axios from 'axios';

/**
 * Hook customizado para gerenciar auto-save de drafts do S-2500
 * 
 * @param {Object} formData - Dados do formulário
 * @param {Number} companyId - ID da empresa
 * @param {Number} employeeId - ID do funcionário
 * @param {Number} autoSaveInterval - Intervalo de auto-save em ms (padrão: 30000 = 30s)
 * @returns {Object} - { isSaving, lastSaved, saveDraft, savedDraftId }
 */
export const useAutoSave = (formData, companyId, employeeId, autoSaveInterval = 30000) => {
    const [isSaving, setIsSaving] = useState(false);
    const [lastSaved, setLastSaved] = useState(null);
    const [savedDraftId, setSavedDraftId] = useState(null);
    const [saveError, setSaveError] = useState(null);
    
    const lastSavedDataRef = useRef(null);
    const autoSaveTimerRef = useRef(null);
    
    /**
     * Verifica se há mudanças não salvas comparando com último save
     */
    const hasUnsavedChanges = useCallback(() => {
        if (!formData || !lastSavedDataRef.current) return true;
        
        // Comparação simplificada - pode ser melhorada com deep equals
        const current = JSON.stringify(formData);
        const last = JSON.stringify(lastSavedDataRef.current);
        
        return current !== last;
    }, [formData]);
    
    /**
     * Verifica se o formulário tem dados mínimos para salvar
     */
    const hasMinimumData = useCallback(() => {
        if (!formData) return false;
        
        // Verifica se tem ao menos alguns dados preenchidos
        const hasEventInfo = formData.ideEvento?.indRetif !== undefined;
        const hasEmployerInfo = formData.ideEmpregador?.nrInsc;
        const hasProcessInfo = formData.infoProcesso?.nrProcTrab;
        
        return hasEventInfo || hasEmployerInfo || hasProcessInfo;
    }, [formData]);
    
    /**
     * Salva o draft no backend
     */
    const saveDraft = useCallback(async (isAutoSave = false) => {
        // Validações
        if (!formData) {
            console.log('[AutoSave] Sem dados para salvar');
            return { success: false, reason: 'no_data' };
        }
        
        if (!hasMinimumData()) {
            console.log('[AutoSave] Dados insuficientes para salvar');
            return { success: false, reason: 'insufficient_data' };
        }
        
        if (isAutoSave && !hasUnsavedChanges()) {
            console.log('[AutoSave] Sem mudanças para salvar');
            return { success: false, reason: 'no_changes' };
        }
        
        setIsSaving(true);
        setSaveError(null);
        
        try {
            const token = localStorage.getItem('access_token');
            
            const payload = {
                company_id: companyId,
                employee_id: employeeId,
                formData: formData,
                status: formData.xmlGerado ? 'generated' : 'draft'
            };
            
            console.log(`[AutoSave] Salvando ${isAutoSave ? 'automaticamente' : 'manualmente'}...`);
            
            const response = await axios.post('/api/s2500/draft', payload, {
                headers: { 
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json' 
                }
            });
            
            // Atualizar estado
            setLastSaved(new Date());
            lastSavedDataRef.current = formData;
            
            if (response.data.draft_id) {
                setSavedDraftId(response.data.draft_id);
            }
            
            console.log(`[AutoSave] ✅ Salvo com sucesso! ID: ${response.data.draft_id}`);
            
            return { 
                success: true, 
                draftId: response.data.draft_id,
                isAutoSave 
            };
            
        } catch (error) {
            console.error('[AutoSave] Erro ao salvar:', error);
            setSaveError(error.response?.data?.detail || error.message);
            
            return { 
                success: false, 
                error: error.response?.data?.detail || error.message 
            };
        } finally {
            setIsSaving(false);
        }
    }, [formData, companyId, employeeId, hasMinimumData, hasUnsavedChanges]);
    
    /**
     * Auto-save periódico
     */
    useEffect(() => {
        // Limpar timer anterior
        if (autoSaveTimerRef.current) {
            clearInterval(autoSaveTimerRef.current);
        }
        
        // Configurar novo timer se intervalo > 0
        if (autoSaveInterval > 0) {
            autoSaveTimerRef.current = setInterval(() => {
                saveDraft(true); // isAutoSave = true
            }, autoSaveInterval);
            
            console.log(`[AutoSave] Timer configurado: ${autoSaveInterval / 1000}s`);
        }
        
        // Cleanup
        return () => {
            if (autoSaveTimerRef.current) {
                clearInterval(autoSaveTimerRef.current);
            }
        };
    }, [autoSaveInterval, saveDraft]);
    
    /**
     * Salvar ao desmontar componente (apenas se auto-save ativo)
     */
    useEffect(() => {
        // FASE 2: Não salvar automaticamente ao sair se auto-save desabilitado
        if (autoSaveInterval <= 0) return;
        
        return () => {
            if (hasUnsavedChanges() && hasMinimumData()) {
                console.log('[AutoSave] Salvando antes de sair...');
                saveDraft(false);
            }
        };
    }, []); // eslint-disable-line react-hooks/exhaustive-deps
    
    return {
        isSaving,
        lastSaved,
        savedDraftId,
        saveError,
        saveDraft,
        hasUnsavedChanges: hasUnsavedChanges()
    };
};

/**
 * Hook para buscar drafts existentes por CPF
 * 
 * @param {Number} companyId - ID da empresa
 * @returns {Object} - { searchDraftByCPF, foundDrafts, isSearching }
 */
export const useDraftSearch = (companyId) => {
    const [foundDrafts, setFoundDrafts] = useState([]);
    const [isSearching, setIsSearching] = useState(false);
    const [searchError, setSearchError] = useState(null);
    
    const searchDraftByCPF = useCallback(async (cpf) => {
        // Limpar CPF (remover formatação)
        const cpfClean = cpf.replace(/\D/g, '');
        
        // Validar CPF (deve ter 11 dígitos)
        if (cpfClean.length !== 11) {
            console.log('[DraftSearch] CPF inválido:', cpf);
            return { success: false, reason: 'invalid_cpf' };
        }
        
        setIsSearching(true);
        setSearchError(null);
        
        try {
            const token = localStorage.getItem('access_token');
            
            const response = await axios.get(
                `/api/s2500/drafts?company_id=${companyId}&cpf=${cpfClean}`,
                {
                    headers: { 'Authorization': `Bearer ${token}` }
                }
            );
            
            const drafts = response.data.drafts || [];
            setFoundDrafts(drafts);
            
            console.log(`[DraftSearch] ✅ Encontrados ${drafts.length} drafts para CPF ${cpfClean}`);
            
            return { 
                success: true, 
                drafts: drafts,
                count: drafts.length 
            };
            
        } catch (error) {
            console.error('[DraftSearch] Erro ao buscar:', error);
            setSearchError(error.response?.data?.detail || error.message);
            
            return { 
                success: false, 
                error: error.response?.data?.detail || error.message 
            };
        } finally {
            setIsSearching(false);
        }
    }, [companyId]);
    
    const clearFoundDrafts = useCallback(() => {
        setFoundDrafts([]);
        setSearchError(null);
    }, []);
    
    return {
        searchDraftByCPF,
        foundDrafts,
        isSearching,
        searchError,
        clearFoundDrafts
    };
};

export default useAutoSave;
