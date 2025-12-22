import React, { useState, useEffect } from 'react';
import axios from 'axios';

const roles = [
  { value: 'admin', label: 'Administrador' },
  { value: 'operador', label: 'Operador' },
  { value: 'consulta', label: 'Consulta' },
  { value: 'user', label: 'Usuário' }
];

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

export default function AdminUsers() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('user');
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [users, setUsers] = useState([]);
  const [editingUser, setEditingUser] = useState(null);
  const [editUsername, setEditUsername] = useState('');
  const [editRole, setEditRole] = useState('');
  const [editPassword, setEditPassword] = useState('');

  const token = localStorage.getItem('access_token');

  useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    if (!token) return;
    try {
      const resp = await axios.get(`${API_URL}/users/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUsers(resp.data);
    } catch (err) {
      console.error('Erro ao carregar usuários:', err);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage('');
    if (!token) {
      setMessage('Token ausente. Faça login novamente.');
      return;
    }
    if (!username || !password || !role) {
      setMessage('Preencha todos os campos.');
      return;
    }
    setLoading(true);
    try {
      const resp = await axios.post(
        `${API_URL}/users`,
        { username, password, role },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setMessage(`Usuário '${resp.data.username}' criado com papel '${resp.data.role}'.`);
      setUsername('');
      setPassword('');
      setRole('user');
      loadUsers();
    } catch (err) {
      const detail = err?.response?.data?.detail || err.message;
      setMessage(`Falha ao criar usuário: ${detail}`);
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (user) => {
    if (user.role === 'admin') {
      setMessage('Usuários administradores não podem ser alterados.');
      return;
    }
    setEditingUser(user);
    setEditUsername(user.username);
    setEditRole(user.role);
    setEditPassword('');
  };

  const handleUpdateUser = async () => {
    if (!editingUser) return;
    setMessage('');
    try {
      const updateData = {
        username: editUsername !== editingUser.username ? editUsername : undefined,
        role: editRole !== editingUser.role ? editRole : undefined,
        password: editPassword || undefined
      };
      
      await axios.put(
        `${API_URL}/users/${editingUser.id}`,
        updateData,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setMessage(`Usuário '${editUsername}' atualizado com sucesso.`);
      setEditingUser(null);
      setEditUsername('');
      setEditRole('');
      setEditPassword('');
      loadUsers();
    } catch (err) {
      const detail = err?.response?.data?.detail || err.message;
      setMessage(`Falha ao atualizar usuário: ${detail}`);
    }
  };

  const handleDeleteUser = async (userId, username, userRole) => {
    if (userRole === 'admin') {
      setMessage('Usuários administradores não podem ser excluídos.');
      return;
    }
    if (!window.confirm(`Tem certeza que deseja excluir o usuário '${username}'?`)) {
      return;
    }
    setMessage('');
    try {
      await axios.delete(`${API_URL}/users/${userId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setMessage(`Usuário '${username}' excluído com sucesso.`);
      loadUsers();
    } catch (err) {
      const detail = err?.response?.data?.detail || err.message;
      setMessage(`Falha ao excluir usuário: ${detail}`);
    }
  };

  return (
    <div className="form-container">
      <h2 className="form-title">Administração de Usuários</h2>
      
      <form onSubmit={handleSubmit}>
        <fieldset>
          <legend>Cadastro de Usuário</legend>
          <div className="form-row">
            <div className="form-group">
              <label>Username</label>
              <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="login" />
            </div>
            <div className="form-group">
              <label>Senha</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="senha" />
            </div>
            <div className="form-group">
              <label>Papel (role)</label>
              <select value={role} onChange={(e) => setRole(e.target.value)}>
                {roles.map(r => (
                  <option key={r.value} value={r.value}>{r.label}</option>
                ))}
              </select>
            </div>
          </div>
          <div className="button-group">
            <button type="submit" className="gradient-button" disabled={loading}>
              {loading ? 'Criando...' : 'Criar Usuário'}
            </button>
          </div>
        </fieldset>
      </form>

      <fieldset style={{ marginTop: '20px' }}>
        <legend>Usuários Cadastrados</legend>
        <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '10px' }}>
          <thead>
            <tr style={{ backgroundColor: '#f0f4f8', borderBottom: '2px solid #667eea' }}>
              <th style={{ padding: '10px', textAlign: 'left' }}>ID</th>
              <th style={{ padding: '10px', textAlign: 'left' }}>Usuário</th>
              <th style={{ padding: '10px', textAlign: 'left' }}>Papel</th>
              <th style={{ padding: '10px', textAlign: 'center' }}>Ações</th>
            </tr>
          </thead>
          <tbody>
            {users.map(user => (
              <tr key={user.id} style={{ borderBottom: '1px solid #e0e0e0' }}>
                <td style={{ padding: '10px' }}>{user.id}</td>
                <td style={{ padding: '10px' }}>{user.username}</td>
                <td style={{ padding: '10px' }}>
                  {roles.find(r => r.value === user.role)?.label || user.role}
                </td>
                <td style={{ padding: '10px', textAlign: 'center' }}>
                  {user.role === 'admin' ? (
                    <span style={{ color: '#999', fontSize: '12px' }}>🔒 Protegido</span>
                  ) : (
                    <>
                      <button
                        className="gradient-button"
                        style={{ marginRight: '5px', padding: '5px 10px', fontSize: '12px' }}
                        onClick={() => handleEdit(user)}
                      >
                        Editar
                      </button>
                      <button
                        className="gradient-button delete-button"
                        style={{ padding: '5px 10px', fontSize: '12px' }}
                        onClick={() => handleDeleteUser(user.id, user.username, user.role)}
                      >
                        Excluir
                      </button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </fieldset>

      {editingUser && (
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
            <h3 style={{ marginTop: 0, marginBottom: '20px' }}>Editar Usuário</h3>
            <div className="form-group">
              <label>Username</label>
              <input
                value={editUsername}
                onChange={(e) => setEditUsername(e.target.value)}
                placeholder="Novo username"
              />
            </div>
            <div className="form-group">
              <label>Papel (role)</label>
              <select value={editRole} onChange={(e) => setEditRole(e.target.value)}>
                {roles.map(r => (
                  <option key={r.value} value={r.value}>{r.label}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>Nova Senha (opcional)</label>
              <input
                type="password"
                value={editPassword}
                onChange={(e) => setEditPassword(e.target.value)}
                placeholder="Deixe em branco para manter a atual"
              />
            </div>
            <div style={{ display: 'flex', gap: '10px', marginTop: '20px' }}>
              <button
                className="gradient-button"
                style={{ flex: 1 }}
                onClick={handleUpdateUser}
              >
                Salvar
              </button>
              <button
                className="gradient-button"
                style={{ flex: 1, background: 'linear-gradient(135deg, #6c757d 0%, #495057 100%)', boxShadow: '0 4px 15px rgba(108, 117, 125, 0.4)' }}
                onClick={() => {
                  setEditingUser(null);
                  setEditUsername('');
                  setEditRole('');
                  setEditPassword('');
                }}
              >
                Cancelar
              </button>
            </div>
          </div>
        </div>
      )}

      {message && (
        <p style={{
          marginTop: '20px',
          padding: '10px',
          backgroundColor: '#f0f4f8',
          borderRadius: '8px',
          color: message.includes('sucesso') ? '#22863a' : '#cb2431'
        }}>
          {message}
        </p>
      )}
    </div>
  );
}
