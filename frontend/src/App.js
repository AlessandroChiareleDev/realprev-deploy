import React from 'react';
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate
} from 'react-router-dom';

import './App.css';
import Login from './Login';
import Register from './Register';
import MainForm from './MainForm';
import DashboardLayout from './components/DashboardLayout';
import Settings from './components/Settings';
import AdminUsers from './components/AdminUsers';
import ChangePassword from './components/ChangePassword';
import AuditLogs from './components/AuditLogs';
import Tabelas from './components/Tabelas';
import Companies from './components/Companies';
import Employees from './components/Employees';
import WizardS2500 from './components/wizard/WizardS2500';
import S2501Container from './components/S2501Container';
import CertificadoManager from './components/CertificadoManager';
import Ajustes from './components/Ajustes';
import CorrecaoMonetariaReport from './pages/Relatorios/CorrecaoMonetariaReport';
import MonitoringDashboard from './pages/Monitoring/MonitoringDashboard';
import { VersionProvider } from './contexts/VersionContext';

// ReposWebService usado apenas como aba integrada nos formulários S-2500 e S-2501

// A component to handle protected routes
const PrivateRoute = ({ children }) => {
  const token = localStorage.getItem('access_token');
  if (!token) return <Navigate to="/login" />;
  
  return children;
};

// Decode JWT to extract role
const decodeJwtRole = () => {
  try {
    const token = localStorage.getItem('access_token');
    if (!token) return null;
    const parts = token.split('.');
    if (parts.length !== 3) return null;
    const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(atob(base64).split('').map(function(c) {
      return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
    }).join(''));
    const payload = JSON.parse(jsonPayload);
    return payload.role || null;
  } catch {
    return null;
  }
};

// Route guard based on RBAC policy
const PolicyRoute = ({ permissionKey, children }) => {
  const token = localStorage.getItem('access_token');
  if (!token) return <Navigate to="/login" />;

  const role = decodeJwtRole() || 'user';
  const rbacStrict = (() => {
    try {
      const v = localStorage.getItem('rbac_strict');
      return v === null ? true : JSON.parse(v);
    } catch {
      return true;
    }
  })();

  const defaultPolicy = {
    admin: { canSave: true, canEdit: true, canConsult: true, canDelete: true, canCalculate: true, canSettings: true, canAdmin: true, canTabelas: true },
    operador: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false, canTabelas: false },
    consulta: { canSave: false, canEdit: false, canConsult: true, canDelete: false, canCalculate: false, canSettings: false, canAdmin: false, canTabelas: false },
    user: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false, canTabelas: false },
  };
  const storedPolicy = (() => {
    try {
      const v = localStorage.getItem('rbac_policy');
      return v ? JSON.parse(v) : null;
    } catch {
      return null;
    }
  })();
  const policy = storedPolicy || defaultPolicy;
  const basePerms = policy[role] || policy.user;

  // In non-strict mode, allow routes by default
  const allowed = rbacStrict ? !!basePerms?.[permissionKey] : true;

  return allowed ? children : <Navigate to="/" />;
};

function App() {
  return (
    <VersionProvider>
    <Router>
      <div className="App">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route 
            path="/" 
            element={
              <PrivateRoute>
                <DashboardLayout>
                  <MainForm />
                </DashboardLayout>
              </PrivateRoute>
            }
          />
          <Route 
            path="/ajustes" 
            element={
              <PrivateRoute>
                <DashboardLayout>
                  <Ajustes />
                </DashboardLayout>
              </PrivateRoute>
            }
          />
          <Route 
            path="/settings" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canSettings">
                  <DashboardLayout>
                    <Settings />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/admin" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canAdmin">
                  <DashboardLayout>
                    <AdminUsers />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/logs" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canAdmin">
                  <DashboardLayout>
                    <AuditLogs />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/tabelas" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canTabelas">
                  <DashboardLayout>
                    <Tabelas />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/change-password" 
            element={
              <PrivateRoute>
                <DashboardLayout>
                  <ChangePassword 
                    onPasswordChanged={() => {
                      localStorage.removeItem('force_password_change');
                      window.location.href = '/';
                    }}
                  />
                </DashboardLayout>
              </PrivateRoute>
            }
          />
          <Route 
            path="/companies" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <Companies />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/employees" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <Employees />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/employees/company/:companyId" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <Employees />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/s2500" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <WizardS2500 />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/s2500/company/:companyId/employee/:employeeId" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <WizardS2500 />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/s2500/company/:companyId/employee/:employeeId/draft/:draftId" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <WizardS2500 />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/s2501/company/:companyId/employee/:employeeId" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <S2501Container />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/s2501/company/:companyId/employee/:employeeId/from-s2500/:draftId" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canEdit">
                  <DashboardLayout>
                    <S2501Container />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/certificado" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canSettings">
                  <DashboardLayout>
                    <CertificadoManager />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/relatorios" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canConsult">
                  <DashboardLayout>
                    <CorrecaoMonetariaReport />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          <Route 
            path="/monitoramento" 
            element={
              <PrivateRoute>
                <PolicyRoute permissionKey="canAdmin">
                  <DashboardLayout>
                    <MonitoringDashboard />
                  </DashboardLayout>
                </PolicyRoute>
              </PrivateRoute>
            }
          />
          {/* Redirect any other path to the main page */}
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </div>
    </Router>
    </VersionProvider>
  );
}

export default App;