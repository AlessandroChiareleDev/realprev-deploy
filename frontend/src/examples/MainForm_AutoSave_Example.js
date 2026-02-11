// EXEMPLO DE INTEGRAÇÃO DO AUTO-SAVE NO MAINFORM.JS
// Copie e adapte este código para seu MainForm.js

import React, { useState, useEffect } from 'react';
import { useAutoSave, useDraftSearch } from './hooks/useAutoSave';
import LoadDraftModal from './components/LoadDraftModal';
import AutoSaveIndicator from './components/AutoSaveIndicator';

function MainForm({ companyId, employeeId, draftId }) {
    // ===== ESTADOS EXISTENTES =====
    const [formData, setFormData] = useState({
        ideEvento: { indRetif: '1', tpAmb: '2', procEmi: '1', verProc: '1.0' },
        ideEmpregador: { tpInsc: '1', nrInsc: '' },
        infoProcesso: { origem: '1', nrProcTrab: '', tpTrib: '1', codVara: '', dtSentenca: '' },
        ideTrab: { cpfTrab: '', nmTrab: '', dtNascto: '' },
        infoContr: {},
        infoBaseTrib: { periodos: [] },
        // ... outros campos
    });
    
    // ===== NOVOS ESTADOS PARA AUTO-SAVE =====
    const [showLoadDraftModal, setShowLoadDraftModal] = useState(false);
    const [foundDraft, setFoundDraft] = useState(null);
    const [lastSearchedCPF, setLastSearchedCPF] = useState(null);
    
    // ===== HOOKS CUSTOMIZADOS =====
    
    // Auto-save a cada 30 segundos (30000ms)
    const { 
        isSaving, 
        lastSaved, 
        savedDraftId, 
        saveError, 
        saveDraft, 
        hasUnsavedChanges 
    } = useAutoSave(formData, companyId, employeeId, 30000);
    
    // Busca de drafts por CPF
    const { 
        searchDraftByCPF, 
        foundDrafts, 
        isSearching 
    } = useDraftSearch(companyId);
    
    // ===== EFEITO: CARREGAR DRAFT EXISTENTE =====
    // Se vier draftId na URL, carregar o draft
    useEffect(() => {
        if (draftId) {
            loadDraftById(draftId);
        }
    }, [draftId]);
    
    // ===== FUNÇÃO: CARREGAR DRAFT POR ID =====
    const loadDraftById = async (id) => {
        try {
            const token = localStorage.getItem('access_token');
            const response = await fetch(`/api/s2500/draft/${id}`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            
            if (!response.ok) throw new Error('Erro ao carregar draft');
            
            const draft = await response.json();
            
            // Carregar formData do draft
            if (draft.formData) {
                setFormData(draft.formData);
                console.log('✅ Draft carregado:', id);
            }
        } catch (error) {
            console.error('❌ Erro ao carregar draft:', error);
            alert('Erro ao carregar rascunho: ' + error.message);
        }
    };
    
    // ===== FUNÇÃO: HANDLER DE MUDANÇA DO CPF =====
    const handleCPFChange = async (e) => {
        const cpf = e.target.value;
        
        // Atualizar formData
        setFormData(prev => ({
            ...prev,
            ideTrab: { ...prev.ideTrab, cpfTrab: cpf }
        }));
        
        // Validar CPF (11 dígitos)
        const cpfClean = cpf.replace(/\D/g, '');
        
        if (cpfClean.length === 11 && cpfClean !== lastSearchedCPF) {
            // Evitar buscar o mesmo CPF múltiplas vezes
            setLastSearchedCPF(cpfClean);
            
            console.log('🔍 Buscando drafts para CPF:', cpfClean);
            
            // Buscar drafts existentes
            const result = await searchDraftByCPF(cpf);
            
            if (result.success && result.drafts.length > 0) {
                // Pegar o draft mais recente (primeiro da lista)
                const latestDraft = result.drafts[0];
                setFoundDraft(latestDraft);
                setShowLoadDraftModal(true);
                
                console.log('✅ Draft encontrado:', latestDraft.id);
            } else {
                console.log('ℹ️ Nenhum draft encontrado para este CPF');
            }
        }
    };
    
    // ===== FUNÇÃO: CONFIRMAR CARREGAMENTO DE DRAFT =====
    const handleConfirmLoadDraft = () => {
        if (foundDraft && foundDraft.formData) {
            // Carregar dados do draft encontrado
            setFormData(foundDraft.formData);
            setShowLoadDraftModal(false);
            
            // Opcional: Salvar ID do draft carregado
            // setSavedDraftId(foundDraft.id);
            
            console.log('✅ Draft carregado do CPF:', foundDraft.cpfTrab);
            
            // Mostrar notificação
            alert('✅ Rascunho carregado com sucesso!');
        }
    };
    
    // ===== FUNÇÃO: CANCELAR CARREGAMENTO DE DRAFT =====
    const handleCancelLoadDraft = () => {
        setShowLoadDraftModal(false);
        setFoundDraft(null);
        console.log('❌ Usuário cancelou carregamento do draft');
    };
    
    // ===== FUNÇÃO: SALVAR MANUALMENTE =====
    const handleManualSave = async () => {
        console.log('💾 Salvamento manual iniciado...');
        const result = await saveDraft(false); // isAutoSave = false
        
        if (result.success) {
            alert('✅ Rascunho salvo com sucesso!');
        } else {
            alert('❌ Erro ao salvar: ' + (result.error || 'Erro desconhecido'));
        }
    };
    
    // ===== RENDER =====
    return (
        <div className="main-form-container">
            {/* Indicador de Auto-Save (canto superior direito) */}
            <AutoSaveIndicator
                isSaving={isSaving}
                lastSaved={lastSaved}
                hasUnsavedChanges={hasUnsavedChanges}
                saveError={saveError}
            />
            
            {/* Modal de Carregamento de Draft */}
            {showLoadDraftModal && foundDraft && (
                <LoadDraftModal
                    draft={foundDraft}
                    onConfirm={handleConfirmLoadDraft}
                    onCancel={handleCancelLoadDraft}
                    onClose={handleCancelLoadDraft}
                />
            )}
            
            {/* FORMULÁRIO */}
            <div className="form-sections">
                
                {/* Step 4 - Worker Info (CPF) */}
                <div className="form-section">
                    <h3>Step 4 - Identificação do Trabalhador</h3>
                    
                    <div className="form-field">
                        <label htmlFor="cpfTrab">
                            CPF do Trabalhador <span className="required">*</span>
                        </label>
                        <input
                            type="text"
                            id="cpfTrab"
                            name="cpfTrab"
                            value={formData.ideTrab.cpfTrab}
                            onChange={handleCPFChange}
                            placeholder="000.000.000-00"
                            maxLength="14"
                            disabled={isSearching}
                        />
                        {isSearching && (
                            <small className="field-hint">
                                🔍 Buscando rascunhos...
                            </small>
                        )}
                    </div>
                    
                    <div className="form-field">
                        <label htmlFor="nmTrab">
                            Nome do Trabalhador <span className="required">*</span>
                        </label>
                        <input
                            type="text"
                            id="nmTrab"
                            name="nmTrab"
                            value={formData.ideTrab.nmTrab}
                            onChange={(e) => setFormData(prev => ({
                                ...prev,
                                ideTrab: { ...prev.ideTrab, nmTrab: e.target.value }
                            }))}
                        />
                    </div>
                    
                    {/* ... outros campos ... */}
                </div>
                
                {/* Botão de salvamento manual (opcional) */}
                <div className="form-actions">
                    <button 
                        type="button" 
                        onClick={handleManualSave}
                        disabled={isSaving}
                        className="btn-save-draft"
                    >
                        {isSaving ? '⏳ Salvando...' : '💾 Salvar Rascunho'}
                    </button>
                    
                    {/* ... outros botões ... */}
                </div>
            </div>
            
            {/* Status de auto-save (rodapé) */}
            <div className="form-footer">
                <small className="autosave-status">
                    {isSaving && '⏳ Salvando automaticamente...'}
                    {!isSaving && lastSaved && `✅ Último salvamento: ${lastSaved.toLocaleTimeString('pt-BR')}`}
                    {!isSaving && !lastSaved && '📝 Dados não salvos'}
                </small>
            </div>
        </div>
    );
}

export default MainForm;


// ========================================
// CSS ADICIONAL NECESSÁRIO
// ========================================

/*
.main-form-container {
    position: relative;
    padding: 20px;
}

.form-section {
    margin-bottom: 30px;
    padding: 20px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.form-field {
    margin-bottom: 16px;
}

.form-field label {
    display: block;
    font-weight: 600;
    margin-bottom: 6px;
    color: #333;
}

.required {
    color: #f44336;
}

.form-field input {
    width: 100%;
    padding: 10px;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 14px;
}

.form-field input:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-field input:disabled {
    background-color: #f5f5f5;
    cursor: not-allowed;
}

.field-hint {
    display: block;
    margin-top: 4px;
    font-size: 12px;
    color: #666;
}

.form-actions {
    margin-top: 30px;
    display: flex;
    gap: 12px;
}

.btn-save-draft {
    padding: 10px 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 6px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s;
}

.btn-save-draft:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

.btn-save-draft:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.form-footer {
    margin-top: 20px;
    padding-top: 16px;
    border-top: 1px solid #e0e0e0;
    text-align: center;
}

.autosave-status {
    color: #666;
    font-size: 13px;
}
*/
