import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [changePasswordMessage, setChangePasswordMessage] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage('Logging in...');

    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);

    try {
      const response = await fetch(`${process.env.REACT_APP_API_URL || 'http://127.0.0.1:8001'}/token`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Login failed!');
      }

      const data = await response.json();
      localStorage.setItem('access_token', data.access_token);
      if (data.force_password_change) {
        localStorage.setItem('force_password_change', 'true');
      } else {
        localStorage.removeItem('force_password_change');
      }
      setMessage('Login successful!');
      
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
      
      navigate('/'); // Redirect to the main form page

    } catch (error) {
      setMessage(error.message);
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
      // Primeiro, faz login para obter o token
      const formData = new URLSearchParams();
      formData.append('username', username);
      formData.append('password', password);

      const loginResponse = await fetch(`${process.env.REACT_APP_API_URL || 'http://127.0.0.1:8001'}/token`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
      });

      if (!loginResponse.ok) {
        throw new Error('Credenciais inválidas!');
      }

      const loginData = await loginResponse.json();
      const token = loginData.access_token;

      // Agora altera a senha
      const changeResponse = await fetch(`${process.env.REACT_APP_API_URL || 'http://127.0.0.1:8001'}/users/me/password`, {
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

  return (
    <div className="form-container login-container">
      <h2>Login</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="username">Username</label>
          <input
            type="text"
            id="username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />
        </div>
        <div className="form-group">
          <label htmlFor="password">Password</label>
          <input
            type="password"
            id="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>
        <button type="submit" className="submit-button">Login</button>
      </form>
      <button 
        type="button" 
        onClick={() => setShowChangePassword(true)}
        style={{ 
          marginTop: '10px', 
          background: 'transparent', 
          border: 'none', 
          color: '#667eea', 
          textDecoration: 'underline', 
          cursor: 'pointer',
          fontSize: '14px'
        }}
      >
        Alterar Senha
      </button>
      {message && <p style={{ marginTop: '20px', fontWeight: 'bold' }}>{message}</p>}

      {showChangePassword && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0, 0, 0, 0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            backgroundColor: 'white',
            padding: '30px',
            borderRadius: '12px',
            boxShadow: '0 4px 20px rgba(0, 0, 0, 0.15)',
            maxWidth: '500px',
            width: '90%'
          }}>
            <h3 style={{ marginTop: 0, marginBottom: '20px' }}>Alterar Senha</h3>
            <form onSubmit={handleChangePassword}>
              <div className="form-group">
                <label htmlFor="change-username">Usuário</label>
                <input
                  type="text"
                  id="change-username"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  required
                  placeholder="Digite seu usuário"
                />
              </div>
              <div className="form-group">
                <label htmlFor="current-password">Senha Atual</label>
                <input
                  type="password"
                  id="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  placeholder="Digite sua senha atual"
                />
              </div>
              <div className="form-group">
                <label htmlFor="new-password">Nova Senha</label>
                <input
                  type="password"
                  id="new-password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  required
                  placeholder="Digite a nova senha"
                />
              </div>
              <div className="form-group">
                <label htmlFor="confirm-password">Confirmar Nova Senha</label>
                <input
                  type="password"
                  id="confirm-password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                  placeholder="Confirme a nova senha"
                />
              </div>
              {changePasswordMessage && (
                <p style={{ 
                  marginTop: '15px', 
                  padding: '10px', 
                  backgroundColor: '#f0f4f8', 
                  borderRadius: '8px', 
                  color: changePasswordMessage.includes('sucesso') ? '#22863a' : '#cb2431',
                  fontSize: '14px'
                }}>
                  {changePasswordMessage}
                </p>
              )}
              <div style={{ display: 'flex', gap: '10px', marginTop: '20px' }}>
                <button type="submit" className="gradient-button" style={{ flex: 1 }}>
                  Alterar Senha
                </button>
                <button 
                  type="button" 
                  onClick={() => {
                    setShowChangePassword(false);
                    setNewPassword('');
                    setConfirmPassword('');
                    setChangePasswordMessage('');
                  }}
                  className="gradient-button"
                  style={{ flex: 1, background: 'linear-gradient(135deg, #6c757d 0%, #495057 100%)', boxShadow: '0 4px 15px rgba(108, 117, 125, 0.4)' }}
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
