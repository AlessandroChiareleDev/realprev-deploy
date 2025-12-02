import React, { useState, useEffect } from 'react';
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Link,
  Navigate,
  useNavigate
} from 'react-router-dom';

import './App.css';
import Login from './Login';
import Register from './Register';
import MainForm from './MainForm';

// A component to handle protected routes
const PrivateRoute = ({ children }) => {
  const token = localStorage.getItem('token');
  return token ? children : <Navigate to="/login" />;
};

const AuthNav = () => {
  const navigate = useNavigate();
  const token = localStorage.getItem('token');

  const handleLogout = () => {
    localStorage.removeItem('token');
    navigate('/login');
    window.location.reload();
  };

  return (
    <nav style={{ padding: '1rem', backgroundColor: 'rgba(0, 77, 64, 0.1)', display: 'flex', justifyContent: 'center', gap: '20px' }}>
      {!token ? (
        <>
          <Link to="/login" style={{ color: '#004d40', textDecoration: 'none', fontWeight: 'bold' }}>Login</Link>
          <Link to="/register" style={{ color: '#004d40', textDecoration: 'none', fontWeight: 'bold' }}>Register</Link>
        </>
      ) : (
        <button onClick={handleLogout} className="submit-button" style={{ padding: '10px 20px', fontSize: '1rem', margin: 0 }}>
          Logout
        </button>
      )}
    </nav>
  );
};

function App() {
  return (
    <Router>
      <div className="App">
        <AuthNav />
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route 
            path="/" 
            element={
              <PrivateRoute>
                <MainForm />
              </PrivateRoute>
            }
          />
          {/* Redirect any other path to the main page */}
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;