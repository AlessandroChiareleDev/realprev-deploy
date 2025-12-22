import React, { useState, useEffect } from 'react';
import './DashboardLayout.css';

const Settings = () => {
  const [cpf, setCpf] = useState('');
  const [indRetif, setIndRetif] = useState(null);
  const [message, setMessage] = useState('');
  
  // Carregar CPF do localStorage quando o componente é montado
  useEffect(() => {
    const lastCpf = localStorage.getItem('last_worker_cpf');
    if (lastCpf) {
      setCpf(lastCpf);
    }
    
    // Listener para mudanças no localStorage (quando salvar em outra aba/componente)
    const handleStorageChange = (e) => {
      if (e.key === 'last_worker_cpf' && e.newValue) {
        setCpf(e.newValue);
      }
    };
    
    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, []);
  
  const [rbacStrict, setRbacStrict] = useState(() => {
    try {
      const v = localStorage.getItem('rbac_strict');
      return v === null ? true : JSON.parse(v);
    } catch {
      return true;
    }
  });
  const defaultPolicy = {
    admin: { canSave: true, canEdit: true, canConsult: true, canDelete: true, canCalculate: true, canSettings: true, canAdmin: true },
    operador: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false },
    consulta: { canSave: false, canEdit: false, canConsult: true, canDelete: false, canCalculate: false, canSettings: false, canAdmin: false },
    user: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false },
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

  const cleanCpf = (value) => (value || '').replace(/\D/g, '');

  const handleLoad = async () => {
    setMessage('');
    const cleaned = cleanCpf(cpf);
    if (!cleaned) {
      setMessage('Informe um CPF válido.');
      return;
    }
    try {
      const resp = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/evtcontproc/${cleaned}`, {
        headers: {
          'Authorization': token ? `Bearer ${token}` : undefined,
        },
      });
      if (!resp.ok) throw new Error('Falha ao consultar o evento.');
      const data = await resp.json();
      const current = data?.evtContProc?.ideEvento?.indRetif ?? null;
      setIndRetif(current);
      setMessage(current != null ? `Valor atual: ${current}` : 'Nenhum valor definido.');
    } catch (e) {
      setMessage(e.message);
    }
  };

  const handleSave = async () => {
    setMessage('');
    const cleaned = cleanCpf(cpf);
    if (!cleaned) {
      setMessage('Informe um CPF válido.');
      return;
    }
    if (indRetif == null) {
      setMessage('Selecione Original (1) ou Retificação (2).');
      return;
    }
    try {
      const resp = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/ideevento/${cleaned}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : undefined,
        },
        body: JSON.stringify({ indRetif: Number(indRetif) }),
      });
      if (!resp.ok) throw new Error('Falha ao salvar IndRetif.');
      setMessage('IndRetif atualizado com sucesso.');
    } catch (e) {
      setMessage(e.message);
    }
  };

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
        <h2 className="card-title">Identificação do Evento</h2>
        <div className="form-row">
          <div className="form-group">
            <label>CPF do Trabalhador</label>
            <input value={cpf} onChange={(e) => setCpf(e.target.value)} placeholder="Digite o CPF" />
          </div>
        </div>

        <fieldset className="fieldset">
          <legend>IndRetif</legend>
          <div className="radio-group">
            <label>
              <input
                type="radio"
                name="indRetif"
                value={1}
                checked={indRetif === 1}
                onChange={() => setIndRetif(1)}
              />
              Original (1)
            </label>
            <label style={{ marginLeft: '1rem' }}>
              <input
                type="radio"
                name="indRetif"
                value={2}
                checked={indRetif === 2}
                onChange={() => setIndRetif(2)}
              />
              Retificação (2)
            </label>
          </div>
        </fieldset>

        <div className="button-group" style={{ marginTop: '1rem' }}>
          <button className="gradient-button" type="button" onClick={handleLoad}>🔍 Consultar</button>
          <button className="gradient-button" type="button" onClick={handleSave}>💾 Salvar</button>
        </div>

        <fieldset className="fieldset" style={{ marginTop: '1rem' }}>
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