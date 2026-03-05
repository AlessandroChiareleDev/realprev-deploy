/**
 * ============================================
 * 🏷️ SISTEMA DE VERSIONAMENTO - eSocial S-2500/S-2501
 * ============================================
 * 
 * ⚠️  ARQUIVO LEGADO - NÃO EDITAR MANUALMENTE
 * 
 * A fonte única de verdade agora é:
 *   python-backend/changelog.json  →  GET /api/version
 * 
 * Os componentes usam o VersionContext (contexts/VersionContext.js)
 * que busca dados do backend automaticamente.
 * 
 * Este arquivo mantém exports estáticos apenas como fallback
 * para compatibilidade durante a migração.
 * 
 * Para adicionar novas versões/changelog:
 *   1. Edite python-backend/changelog.json
 *   2. Reinicie o backend
 *   3. O frontend busca automaticamente via /api/version
 */

// Fallback estático (usado apenas se VersionContext não estiver disponível)
export const APP_VERSION = '5.2.0';
export const BUILD_DATE = '2026-03-03';
export const CHANGELOG = [];
export const CATEGORY_META = {
  government:  { icon: '🏛️', label: 'Governo/eSocial', color: '#dc2626' },
  xml:         { icon: '📄', label: 'XML/Layout',       color: '#2563eb' },
  feature:     { icon: '✨', label: 'Funcionalidade',   color: '#7c3aed' },
  bugfix:      { icon: '🔧', label: 'Correção',         color: '#ea580c' },
  security:    { icon: '🔒', label: 'Segurança',        color: '#059669' },
  performance: { icon: '⚡', label: 'Performance',      color: '#d97706' },
  rules:       { icon: '📋', label: 'Regras',           color: '#0891b2' }
};

export const getVersionLabel = (type) => {
  switch (type) {
    case 'major': return { label: 'Major', color: '#dc2626', bg: 'rgba(220, 38, 38, 0.1)' };
    case 'minor': return { label: 'Minor', color: '#2563eb', bg: 'rgba(37, 99, 235, 0.1)' };
    case 'patch': return { label: 'Patch', color: '#059669', bg: 'rgba(5, 150, 105, 0.1)' };
    default:      return { label: type,    color: '#64748b', bg: 'rgba(100, 116, 139, 0.1)' };
  }
};

const CACHE_KEY = 'esocial_changelog_last_seen';
const CACHE_DAYS = 90;

export const getLastSeenVersion = () => {
  try {
    const data = JSON.parse(localStorage.getItem(CACHE_KEY));
    if (!data) return null;
    const expiresAt = new Date(data.expiresAt);
    if (expiresAt < new Date()) {
      localStorage.removeItem(CACHE_KEY);
      return null;
    }
    return data.version;
  } catch {
    return null;
  }
};

export const setLastSeenVersion = (version) => {
  const expiresAt = new Date();
  expiresAt.setDate(expiresAt.getDate() + CACHE_DAYS);
  localStorage.setItem(CACHE_KEY, JSON.stringify({ version, expiresAt: expiresAt.toISOString() }));
};

export const hasUnseenUpdates = () => {
  const lastSeen = getLastSeenVersion();
  return lastSeen !== APP_VERSION;
};

export const getUnseenChangelog = () => {
  return CHANGELOG;
};

