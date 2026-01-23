import React, { useState } from 'react';
import './Settings.css';

// Role Icons
const RoleIcons = {
  admin: (
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
      <path d="m9 12 2 2 4-4"/>
    </svg>
  ),
  operador: (
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="3"/>
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
    </svg>
  ),
  consulta: (
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="11" cy="11" r="8"/>
      <line x1="21" y1="21" x2="16.65" y2="16.65"/>
    </svg>
  ),
  user: (
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
      <circle cx="12" cy="7" r="4"/>
    </svg>
  )
};

const roleDescriptions = {
  admin: 'Acesso total ao sistema. Pode gerenciar usuários, configurações e todas as operações.',
  operador: 'Pode realizar operações do dia-a-dia. Sem acesso a configurações e gestão de usuários.',
  consulta: 'Apenas visualização. Não pode realizar alterações no sistema.',
  user: 'Usuário padrão com permissões básicas de operação.'
};

const roleColors = {
  admin: { bg: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: '#fff' },
  operador: { bg: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)', color: '#fff' },
  consulta: { bg: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)', color: '#fff' },
  user: { bg: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)', color: '#fff' }
};

const Settings = () => {
  const [message, setMessage] = useState('');
  const [messageType, setMessageType] = useState('success');
  const [expandedRole, setExpandedRole] = useState(null);
  
  const [rbacStrict, setRbacStrict] = useState(() => {
    try {
      const v = localStorage.getItem('rbac_strict');
      return v === null ? true : JSON.parse(v);
    } catch {
      return true;
    }
  });

  const defaultPolicy = {
    admin: { canSave: true, canEdit: true, canConsult: true, canDelete: true, canCalculate: true, canSettings: true, canAdmin: true, canTabelas: true },
    operador: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false, canTabelas: false },
    consulta: { canSave: false, canEdit: false, canConsult: true, canDelete: false, canCalculate: false, canSettings: false, canAdmin: false, canTabelas: false },
    user: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false, canTabelas: false },
  };

  const [policy, setPolicy] = useState(() => {
    try {
      const v = localStorage.getItem('rbac_policy');
      return v ? JSON.parse(v) : defaultPolicy;
    } catch {
      return defaultPolicy;
    }
  });

  const showMessage = (msg, type = 'success') => {
    setMessage(msg);
    setMessageType(type);
    setTimeout(() => setMessage(''), 3000);
  };

  const handleSaveRbac = () => {
    try {
      localStorage.setItem('rbac_strict', JSON.stringify(rbacStrict));
      showMessage('✓ Preferência de RBAC atualizada com sucesso!');
    } catch (e) {
      showMessage('✗ Não foi possível salvar a preferência de RBAC.', 'error');
    }
  };

  const updatePermission = (role, key, value) => {
    setPolicy(prev => ({
      ...prev,
      [role]: {
        ...prev[role],
        [key]: value,
      },
    }));
  };

  const handleSavePolicy = () => {
    try {
      localStorage.setItem('rbac_policy', JSON.stringify(policy));
      showMessage('✓ Política de RBAC por perfil atualizada!');
    } catch (e) {
      showMessage('✗ Não foi possível salvar a política de RBAC.', 'error');
    }
  };

  const toggleRole = (role) => {
    setExpandedRole(expandedRole === role ? null : role);
  };

  const countPermissions = (role) => {
    return Object.values(policy[role]).filter(Boolean).length;
  };

  const permissionLabels = [
    { key: 'canSave', label: 'Salvar', icon: '💾', desc: 'Pode salvar novos registros' },
    { key: 'canEdit', label: 'Editar', icon: '✏️', desc: 'Pode editar registros existentes' },
    { key: 'canConsult', label: 'Consultar', icon: '🔍', desc: 'Pode visualizar dados' },
    { key: 'canDelete', label: 'Excluir', icon: '🗑️', desc: 'Pode remover registros' },
    { key: 'canCalculate', label: 'Calcular', icon: '🧮', desc: 'Pode executar cálculos' },
    { key: 'canSettings', label: 'Configurações', icon: '⚙️', desc: 'Acesso às configurações' },
    { key: 'canAdmin', label: 'Admin', icon: '👑', desc: 'Gerenciar usuários' },
    { key: 'canTabelas', label: 'Tabelas', icon: '📋', desc: 'Acesso às tabelas do sistema' },
  ];

  return (
    <div className="settings-page">
      {/* Header */}
      <div className="settings-header">
        <div className="settings-header-content">
          <div className="settings-icon">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="3"/>
              <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
            </svg>
          </div>
          <div>
            <h1 className="settings-title">Configurações do Sistema</h1>
            <p className="settings-subtitle">Gerencie permissões e controle de acesso</p>
          </div>
        </div>
      </div>

      {/* Message Toast */}
      {message && (
        <div className={`settings-toast ${messageType}`}>
          {message}
        </div>
      )}

      <div className="settings-content">
        {/* RBAC Toggle Card */}
        <div className="settings-card rbac-toggle-card">
          <div className="card-header">
            <div className="card-icon rbac-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
            </div>
            <div>
              <h2 className="card-title">Controle de Acesso (RBAC)</h2>
              <p className="card-description">Role-Based Access Control - Sistema de permissões por perfil</p>
            </div>
          </div>
          <div className="rbac-toggle-content">
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={rbacStrict}
                onChange={(e) => setRbacStrict(e.target.checked)}
              />
              <span className="toggle-slider"></span>
              <span className="toggle-label">
                {rbacStrict ? 'RBAC Ativado' : 'RBAC Desativado'}
              </span>
            </label>
            <p className="toggle-description">
              {rbacStrict 
                ? 'Permissões estão sendo aplicadas conforme o perfil do usuário.' 
                : 'Todos os usuários têm acesso total (não recomendado).'}
            </p>
            <button className="save-btn primary" onClick={handleSaveRbac}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/>
                <polyline points="17,21 17,13 7,13 7,21"/>
                <polyline points="7,3 7,8 15,8"/>
              </svg>
              Salvar Preferência
            </button>
          </div>
        </div>

        {/* User Types Overview */}
        <div className="settings-card">
          <div className="card-header">
            <div className="card-icon users-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                <circle cx="9" cy="7" r="4"/>
                <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
              </svg>
            </div>
            <div>
              <h2 className="card-title">Tipos de Usuário</h2>
              <p className="card-description">4 perfis disponíveis no sistema</p>
            </div>
          </div>

          <div className="user-types-grid">
            {['admin', 'operador', 'consulta', 'user'].map(role => (
              <div 
                key={role} 
                className={`user-type-card ${expandedRole === role ? 'expanded' : ''}`}
                onClick={() => toggleRole(role)}
              >
                <div className="user-type-header" style={{ background: roleColors[role].bg }}>
                  <div className="user-type-icon">
                    {RoleIcons[role]}
                  </div>
                  <div className="user-type-info">
                    <h3 className="user-type-name">{role.charAt(0).toUpperCase() + role.slice(1)}</h3>
                    <span className="user-type-permissions">
                      {countPermissions(role)}/7 permissões
                    </span>
                  </div>
                  <div className="expand-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <polyline points={expandedRole === role ? "18,15 12,9 6,15" : "6,9 12,15 18,9"}/>
                    </svg>
                  </div>
                </div>
                
                <div className="user-type-description">
                  {roleDescriptions[role]}
                </div>

                {expandedRole === role && (
                  <div className="user-type-permissions-detail">
                    <div className="permissions-grid">
                      {permissionLabels.map(perm => (
                        <label 
                          key={perm.key} 
                          className={`permission-item ${policy[role][perm.key] ? 'active' : ''}`}
                          onClick={(e) => e.stopPropagation()}
                        >
                          <div className="permission-checkbox">
                            <input
                              type="checkbox"
                              checked={!!policy[role][perm.key]}
                              onChange={(e) => updatePermission(role, perm.key, e.target.checked)}
                            />
                            <span className="checkmark"></span>
                          </div>
                          <div className="permission-info">
                            <span className="permission-icon">{perm.icon}</span>
                            <span className="permission-label">{perm.label}</span>
                          </div>
                        </label>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="save-policy-section">
            <button className="save-btn gradient" onClick={handleSavePolicy}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/>
                <polyline points="17,21 17,13 7,13 7,21"/>
                <polyline points="7,3 7,8 15,8"/>
              </svg>
              Salvar Todas as Permissões
            </button>
          </div>
        </div>

        {/* Permission Matrix */}
        <div className="settings-card">
          <div className="card-header">
            <div className="card-icon matrix-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="3" width="7" height="7"/>
                <rect x="14" y="3" width="7" height="7"/>
                <rect x="14" y="14" width="7" height="7"/>
                <rect x="3" y="14" width="7" height="7"/>
              </svg>
            </div>
            <div>
              <h2 className="card-title">Matriz de Permissões</h2>
              <p className="card-description">Clique em ✓ ou ✗ para alterar as permissões</p>
            </div>
          </div>

          <div className="permission-matrix">
            <table>
              <thead>
                <tr>
                  <th>Perfil</th>
                  {permissionLabels.map(p => (
                    <th key={p.key} title={p.desc}>
                      <div className="matrix-header-cell">
                        <span className="matrix-icon">{p.icon}</span>
                        <span className="matrix-label">{p.label}</span>
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {['admin', 'operador', 'consulta', 'user'].map(role => (
                  <tr key={role}>
                    <td className="role-cell">
                      <span className="role-badge" style={{ background: roleColors[role].bg }}>
                        {role}
                      </span>
                    </td>
                    {permissionLabels.map(p => (
                      <td key={p.key} className="permission-cell">
                        <button 
                          className={`permission-toggle ${policy[role][p.key] ? 'allowed' : 'denied'}`}
                          onClick={() => updatePermission(role, p.key, !policy[role][p.key])}
                          title={`${policy[role][p.key] ? 'Desativar' : 'Ativar'} ${p.label} para ${role}`}
                        >
                          {policy[role][p.key] ? '✓' : '✗'}
                        </button>
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings;