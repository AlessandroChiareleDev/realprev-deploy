import React from 'react';
import './LoadDraftModal.css';

/**
 * Modal para confirmar carregamento de processo existente
 * Exibido quando um processo é encontrado para o CPF informado
 */
const LoadDraftModal = ({ processo, onConfirm, onCancel, onClose }) => {
    if (!processo) return null;
    
    // Formatação de dados
    const formatCPF = (cpf) => {
        if (!cpf) return 'N/A';
        const cleaned = cpf.replace(/\D/g, '');
        if (cleaned.length !== 11) return cpf;
        return cleaned.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
    };
    
    const formatDate = (dateStr) => {
        if (!dateStr) return 'N/A';
        try {
            const date = new Date(dateStr);
            return date.toLocaleString('pt-BR', {
                day: '2-digit',
                month: '2-digit',
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        } catch {
            return dateStr;
        }
    };
    
    const formatRelativeTime = (dateStr) => {
        if (!dateStr) return '';
        try {
            const date = new Date(dateStr);
            const now = new Date();
            const diffMs = now - date;
            const diffMins = Math.floor(diffMs / 60000);
            const diffHours = Math.floor(diffMins / 60);
            const diffDays = Math.floor(diffHours / 24);
            
            if (diffMins < 1) return 'agora mesmo';
            if (diffMins < 60) return `há ${diffMins} minuto${diffMins > 1 ? 's' : ''}`;
            if (diffHours < 24) return `há ${diffHours} hora${diffHours > 1 ? 's' : ''}`;
            if (diffDays < 7) return `há ${diffDays} dia${diffDays > 1 ? 's' : ''}`;
            return formatDate(dateStr);
        } catch {
            return formatDate(dateStr);
        }
    };
    
    // Extrair dados do processo
    const formData = processo.formData || {};
    const cpf = processo.cpfTrab || formData.ideTrab?.cpfTrab;
    const nome = formData.ideTrab?.nmTrab;
    const proc = processo.nrProcTrab || formData.infoProcesso?.nrProcTrab;
    const periodos = processo.periodos || 0;
    const updatedAt = processo.updatedAt;
    const status = processo.status;
    
    // Badge de status
    const getStatusBadge = (status) => {
        const badges = {
            'draft': { text: 'Rascunho', color: '#FFA726' },
            'generated': { text: 'XML Gerado', color: '#66BB6A' },
            'signed': { text: 'Assinado', color: '#42A5F5' },
            'sent': { text: 'Enviado', color: '#AB47BC' }
        };
        
        const badge = badges[status] || badges['draft'];
        
        return (
            <span 
                className="status-badge"
                style={{ 
                    backgroundColor: badge.color,
                    color: 'white',
                    padding: '4px 8px',
                    borderRadius: '4px',
                    fontSize: '12px',
                    fontWeight: 'bold',
                    marginLeft: '8px'
                }}
            >
                {badge.text}
            </span>
        );
    };
    
    return (
        <div className="modal-overlay" onClick={onClose}>
            <div className="modal-dialog" onClick={(e) => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>
                        📋 Rascunho Encontrado
                        {status && getStatusBadge(status)}
                    </h2>
                    <button 
                        className="modal-close-btn" 
                        onClick={onClose}
                        title="Fechar"
                    >
                        ✕
                    </button>
                </div>
                
                <div className="modal-body">
                    <div className="alert alert-info">
                        <strong>💡 Informação:</strong> Encontramos um rascunho salvo anteriormente para este CPF.
                    </div>
                    
                    <div className="processo-details">
                        <div className="detail-row">
                            <span className="detail-label">👤 CPF:</span>
                            <span className="detail-value">{formatCPF(cpf)}</span>
                        </div>
                        
                        {nome && (
                            <div className="detail-row">
                                <span className="detail-label">📝 Nome:</span>
                                <span className="detail-value">{nome}</span>
                            </div>
                        )}
                        
                        {proc && (
                            <div className="detail-row">
                                <span className="detail-label">⚖️ Processo:</span>
                                <span className="detail-value">{proc}</span>
                            </div>
                        )}
                        
                        {periodos > 0 && (
                            <div className="detail-row">
                                <span className="detail-label">📅 Períodos:</span>
                                <span className="detail-value">{periodos}</span>
                            </div>
                        )}
                        
                        <div className="detail-row">
                            <span className="detail-label">🕒 Última atualização:</span>
                            <span className="detail-value">
                                {formatDate(updatedAt)}
                                <span className="relative-time"> ({formatRelativeTime(updatedAt)})</span>
                            </span>
                        </div>
                        
                        {processo.createdBy && (
                            <div className="detail-row">
                                <span className="detail-label">👨‍💼 Criado por:</span>
                                <span className="detail-value">{processo.createdBy}</span>
                            </div>
                        )}
                    </div>
                    
                    <div className="modal-question">
                        <p><strong>❓ Deseja carregar os dados deste rascunho?</strong></p>
                        <p className="modal-warning">
                            ⚠️ <em>Os dados atuais do formulário serão substituídos.</em>
                        </p>
                    </div>
                </div>
                
                <div className="modal-footer">
                    <button 
                        onClick={onCancel} 
                        className="btn btn-secondary"
                    >
                        ❌ Continuar sem Carregar
                    </button>
                    <button 
                        onClick={onConfirm} 
                        className="btn btn-primary"
                    >
                        ✅ Carregar Rascunho
                    </button>
                </div>
            </div>
        </div>
    );
};

export default LoadDraftModal;
