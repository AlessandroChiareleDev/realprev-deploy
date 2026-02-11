import React from 'react';
import './AutoSaveIndicator.css';

/**
 * Indicador visual de auto-save
 * Mostra o status do salvamento e última vez que foi salvo
 */
const AutoSaveIndicator = ({ isSaving, lastSaved, hasUnsavedChanges, saveError }) => {
    // Formatar tempo relativo
    const formatRelativeTime = (date) => {
        if (!date) return '';
        
        const now = new Date();
        const diffMs = now - new Date(date);
        const diffSecs = Math.floor(diffMs / 1000);
        const diffMins = Math.floor(diffSecs / 60);
        const diffHours = Math.floor(diffMins / 60);
        
        if (diffSecs < 5) return 'agora mesmo';
        if (diffSecs < 60) return `há ${diffSecs}s`;
        if (diffMins < 60) return `há ${diffMins}min`;
        if (diffHours < 24) return `há ${diffHours}h`;
        
        return date.toLocaleString('pt-BR', {
            day: '2-digit',
            month: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });
    };
    
    // Determinar qual badge mostrar
    const renderBadge = () => {
        // Erro ao salvar
        if (saveError) {
            return (
                <div className="autosave-badge autosave-error" title={saveError}>
                    <span className="badge-icon">❌</span>
                    <span className="badge-text">Erro ao salvar</span>
                </div>
            );
        }
        
        // Salvando...
        if (isSaving) {
            return (
                <div className="autosave-badge autosave-saving">
                    <span className="badge-icon spinner">⏳</span>
                    <span className="badge-text">Salvando...</span>
                </div>
            );
        }
        
        // Com mudanças não salvas
        if (hasUnsavedChanges && lastSaved) {
            return (
                <div className="autosave-badge autosave-pending" title="Há mudanças não salvas">
                    <span className="badge-icon">⚠️</span>
                    <span className="badge-text">
                        Mudanças não salvas (salvo {formatRelativeTime(lastSaved)})
                    </span>
                </div>
            );
        }
        
        // Salvo com sucesso
        if (lastSaved) {
            return (
                <div className="autosave-badge autosave-success">
                    <span className="badge-icon">✅</span>
                    <span className="badge-text">
                        Salvo {formatRelativeTime(lastSaved)}
                    </span>
                </div>
            );
        }
        
        // Sem dados salvos ainda
        return (
            <div className="autosave-badge autosave-none">
                <span className="badge-icon">📝</span>
                <span className="badge-text">Não salvo</span>
            </div>
        );
    };
    
    return (
        <div className="autosave-indicator">
            {renderBadge()}
        </div>
    );
};

export default AutoSaveIndicator;
