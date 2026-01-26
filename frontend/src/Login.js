import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import './Login.css';

function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const [messageType, setMessageType] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [changePasswordMessage, setChangePasswordMessage] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage('Autenticando...');
    setMessageType('info');
    setIsLoading(true);

    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);

    try {
      const response = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8001'}/token`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Credenciais inválidas!');
      }

      const data = await response.json();
      localStorage.setItem('access_token', data.access_token);
      localStorage.removeItem('force_password_change');
      setMessage('Login realizado com sucesso!');
      setMessageType('success');
      
      // Tentar ativar modo fullscreen
      try {
        if (document.documentElement.requestFullscreen) {
          await document.documentElement.requestFullscreen();
        } else if (document.documentElement.webkitRequestFullscreen) {
          await document.documentElement.webkitRequestFullscreen();
        } else if (document.documentElement.msRequestFullscreen) {
          await document.documentElement.msRequestFullscreen();
        }
      } catch (err) {
        console.log('Fullscreen não disponível ou bloqueado:', err);
      }
      
      setTimeout(() => navigate('/'), 500);

    } catch (error) {
      setMessage(error.message);
      setMessageType('error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    setChangePasswordMessage('');

    if (!username || !password) {
      setChangePasswordMessage('Por favor, preencha usuário e senha atual.');
      return;
    }

    if (!newPassword || !confirmPassword) {
      setChangePasswordMessage('Todos os campos são obrigatórios.');
      return;
    }

    if (newPassword !== confirmPassword) {
      setChangePasswordMessage('As senhas não coincidem.');
      return;
    }

    if (password === newPassword) {
      setChangePasswordMessage('Nova senha não pode ser igual à atual.');
      return;
    }

    try {
      const formData = new URLSearchParams();
      formData.append('username', username);
      formData.append('password', password);

      const loginResponse = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8001'}/token`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
      });

      if (!loginResponse.ok) {
        throw new Error('Credenciais inválidas!');
      }

      const loginData = await loginResponse.json();
      const token = loginData.access_token;

      const changeResponse = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8001'}/users/me/password`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ old_password: password, new_password: newPassword }),
      });

      if (!changeResponse.ok) {
        const data = await changeResponse.json();
        throw new Error(data.detail || 'Falha ao alterar senha.');
      }

      setChangePasswordMessage('Senha alterada com sucesso! Faça login com a nova senha.');
      setTimeout(() => {
        setShowChangePassword(false);
        setPassword('');
        setNewPassword('');
        setConfirmPassword('');
        setChangePasswordMessage('');
      }, 2000);

    } catch (error) {
      setChangePasswordMessage(`Erro: ${error.message}`);
    }
  };

  // Ícones SVG
  const UserIcon = () => (
    <svg className="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
      <circle cx="12" cy="7" r="4" />
    </svg>
  );

  const LockIcon = () => (
    <svg className="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
      <path d="M7 11V7a5 5 0 0 1 10 0v4" />
    </svg>
  );

  const LogoIcon = () => (
    <svg viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
    </svg>
  );

  return (
    <div className="login-page">
      {/* Floating Orbs Background */}
      <div className="login-orbs">
        <div className="orb orb-1"></div>
        <div className="orb orb-2"></div>
        <div className="orb orb-3"></div>
        <div className="orb orb-4"></div>
        <div className="orb orb-5"></div>
      </div>

      {/* Floating Particles */}
      <div className="login-particles">
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
      </div>

      {/* Login Card */}
      <div className="login-card">
        <div className="login-header">
          <div className="login-logo">
            <LogoIcon />
          </div>
          <h1 className="login-title">eSocial</h1>
          <p className="login-subtitle">Sistema de Eventos Trabalhistas</p>
        </div>

        <form className="login-form" onSubmit={handleSubmit}>
          <div className="input-group">
            <label htmlFor="username">Usuário</label>
            <div className="input-wrapper">
              <UserIcon />
              <input
                type="text"
                id="username"
                className="login-input"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Digite seu usuário"
                required
                autoComplete="username"
              />
            </div>
          </div>

          <div className="input-group">
            <label htmlFor="password">Senha</label>
            <div className="input-wrapper">
              <LockIcon />
              <input
                type="password"
                id="password"
                className="login-input"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Digite sua senha"
                required
                autoComplete="current-password"
              />
            </div>
          </div>

          <button 
            type="submit" 
            className="login-button"
            disabled={isLoading}
          >
            {isLoading ? 'Entrando...' : 'Entrar'}
          </button>
        </form>

        {message && (
          <div className={`login-message ${messageType}`}>
            {message}
          </div>
        )}

        <button 
          type="button" 
          className="change-password-link"
          onClick={() => setShowChangePassword(true)}
        >
          Esqueceu a senha? Alterar Senha
        </button>
      </div>

      {/* Modal de Alteração de Senha */}
      {showChangePassword && (
        <div className="modal-overlay">
          <div className="modal-card">
            <div className="modal-header">
              <h2 className="modal-title">🔐 Alterar Senha</h2>
            </div>

            <form className="login-form" onSubmit={handleChangePassword}>
              <div className="input-group">
                <label htmlFor="change-username">Usuário</label>
                <div className="input-wrapper">
                  <UserIcon />
                  <input
                    type="text"
                    id="change-username"
                    className="login-input"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    placeholder="Digite seu usuário"
                    required
                  />
                </div>
              </div>

              <div className="input-group">
                <label htmlFor="current-password">Senha Atual</label>
                <div className="input-wrapper">
                  <LockIcon />
                  <input
                    type="password"
                    id="current-password"
                    className="login-input"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Digite sua senha atual"
                    required
                  />
                </div>
              </div>

              <div className="input-group">
                <label htmlFor="new-password">Nova Senha</label>
                <div className="input-wrapper">
                  <LockIcon />
                  <input
                    type="password"
                    id="new-password"
                    className="login-input"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    placeholder="Digite a nova senha"
                    required
                  />
                </div>
              </div>

              <div className="input-group">
                <label htmlFor="confirm-password">Confirmar Nova Senha</label>
                <div className="input-wrapper">
                  <LockIcon />
                  <input
                    type="password"
                    id="confirm-password"
                    className="login-input"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    placeholder="Confirme a nova senha"
                    required
                  />
                </div>
              </div>

              {changePasswordMessage && (
                <div className={`login-message ${changePasswordMessage.includes('sucesso') ? 'success' : 'error'}`}>
                  {changePasswordMessage}
                </div>
              )}

              <div className="modal-buttons">
                <button type="submit" className="modal-button primary">
                  Alterar Senha
                </button>
                <button 
                  type="button" 
                  className="modal-button secondary"
                  onClick={() => {
                    setShowChangePassword(false);
                    setNewPassword('');
                    setConfirmPassword('');
                    setChangePasswordMessage('');
                  }}
                >
                  Cancelar
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Login;
