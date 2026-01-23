import React, { useState } from 'react';
import './DashboardLayout.css';

const Settings = () => {
  const [message, setMessage] = useState('');
  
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
  const token = localStorage.getItem('access_token');

  const handleSaveRbac = () => {
    try {
      localStorage.setItem('rbac_strict', JSON.stringify(rbacStrict));
      setMessage('Preferência de RBAC atualizada.');
    } catch (e) {
      setMessage('Não foi possível salvar a preferência de RBAC.');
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
      setMessage('Política de RBAC por perfil atualizada.');
    } catch (e) {
      setMessage('Não foi possível salvar a política de RBAC.');
    }
  };

  return (
    <div className="settings-container">
      <div className="card">
        <h2 className="card-title">Configurações do Sistema</h2>

        <fieldset className="fieldset">
          <legend>RBAC</legend>
          <div className="form-row">
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <input
                type="checkbox"
                checked={rbacStrict}
                onChange={(e) => setRbacStrict(e.target.checked)}
              />
              Habilitar RBAC estrito (restringe ações por perfil)
            </label>
          </div>
          <div className="button-group" style={{ marginTop: '0.75rem' }}>
            <button className="gradient-button" type="button" onClick={handleSaveRbac}>Salvar Preferência</button>
          </div>
        </fieldset>

        <fieldset className="fieldset" style={{ marginTop: '1rem' }}>
          <legend>Política por Perfil</legend>
          {['admin','operador','consulta','user'].map(role => (
            <div key={role} className="card" style={{ marginTop: '0.5rem' }}>
              <h3 className="card-title" style={{ fontSize: '1rem' }}>Perfil: {role}</h3>
              <div className="form-row" style={{ flexWrap: 'wrap', gap: '1rem' }}>
                {[
                  { key: 'canSave', label: 'Salvar' },
                  { key: 'canEdit', label: 'Editar' },
                  { key: 'canConsult', label: 'Consultar' },
                  { key: 'canDelete', label: 'Excluir' },
                  { key: 'canCalculate', label: 'Calcular' },
                  { key: 'canSettings', label: 'Configurações' },
                  { key: 'canAdmin', label: 'Admin Usuários' },
                  { key: 'canTabelas', label: 'Tabelas' },
                ].map(opt => (
                  <label key={opt.key} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <input
                      type="checkbox"
                      checked={!!policy[role][opt.key]}
                      onChange={(e) => updatePermission(role, opt.key, e.target.checked)}
                    />
                    {opt.label}
                  </label>
                ))}
              </div>
            </div>
          ))}
          <div className="button-group" style={{ marginTop: '0.75rem' }}>
            <button className="gradient-button" type="button" onClick={handleSavePolicy}>Salvar Política</button>
          </div>
        </fieldset>

        {message && (
          <p style={{ marginTop: '1rem', padding: '0.75rem', backgroundColor: '#f0f4f8', borderRadius: '0.5rem', color: '#2d3748' }}>{message}</p>
        )}
      </div>
    </div>
  );
};

export default Settings;