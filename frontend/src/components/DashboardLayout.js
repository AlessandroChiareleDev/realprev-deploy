import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import './DashboardLayout.css';
import { decodeJwtRole, getRbacPolicy } from '../utils/rbac';
import Logo from './Logo';
import WhatsNew from './WhatsNew';
import { useVersion } from '../contexts/VersionContext';

// Modern SVG Icons
const Icons = {
  companies: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 21h18"/>
      <path d="M5 21V7l8-4v18"/>
      <path d="M19 21V11l-6-4"/>
      <path d="M9 9v.01"/>
      <path d="M9 12v.01"/>
      <path d="M9 15v.01"/>
      <path d="M9 18v.01"/>
    </svg>
  ),
  employees: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>
      <circle cx="9" cy="7" r="4"/>
      <path d="M22 21v-2a4 4 0 0 0-3-3.87"/>
      <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
    </svg>
  ),
  s2500: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10"/>
      <path d="m16 12-4-4-4 4"/>
      <path d="M12 16V8"/>
    </svg>
  ),
  form: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
      <polyline points="14 2 14 8 20 8"/>
      <line x1="12" y1="18" x2="12" y2="12"/>
      <line x1="9" y1="15" x2="15" y2="15"/>
    </svg>
  ),
  settings: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="3"/>
      <path d="M12 1v6m0 6v10"/>
      <path d="m4.93 4.93 4.24 4.24m5.66 5.66 4.24 4.24"/>
      <path d="M1 12h6m6 0h10"/>
      <path d="m4.93 19.07 4.24-4.24m5.66-5.66 4.24-4.24"/>
    </svg>
  ),
  ajustes: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="3"/>
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
    </svg>
  ),
  admin: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
      <path d="m9 12 2 2 4-4"/>
    </svg>
  ),
  logs: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 20h9"/>
      <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>
    </svg>
  ),
  certificate: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
      <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
      <circle cx="12" cy="16" r="1"/>
    </svg>
  ),
  webservice: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10"/>
      <line x1="2" y1="12" x2="22" y2="12"/>
      <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
    </svg>
  ),
  logout: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
      <polyline points="16,17 21,12 16,7"/>
      <line x1="21" y1="12" x2="9" y2="12"/>
    </svg>
  ),
  user: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
      <circle cx="12" cy="7" r="4"/>
    </svg>
  ),
  fullscreen: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="15,3 21,3 21,9"/>
      <polyline points="9,21 3,21 3,15"/>
      <line x1="21" y1="3" x2="14" y2="10"/>
      <line x1="3" y1="21" x2="10" y2="14"/>
    </svg>
  ),
  exitFullscreen: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="4,14 10,14 10,20"/>
      <polyline points="20,10 14,10 14,4"/>
      <line x1="14" y1="10" x2="21" y2="3"/>
      <line x1="3" y1="21" x2="10" y2="14"/>
    </svg>
  ),
  menu: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <line x1="3" y1="12" x2="21" y2="12"/>
      <line x1="3" y1="6" x2="21" y2="6"/>
      <line x1="3" y1="18" x2="21" y2="18"/>
    </svg>
  ),
  chevronLeft: (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="15,18 9,12 15,6"/>
    </svg>
  ),
  chevronRight: (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="9,18 15,12 9,6"/>
    </svg>
  ),
  tabelas: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
      <line x1="3" y1="9" x2="21" y2="9"/>
      <line x1="3" y1="15" x2="21" y2="15"/>
      <line x1="9" y1="9" x2="9" y2="21"/>
      <line x1="15" y1="9" x2="15" y2="21"/>
    </svg>
  ),
  reports: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
      <polyline points="14,2 14,8 20,8"/>
      <line x1="16" y1="13" x2="8" y2="13"/>
      <line x1="16" y1="17" x2="8" y2="17"/>
      <polyline points="10,9 9,9 8,9"/>
    </svg>
  ),
  monitoring: (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="22,12 18,12 15,21 9,3 6,12 2,12"/>
    </svg>
  )
};

const DashboardLayout = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);  // Inicia com sidebar fechada para tela expandida no F5
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [whatsNewOpen, setWhatsNewOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const [userInfo, setUserInfo] = useState({ username: null, role: null });
  const { appVersion: APP_VERSION, hasUnseenUpdates } = useVersion();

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
      {/* Animated Background Particles */}
      <div className="bg-particles">
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
        <div className="particle"></div>
      </div>

      {/* Sidebar */}
      <aside className={`sidebar ${sidebarOpen ? 'open' : 'closed'}`}>
        <div className="sidebar-glow"></div>
        <div className="sidebar-header">
          <div className="logo-container">
            <Logo size={45} animated={true} className="sidebar-logo" />
            <h2 className="sidebar-title">
              <span className="title-realizando">REALIZANDO</span>
              <span className="title-prev">PREV</span>
            </h2>
          </div>
          <button
            className="sidebar-toggle"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            title={sidebarOpen ? 'Recolher' : 'Expandir'}
          >
            {sidebarOpen ? Icons.chevronLeft : Icons.chevronRight}
          </button>
        </div>

        <nav className="sidebar-nav">
          <div className="nav-section">
            <span className="nav-section-title">Principal</span>
          </div>
          <Link to="/companies" className={`nav-item ${isActive('/companies')}`} title="Cadastro de Empregadores">
            <span className="nav-icon">{Icons.companies}</span>
            <span className="nav-label">Empregadores</span>
            <span className="nav-indicator"></span>
          </Link>
          <Link to="/employees" className={`nav-item ${isActive('/employees')}`} title="Cadastro de Funcionários">
            <span className="nav-icon">{Icons.employees}</span>
            <span className="nav-label">Funcionários</span>
            <span className="nav-indicator"></span>
          </Link>
          
          <div className="nav-section">
            <span className="nav-section-title">eSocial</span>
          </div>
          <Link to="/s2500" className={`nav-item ${isActive('/s2500')}`} title="S-2500 - Processo Trabalhista">
            <span className="nav-icon">{Icons.s2500}</span>
            <span className="nav-label">S-2500</span>
            <span className="nav-indicator"></span>
          </Link>
          <Link to="/" className={`nav-item ${isActive('/')}`} title="S-2501 - Informações de Tributos Decorrentes de Processo Trabalhista">
            <span className="nav-icon">{Icons.form}</span>
            <span className="nav-label">S-2501</span>
            <span className="nav-indicator"></span>
          </Link>
          <Link to="/certificado" className={`nav-item ${isActive('/certificado')}`} title="Gerenciamento de Certificado Digital">
            <span className="nav-icon">{Icons.certificate}</span>
            <span className="nav-label">Certificado Digital</span>
            <span className="nav-indicator"></span>
          </Link>
          <Link to="/relatorios" className={`nav-item ${isActive('/relatorios')}`} title="Relatórios de Correção Monetária">
            <span className="nav-icon">{Icons.reports}</span>
            <span className="nav-label">Relatórios</span>
            <span className="nav-indicator"></span>
          </Link>
          <Link to="/monitoramento" className={`nav-item ${isActive('/monitoramento')}`} title="Monitoramento do Sistema">
            <span className="nav-icon">{Icons.monitoring}</span>
            <span className="nav-label">Monitoramento</span>
            <span className="nav-indicator"></span>
          </Link>
          
          {(() => {
            try {
              const policy = getRbacPolicy();
              const canSettings = !policy || policy[userInfo.role]?.canSettings;
              const canAdmin = !policy || policy[userInfo.role]?.canAdmin;
              const canTabelas = !policy || policy[userInfo.role]?.canTabelas;
              const showAjustes = canSettings || canAdmin || canTabelas;
              return (
                <>
                  {showAjustes && (
                    <div className="nav-section">
                      <span className="nav-section-title">Sistema</span>
                    </div>
                  )}
                  {canTabelas && (
                    <Link 
                      to="/tabelas" 
                      className={`nav-item ${isActive('/tabelas')}`} 
                      title="Gerenciamento de Tabelas CNAE e FPAS"
                      onClick={(e) => {
                        console.log('🔍 Clicou em Tabelas - Navegando para /tabelas');
                      }}
                    >
                      <span className="nav-icon">{Icons.tabelas}</span>
                      <span className="nav-label">Tabelas (CNAE/FPAS)</span>
                      <span className="nav-indicator"></span>
                    </Link>
                  )}
                  {showAjustes && (
                    <Link to="/ajustes" className={`nav-item ${isActive('/ajustes') || isActive('/settings') || isActive('/admin') || isActive('/logs')}`} title="Configurações, Administração e Sistema">
                      <span className="nav-icon">{Icons.ajustes}</span>
                      <span className="nav-label">Ajustes</span>
                      <span className="nav-indicator"></span>
                    </Link>
                  )}
                </>
              );
            } catch {
              return userInfo.role === 'admin' ? (
                <>
                  <div className="nav-section">
                    <span className="nav-section-title">Sistema</span>
                  </div>
                  <Link 
                    to="/tabelas" 
                    className={`nav-item ${isActive('/tabelas')}`} 
                    title="Gerenciamento de Tabelas CNAE e FPAS"
                    onClick={(e) => {
                      console.log('🔍 Clicou em Tabelas (fallback admin) - Navegando para /tabelas');
                    }}
                  >
                    <span className="nav-icon">{Icons.tabelas}</span>
                    <span className="nav-label">Tabelas (CNAE/FPAS)</span>
                    <span className="nav-indicator"></span>
                  </Link>
                  <Link to="/ajustes" className={`nav-item ${isActive('/ajustes') || isActive('/settings') || isActive('/admin') || isActive('/logs')}`} title="Configurações, Administração e Sistema">
                    <span className="nav-icon">{Icons.ajustes}</span>
                    <span className="nav-label">Ajustes</span>
                    <span className="nav-indicator"></span>
                  </Link>
                </>
              ) : null;
            }
          })()}
        </nav>

        <div className="sidebar-footer">
          <div className="version-badge-wrapper">
            <div 
              className="version-badge-container" 
              title={`Versão ${APP_VERSION} - Clique para ver novidades`}
              onClick={() => setWhatsNewOpen(!whatsNewOpen)}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') setWhatsNewOpen(!whatsNewOpen); }}
            >
              <div className="version-badge">
                <span className="version-badge-tag">v{APP_VERSION}</span>
                <span className="version-badge-label">eSocial</span>
                {hasUnseenUpdates() && <span className="version-badge-dot" />}
              </div>
            </div>
            <WhatsNew open={whatsNewOpen} onOpenChange={setWhatsNewOpen} />
          </div>
          <div className="user-profile">
            <div className="user-avatar">
              {Icons.user}
            </div>
            <div className="user-details">
              <span className="user-name">{userInfo.username || 'Usuário'}</span>
              {userInfo.role && <span className="user-role-badge">{userInfo.role}</span>}
            </div>
          </div>
          <button onClick={handleLogout} className="logout-btn">
            <span className="nav-icon">{Icons.logout}</span>
            <span className="nav-label">Sair</span>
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
              title="Menu"
            >
              {Icons.menu}
            </button>
            <div className="breadcrumb">
              <span className="breadcrumb-home">Dashboard</span>
              <span className="breadcrumb-separator">/</span>
              <span className="breadcrumb-current">
                {location.pathname === '/' ? 'Formulário S2501' : 
                 location.pathname === '/companies' ? 'Empregadores' :
                 location.pathname === '/certificado' ? 'Certificado Digital' :
                 location.pathname === '/relatorios' ? 'Relatórios' :
                 location.pathname === '/monitoramento' ? 'Monitoramento' :
                 location.pathname === '/tabelas' ? 'Tabelas (CNAE/FPAS)' :
                 location.pathname === '/logs' ? 'Logs' :
                 location.pathname === '/ajustes' ? 'Ajustes' : 'Página'}
              </span>
            </div>
          </div>
          <div className="header-right">
            <button
              className="header-btn fullscreen-btn"
              onClick={toggleFullscreen}
              title={isFullscreen ? 'Sair da Tela Cheia' : 'Modo Tela Cheia'}
            >
              {isFullscreen ? Icons.exitFullscreen : Icons.fullscreen}
            </button>
            <div className="header-user" title={userInfo.role ? `Perfil: ${userInfo.role}` : ''}>
              <div className="header-user-avatar">
                {Icons.user}
              </div>
              <span className="header-user-name">{userInfo.username || 'Usuário'}</span>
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
