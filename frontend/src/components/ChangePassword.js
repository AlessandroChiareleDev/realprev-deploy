import React, { useState } from 'react';
import './DashboardLayout.css';

const ChangePassword = ({ onPasswordChanged }) => {
  const [oldPassword, setOldPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [message, setMessage] = useState('');
  const token = localStorage.getItem('access_token');

  const handleChangePassword = async () => {
    setMessage('');
    
    if (!oldPassword || !newPassword || !confirmPassword) {
      setMessage('Todos os campos são obrigatórios.');
      return;
    }

    if (newPassword !== confirmPassword) {
      setMessage('As senhas não coincidem.');
      return;
    }

    if (oldPassword === newPassword) {
      setMessage('Nova senha não pode ser igual à atual.');
      return;
    }

    try {
      const resp = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/users/me/password`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : undefined,
        },
        body: JSON.stringify({ old_password: oldPassword, new_password: newPassword }),
      });
      
      if (!resp.ok) {
        const data = await resp.json();
        throw new Error(data.detail || 'Falha ao alterar senha.');
      }
      
      setMessage('Senha alterada com sucesso!');
      setOldPassword('');
      setNewPassword('');
      setConfirmPassword('');
      
      if (onPasswordChanged) {
        setTimeout(() => onPasswordChanged(), 1500);
      }
    } catch (e) {
      setMessage(`Erro: ${e.message}`);
    }
  };

  return (
    <div className="settings-container">
      <div className="card">
        <h2 className="card-title">Alterar Senha</h2>
        <p style={{ marginBottom: '1rem', color: '#666' }}>
          É necessário alterar sua senha antes de continuar.
        </p>

        <div className="form-row">
          <div className="form-item">
            <label>Senha Atual</label>
            <input
              type="password"
              value={oldPassword}
              onChange={(e) => setOldPassword(e.target.value)}
              className="input"
              placeholder="Digite sua senha atual"
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-item">
            <label>Nova Senha</label>
            <input
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="input"
              placeholder="Digite a nova senha"
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-item">
            <label>Confirmar Nova Senha</label>
            <input
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              className="input"
              placeholder="Confirme a nova senha"
            />
          </div>
        </div>

        <div className="button-group" style={{ marginTop: '1rem' }}>
          <button className="gradient-button" type="button" onClick={handleChangePassword}>
            Alterar Senha
          </button>
        </div>

        {message && (
          <p style={{ marginTop: '1rem', padding: '0.75rem', backgroundColor: '#f0f4f8', borderRadius: '0.5rem', color: message.includes('sucesso') ? '#22863a' : '#cb2431' }}>
            {message}
          </p>
        )}
      </div>
    </div>
  );
};

export default ChangePassword;
