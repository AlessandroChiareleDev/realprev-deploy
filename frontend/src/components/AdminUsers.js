import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './AdminUsers.css';

const roles = [
  { value: 'admin', label: 'Administrador', icon: '👑' },
  { value: 'operador', label: 'Operador', icon: '⚙️' },
  { value: 'consulta', label: 'Consulta', icon: '👁️' },
  { value: 'user', label: 'Usuário', icon: '👤' }
];

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export default function AdminUsers() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('user');
  const [toast, setToast] = useState({ show: false, message: '', type: 'info' });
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

  // Auto-hide toast
  useEffect(() => {
    if (toast.show) {
      const timer = setTimeout(() => {
        setToast({ ...toast, show: false });
      }, 4000);
      return () => clearTimeout(timer);
    }
  }, [toast.show]);

  const showToast = (message, type = 'info') => {
    setToast({ show: true, message, type });
  };

  const loadUsers = async () => {
    if (!token) return;
    try {
      const resp = await axios.get(`${API_URL}/users/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUsers(resp.data);
    } catch (err) {
      console.error('Erro ao carregar usuários:', err);
      showToast('Erro ao carregar usuários', 'error');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!token) {
      showToast('Token ausente. Faça login novamente.', 'error');
      return;
    }
    if (!username || !password || !role) {
      showToast('Preencha todos os campos.', 'error');
      return;
    }
    setLoading(true);
    try {
      const resp = await axios.post(
        `${API_URL}/users`,
        { username, password, role },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      showToast(`✅ Usuário '${resp.data.username}' criado com sucesso!`, 'success');
      setUsername('');
      setPassword('');
      setRole('user');
      loadUsers();
    } catch (err) {
      const detail = err?.response?.data?.detail || err.message;
      showToast(`Falha ao criar usuário: ${detail}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (user) => {
    if (user.role === 'admin') {
      showToast('Usuários administradores não podem ser alterados.', 'error');
      return;
    }
    setEditingUser(user);
    setEditUsername(user.username);
    setEditRole(user.role);
    setEditPassword('');
  };

  const handleUpdateUser = async () => {
    if (!editingUser) return;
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
      showToast(`✅ Usuário '${editUsername}' atualizado com sucesso!`, 'success');
      closeModal();
      loadUsers();
    } catch (err) {
      const detail = err?.response?.data?.detail || err.message;
      showToast(`Falha ao atualizar usuário: ${detail}`, 'error');
    }
  };

  const handleDeleteUser = async (userId, username, userRole) => {
    if (userRole === 'admin') {
      showToast('Usuários administradores não podem ser excluídos.', 'error');
      return;
    }
    if (!window.confirm(`Tem certeza que deseja excluir o usuário '${username}'?`)) {
      return;
    }
    try {
      await axios.delete(`${API_URL}/users/${userId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      showToast(`✅ Usuário '${username}' excluído com sucesso!`, 'success');
      loadUsers();
    } catch (err) {
      const detail = err?.response?.data?.detail || err.message;
      showToast(`Falha ao excluir usuário: ${detail}`, 'error');
    }
  };

  const closeModal = () => {
    setEditingUser(null);
    setEditUsername('');
    setEditRole('');
    setEditPassword('');
  };

  const getRoleInfo = (roleValue) => {
    return roles.find(r => r.value === roleValue) || { label: roleValue, icon: '👤' };
  };

  return (
    <div className="admin-users-page">
      {/* Header */}
      <div className="admin-header">
        <div className="admin-header-content">
          <div className="admin-icon">👥</div>
          <div>
            <h1 className="admin-title">Administração de Usuários</h1>
            <p className="admin-subtitle">Gerencie os usuários do sistema e suas permissões</p>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="admin-content">
        {/* Form Card - Criar Usuário */}
        <div className="admin-card">
          <h2 className="admin-card-title">
            <span className="admin-card-title-icon">➕</span>
            Cadastrar Novo Usuário
          </h2>
          
          <form onSubmit={handleSubmit}>
            <div className="admin-form-row">
              <div className="admin-form-group">
                <label>👤 Nome de Usuário</label>
                <input 
                  type="text"
                  value={username} 
                  onChange={(e) => setUsername(e.target.value)} 
                  placeholder="Digite o username"
                />
              </div>
              <div className="admin-form-group">
                <label>🔒 Senha</label>
                <input 
                  type="password" 
                  value={password} 
                  onChange={(e) => setPassword(e.target.value)} 
                  placeholder="Digite a senha"
                />
              </div>
              <div className="admin-form-group">
                <label>🎭 Papel (Role)</label>
                <select value={role} onChange={(e) => setRole(e.target.value)}>
                  {roles.map(r => (
                    <option key={r.value} value={r.value}>{r.icon} {r.label}</option>
                  ))}
                </select>
              </div>
            </div>
            <button 
              type="submit" 
              className="admin-btn admin-btn-primary" 
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="admin-pulse">⏳</span> Criando...
                </>
              ) : (
                <>✨ Criar Usuário</>
              )}
            </button>
          </form>
        </div>

        {/* Table Card - Lista de Usuários */}
        <div className="admin-card">
          <h2 className="admin-card-title">
            <span className="admin-card-title-icon">📋</span>
            Usuários Cadastrados
            <span style={{ 
              marginLeft: 'auto', 
              fontSize: '0.9rem', 
              fontWeight: '500',
              color: '#64748b'
            }}>
              {users.length} usuário{users.length !== 1 ? 's' : ''}
            </span>
          </h2>

          {users.length === 0 ? (
            <div className="admin-empty-state">
              <div className="admin-empty-state-icon">👥</div>
              <p className="admin-empty-state-text">Nenhum usuário cadastrado</p>
            </div>
          ) : (
            <div className="admin-table-container">
              <table className="admin-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Usuário</th>
                    <th>Papel</th>
                    <th>Ações</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map(user => {
                    const roleInfo = getRoleInfo(user.role);
                    return (
                      <tr key={user.id}>
                        <td>
                          <span className="admin-id-badge">{user.id}</span>
                        </td>
                        <td>
                          {user.username}
                        </td>
                        <td>
                          <span className={`admin-role-badge ${user.role}`}>
                            {roleInfo.icon} {roleInfo.label}
                          </span>
                        </td>
                        <td>
                          {user.role === 'admin' ? (
                            <span className="admin-protected-badge">
                              🔒 Protegido
                            </span>
                          ) : (
                            <div className="admin-actions">
                              <button
                                className="admin-btn-icon"
                                onClick={() => handleEdit(user)}
                                title="Editar usuário"
                              >
                                ✏️
                              </button>
                              <button
                                className="admin-btn-icon danger"
                                onClick={() => handleDeleteUser(user.id, user.username, user.role)}
                                title="Excluir usuário"
                              >
                                🗑️
                              </button>
                            </div>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Modal - Editar Usuário */}
      {editingUser && (
        <div className="admin-modal-overlay" onClick={closeModal}>
          <div className="admin-modal" onClick={e => e.stopPropagation()}>
            <div className="admin-modal-header">
              <div className="admin-modal-icon">✏️</div>
              <h3 className="admin-modal-title">Editar Usuário</h3>
            </div>
            
            <div className="admin-modal-body">
              <div className="admin-form-group">
                <label>👤 Nome de Usuário</label>
                <input
                  type="text"
                  value={editUsername}
                  onChange={(e) => setEditUsername(e.target.value)}
                  placeholder="Novo username"
                />
              </div>
              <div className="admin-form-group">
                <label>🎭 Papel (Role)</label>
                <select value={editRole} onChange={(e) => setEditRole(e.target.value)}>
                  {roles.map(r => (
                    <option key={r.value} value={r.value}>{r.icon} {r.label}</option>
                  ))}
                </select>
              </div>
              <div className="admin-form-group">
                <label>🔒 Nova Senha (opcional)</label>
                <input
                  type="password"
                  value={editPassword}
                  onChange={(e) => setEditPassword(e.target.value)}
                  placeholder="Deixe em branco para manter a atual"
                />
              </div>
            </div>

            <div className="admin-modal-footer">
              <button
                className="admin-btn admin-btn-primary"
                onClick={handleUpdateUser}
              >
                💾 Salvar Alterações
              </button>
              <button
                className="admin-btn admin-btn-secondary"
                onClick={closeModal}
              >
                ❌ Cancelar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Toast Notification */}
      {toast.show && (
        <div className={`admin-toast ${toast.type}`}>
          <span className="admin-toast-icon">
            {toast.type === 'success' && '✅'}
            {toast.type === 'error' && '❌'}
            {toast.type === 'info' && 'ℹ️'}
          </span>
          <span>{toast.message}</span>
          <button 
            className="admin-toast-close"
            onClick={() => setToast({ ...toast, show: false })}
          >
            ✕
          </button>
        </div>
      )}
    </div>
  );
}
