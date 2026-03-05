import React, { useState, useEffect, useMemo } from 'react';
import ReactDOM from 'react-dom';
import { useVersion } from '../contexts/VersionContext';
import './WhatsNew.css';

/**
 * WhatsNew Modal Component
 * 
 * - Exibe changelog com versões e categorias
 * - Badge de notificação para atualizações não vistas
 * - Cache de 90 dias no localStorage
 * - Auto-exibição na primeira visita após update
 */

const WhatsNew = ({ open: controlledOpen, onOpenChange }) => {
  const { 
    appVersion: APP_VERSION, 
    buildDate: BUILD_DATE, 
    changelog: CHANGELOG, 
    categoryMeta: CATEGORY_META,
    getVersionLabel,
    hasUnseenUpdates,
    setLastSeenVersion,
    getUnseenChangelog
  } = useVersion();

  const [internalOpen, setInternalOpen] = useState(false);
  const isOpen = controlledOpen !== undefined ? controlledOpen : internalOpen;
  const [hasUnseen, setHasUnseen] = useState(false);
  const [filterCategory, setFilterCategory] = useState('all');
  const [showAutoModal, setShowAutoModal] = useState(false);

  const setIsOpen = (val) => {
    setInternalOpen(val);
    if (onOpenChange) onOpenChange(val);
  };

  // Sincronizar com prop controlada
  useEffect(() => {
    if (controlledOpen !== undefined) {
      setInternalOpen(controlledOpen);
    }
  }, [controlledOpen]);

  // Verificar se há atualizações não vistas
  useEffect(() => {
    const unseen = hasUnseenUpdates();
    setHasUnseen(unseen);
    
    // Auto-abrir modal na primeira visita após atualização
    if (unseen) {
      const autoShown = sessionStorage.getItem('whatsnew_auto_shown');
      if (!autoShown) {
        setShowAutoModal(true);
        setIsOpen(true);
        sessionStorage.setItem('whatsnew_auto_shown', 'true');
      }
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Marcar como visto ao abrir
  const handleOpen = () => {
    setIsOpen(true);
    setShowAutoModal(false);
  };

  const handleClose = () => {
    setIsOpen(false);
    setShowAutoModal(false);
    setLastSeenVersion(APP_VERSION);
    setHasUnseen(false);
  };

  // Filtrar changelog por categoria
  const filteredChangelog = useMemo(() => {
    if (filterCategory === 'all') return CHANGELOG;
    
    return CHANGELOG.map(release => ({
      ...release,
      entries: release.entries.filter(e => e.category === filterCategory)
    })).filter(release => release.entries.length > 0);
  }, [filterCategory, CHANGELOG]);

  // Categorias únicas usadas no changelog
  const usedCategories = useMemo(() => {
    const cats = new Set();
    CHANGELOG.forEach(release => {
      release.entries.forEach(entry => cats.add(entry.category));
    });
    return Array.from(cats);
  }, [CHANGELOG]);

  const unseenReleases = useMemo(() => getUnseenChangelog(), [getUnseenChangelog]);

  const formatDate = (dateStr) => {
    if (!dateStr || !dateStr.includes('-')) return dateStr || '';
    const [y, m, d] = dateStr.split('-');
    return `${d}/${m}/${y}`;
  };

  return (
    <>
      {/* Side Panel - rendered via portal to escape sidebar overflow:hidden */}
      {isOpen && ReactDOM.createPortal(
        <>
          <div className="whatsnew-backdrop" onClick={handleClose} />
          <div className="whatsnew-panel" onClick={(e) => e.stopPropagation()}>
            
            {/* Modal Header */}
            <div className="whatsnew-header">
              <div className="whatsnew-header-left">
                <div className="whatsnew-icon-container">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                  </svg>
                </div>
                <div>
                  <h2 className="whatsnew-title">Novidades</h2>
                  <span className="whatsnew-subtitle">
                    Versão {APP_VERSION} • {formatDate(BUILD_DATE)}
                  </span>
                </div>
              </div>
              <button className="whatsnew-close" onClick={handleClose}>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="18" y1="6" x2="6" y2="18"/>
                  <line x1="6" y1="6" x2="18" y2="18"/>
                </svg>
              </button>
            </div>

            {/* Auto-modal highlight */}
            {showAutoModal && unseenReleases.length > 0 && (
              <div className="whatsnew-highlight-banner">
                <span className="whatsnew-highlight-icon">🎉</span>
                <span>
                  {unseenReleases.length === 1 
                    ? 'Nova versão disponível!' 
                    : `${unseenReleases.length} novas versões disponíveis!`
                  }
                </span>
              </div>
            )}

            {/* Category Filter */}
            <div className="whatsnew-filters">
              <button
                className={`whatsnew-filter-btn ${filterCategory === 'all' ? 'active' : ''}`}
                onClick={() => setFilterCategory('all')}
              >
                Todas
              </button>
              {usedCategories.map(cat => {
                const meta = CATEGORY_META[cat] || { icon: '❓', label: cat, color: '#64748b' };
                return (
                  <button
                    key={cat}
                    className={`whatsnew-filter-btn ${filterCategory === cat ? 'active' : ''}`}
                    onClick={() => setFilterCategory(cat)}
                    style={filterCategory === cat ? { borderColor: meta.color, color: meta.color } : {}}
                  >
                    <span className="whatsnew-filter-icon">{meta.icon}</span>
                    {meta.label}
                  </button>
                );
              })}
            </div>

            {/* Changelog Content */}
            <div className="whatsnew-content">
              {filteredChangelog.length === 0 && (
                <div style={{ textAlign: 'center', padding: '2rem', color: '#94a3b8' }}>
                  <p>Carregando novidades...</p>
                </div>
              )}
              {filteredChangelog.map((release) => {
                const vLabel = getVersionLabel(release.type);
                return (
                  <div key={release.version} className="whatsnew-release">
                    <div className="whatsnew-release-header">
                      <div className="whatsnew-release-info">
                        <span className="whatsnew-version">v{release.version}</span>
                        <span 
                          className="whatsnew-type-badge"
                          style={{ color: vLabel.color, background: vLabel.bg }}
                        >
                          {vLabel.label}
                        </span>
                      </div>
                      <span className="whatsnew-release-date">{formatDate(release.date)}</span>
                    </div>
                    <h3 className="whatsnew-release-title">{release.title}</h3>
                    
                    <div className="whatsnew-entries">
                      {release.entries.map((entry, idx) => {
                        const catMeta = CATEGORY_META[entry.category] || { icon: '❓', label: entry.category, color: '#64748b' };
                        return (
                          <div key={idx} className="whatsnew-entry">
                            <div className="whatsnew-entry-header">
                              <span 
                                className="whatsnew-category-tag"
                                style={{ color: catMeta.color, background: `${catMeta.color}15` }}
                              >
                                <span>{catMeta.icon}</span>
                                {catMeta.label}
                              </span>
                              <span className="whatsnew-entry-title">{entry.title}</span>
                            </div>
                            <p className="whatsnew-entry-desc">{entry.description}</p>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Modal Footer */}
            <div className="whatsnew-footer">
              <div className="whatsnew-footer-info">
                <span className="whatsnew-footer-version">eSocial S-2500/S-2501 • v{APP_VERSION}</span>
                <span className="whatsnew-footer-cache">Cache de novidades: 90 dias</span>
              </div>
              <button className="whatsnew-footer-btn" onClick={handleClose}>
                Entendi
              </button>
            </div>
          </div>
        </>,
        document.body
      )}
    </>
  );
};

export default WhatsNew;
