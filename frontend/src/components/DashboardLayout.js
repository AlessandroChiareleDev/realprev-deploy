import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import './DashboardLayout.css';
import { decodeJwtRole, getRbacPolicy } from '../utils/rbac';

const DashboardLayout = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const [userInfo, setUserInfo] = useState({ username: null, role: null });

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    navigate('/login');
  };

  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().then(() => {
        setIsFullscreen(true);
      }).catch((err) => {
        alert(`Erro ao entrar em tela cheia: ${err.message}`);
      });
    } else {
      if (document.exitFullscreen) {
        document.exitFullscreen().then(() => {
          setIsFullscreen(false);
        });
      }
    }
  };

  // Listen for fullscreen changes
  useEffect(() => {
    const handleFullscreenChange = () => {
      setIsFullscreen(!!document.fullscreenElement);
    };

    document.addEventListener('fullscreenchange', handleFullscreenChange);
    return () => {
      document.removeEventListener('fullscreenchange', handleFullscreenChange);
    };
  }, []);

  const isActive = (path) => (location.pathname === path ? 'active' : '');

  useEffect(() => {
    const role = decodeJwtRole();
    const token = localStorage.getItem('access_token');
    if (token && role) {
      try {
        const parts = token.split('.');
        if (parts.length === 3) {
          const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
          const jsonPayload = decodeURIComponent(atob(base64).split('').map(function(c) {
            return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
          }).join(''));
          const payload = JSON.parse(jsonPayload);
          setUserInfo({ username: payload.sub, role: payload.role });
        }
      } catch (e) {
        // Silently fail
      }
    }
  }, []);

  return (
    <div className="dashboard-container">
      {/* Sidebar */}
      <aside className={`sidebar ${sidebarOpen ? 'open' : 'closed'}`}>
        <div className="sidebar-header">
          <h2 className="sidebar-title">S2501</h2>
          <button
            className="sidebar-toggle"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            title={sidebarOpen ? 'Collapse' : 'Expand'}
          >
            {sidebarOpen ? '◀' : '▶'}
          </button>
        </div>

        <nav className="sidebar-nav">
          <Link to="/companies" className={`nav-item ${isActive('/companies')}`}>
            <span className="nav-icon">🏢</span>
            <span className="nav-label">Empresas</span>
          </Link>
          <Link to="/employees" className={`nav-item ${isActive('/employees')}`}>
            <span className="nav-icon">👥</span>
            <span className="nav-label">Funcionários</span>
          </Link>
          <Link to="/wizard-s2500" className={`nav-item ${isActive('/wizard-s2500')}`}>
            <span className="nav-icon">⚖️</span>
            <span className="nav-label">S-2500</span>
          </Link>
          <Link to="/" className={`nav-item ${isActive('/')}`}>
            <span className="nav-icon">📋</span>
            <span className="nav-label">Formulário S2501</span>
          </Link>
          {(() => {
            try {
              const policy = getRbacPolicy();
              const canSettings = !policy || policy[userInfo.role]?.canSettings;
              const canAdmin = !policy || policy[userInfo.role]?.canAdmin;
              const canTabelas = !policy || policy[userInfo.role]?.canTabelas;
              return (
                <>
                  {canSettings && (
                    <Link to="/settings" className={`nav-item ${isActive('/settings')}`}>
                      <span className="nav-icon">⚙️</span>
                      <span className="nav-label">Configurações</span>
                    </Link>
                  )}
                  {canAdmin && (
                    <Link to="/admin" className={`nav-item ${isActive('/admin')}`}>
                      <span className="nav-icon">👥</span>
                      <span className="nav-label">Admin Usuários</span>
                    </Link>
                  )}
                  {canAdmin && (
                    <Link to="/logs" className={`nav-item ${isActive('/logs')}`}>
                      <span className="nav-icon">📊</span>
                      <span className="nav-label">Logs de Auditoria</span>
                    </Link>
                  )}
                  {canTabelas && (
                    <Link to="/tabelas" className={`nav-item ${isActive('/tabelas')}`}>
                      <span className="nav-icon">📑</span>
                      <span className="nav-label">Tabelas</span>
                    </Link>
                  )}
                </>
              );
            } catch {
              return userInfo.role === 'admin' ? (
                <>
                  <Link to="/settings" className={`nav-item ${isActive('/settings')}`}>
                    <span className="nav-icon">⚙️</span>
                    <span className="nav-label">Configurações</span>
                  </Link>
                  <Link to="/admin" className={`nav-item ${isActive('/admin')}`}>
                    <span className="nav-icon">👥</span>
                    <span className="nav-label">Admin Usuários</span>
                  </Link>
                  <Link to="/logs" className={`nav-item ${isActive('/logs')}`}>
                    <span className="nav-icon">📊</span>
                    <span className="nav-label">Logs de Auditoria</span>
                  </Link>
                  <Link to="/tabelas" className={`nav-item ${isActive('/tabelas')}`}>
                    <span className="nav-icon">📑</span>
                    <span className="nav-label">Tabelas</span>
                  </Link>
                </>
              ) : null;
            }
          })()}
        </nav>

        <div className="sidebar-footer">
          <button onClick={handleLogout} className="logout-btn">
            <span className="nav-icon">🚪</span>
            <span className="nav-label">Logout</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        <header className="dashboard-header">
          <div className="header-left">
            <button
              className="sidebar-toggle-mobile"
              onClick={() => setSidebarOpen(!sidebarOpen)}
              title="Toggle Sidebar"
            >
              ☰
            </button>
          </div>
          <div className="header-right">
            <button
              className="fullscreen-btn"
              onClick={toggleFullscreen}
              title={isFullscreen ? 'Sair da Tela Cheia' : 'Modo Tela Cheia'}
            >
              {isFullscreen ? '🗗' : '⛶'}
            </button>
            <div className="user-info" title={userInfo.role ? `Perfil: ${userInfo.role}` : ''}>
              <span className="user-icon">👤</span>
              <span className="user-text">{userInfo.username || 'Usuário'}</span>
              {userInfo.role && <span className="user-role">({userInfo.role})</span>}
            </div>
          </div>
        </header>

        <div className="content-wrapper">
          {children}
        </div>
      </main>
    </div>
  );
};

export default DashboardLayout;
