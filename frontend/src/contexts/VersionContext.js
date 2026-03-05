import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { APP_VERSION as STATIC_VERSION, BUILD_DATE as STATIC_BUILD_DATE } from '../version';

/**
 * ============================================
 * 🏷️ VERSION CONTEXT - eSocial S-2500/S-2501
 * ============================================
 * 
 * Busca versão e changelog automaticamente do backend (GET /api/version).
 * Fonte única de verdade: python-backend/changelog.json
 * 
 * Não é mais necessário editar version.js manualmente.
 * Para atualizar versão/changelog, edite apenas changelog.json no backend.
 */

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8001';
const CACHE_KEY_DATA = 'esocial_version_cache';
const CACHE_KEY_SEEN = 'esocial_changelog_last_seen';
const CACHE_TTL_MS = 5 * 60 * 1000; // 5 minutos de cache
const CACHE_SEEN_DAYS = 90;

// Fallback quando backend não responde (usa versão estática compilada)
const FALLBACK = {
  version: STATIC_VERSION,
  build_date: STATIC_BUILD_DATE,
  changelog: [],
  category_meta: {}
};

// Categorias padrão (fallback)
const DEFAULT_CATEGORY_META = {
  government:  { icon: '🏛️', label: 'Governo/eSocial', color: '#dc2626' },
  xml:         { icon: '📄', label: 'XML/Layout',       color: '#2563eb' },
  feature:     { icon: '✨', label: 'Funcionalidade',   color: '#7c3aed' },
  bugfix:      { icon: '🔧', label: 'Correção',         color: '#ea580c' },
  security:    { icon: '🔒', label: 'Segurança',        color: '#059669' },
  performance: { icon: '⚡', label: 'Performance',      color: '#d97706' },
  rules:       { icon: '📋', label: 'Regras',           color: '#0891b2' }
};

const VersionContext = createContext(null);

/**
 * Hook para consumir dados de versão
 */
export const useVersion = () => {
  const ctx = useContext(VersionContext);
  if (!ctx) throw new Error('useVersion deve ser usado dentro de <VersionProvider>');
  return ctx;
};

/**
 * Provider que busca dados de versão do backend
 */
export const VersionProvider = ({ children }) => {
  const [versionData, setVersionData] = useState(() => {
    // Tentar carregar do cache localStorage para render imediato
    try {
      const cached = JSON.parse(localStorage.getItem(CACHE_KEY_DATA));
      if (cached && cached.expiresAt > Date.now()) {
        return cached.data;
      }
    } catch { /* ignore */ }
    return FALLBACK;
  });
  const [loading, setLoading] = useState(true);

  const fetchVersion = useCallback(async () => {
    try {
      // Rota pública — não envia token
      const resp = await fetch(`${API_BASE}/api/version`);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      
      const data = await resp.json();
      
      // Salvar no cache
      localStorage.setItem(CACHE_KEY_DATA, JSON.stringify({
        data,
        expiresAt: Date.now() + CACHE_TTL_MS
      }));
      
      setVersionData(data);
    } catch (err) {
      console.warn('⚠️ Falha ao buscar versão do backend:', err.message);
      // Mantém dados do cache ou fallback
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchVersion();
  }, [fetchVersion]);

  // Dados derivados
  const appVersion = versionData.version || FALLBACK.version;
  const buildDate = versionData.build_date || FALLBACK.build_date;
  const changelog = versionData.changelog || FALLBACK.changelog;
  const categoryMeta = {
    ...DEFAULT_CATEGORY_META,
    ...(versionData.category_meta || {})
  };

  // --- Funções auxiliares ---

  const getVersionLabel = (type) => {
    switch (type) {
      case 'major': return { label: 'Major', color: '#dc2626', bg: 'rgba(220, 38, 38, 0.1)' };
      case 'minor': return { label: 'Minor', color: '#2563eb', bg: 'rgba(37, 99, 235, 0.1)' };
      case 'patch': return { label: 'Patch', color: '#059669', bg: 'rgba(5, 150, 105, 0.1)' };
      default:      return { label: type,    color: '#64748b', bg: 'rgba(100, 116, 139, 0.1)' };
    }
  };

  const getLastSeenVersion = () => {
    try {
      const data = JSON.parse(localStorage.getItem(CACHE_KEY_SEEN));
      if (!data) return null;
      const expiresAt = new Date(data.expiresAt);
      if (expiresAt < new Date()) {
        localStorage.removeItem(CACHE_KEY_SEEN);
        return null;
      }
      return data.version;
    } catch {
      return null;
    }
  };

  const setLastSeenVersion = (version) => {
    const expiresAt = new Date();
    expiresAt.setDate(expiresAt.getDate() + CACHE_SEEN_DAYS);
    localStorage.setItem(CACHE_KEY_SEEN, JSON.stringify({
      version,
      expiresAt: expiresAt.toISOString()
    }));
  };

  const hasUnseenUpdates = useCallback(() => {
    if (!appVersion || appVersion === '...') return false;
    const lastSeen = getLastSeenVersion();
    return lastSeen !== appVersion;
  }, [appVersion]);

  const getUnseenChangelog = useCallback(() => {
    const lastSeen = getLastSeenVersion();
    if (!lastSeen) return changelog;
    const unseen = [];
    for (const release of changelog) {
      if (release.version === lastSeen) break;
      unseen.push(release);
    }
    return unseen.length > 0 ? unseen : changelog;
  }, [changelog]);

  const value = {
    // Dados
    appVersion,
    buildDate,
    changelog,
    categoryMeta,
    loading,
    // Funções
    getVersionLabel,
    getLastSeenVersion,
    setLastSeenVersion,
    hasUnseenUpdates,
    getUnseenChangelog,
    refetch: fetchVersion
  };

  return (
    <VersionContext.Provider value={value}>
      {children}
    </VersionContext.Provider>
  );
};

export default VersionContext;
