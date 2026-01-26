import React from 'react';
import logoPNG from '../logoCertoPNG.png';
import './Logo.css';

/**
 * Componente de Logo reutilizável
 * @param {number} size - Tamanho do logo em pixels (default: 60)
 * @param {boolean} animated - Se deve ter animação float (default: true)
 * @param {string} className - Classes CSS adicionais
 */
function Logo({ size = 60, animated = true, className = '' }) {
  return (
    <div 
      className={`logo-container ${animated ? 'logo-animated' : ''} ${className}`}
      style={{ width: size, height: size }}
    >
      <img 
        src={logoPNG} 
        alt="eSocial Logo" 
        className="logo-image"
        style={{ width: '100%', height: '100%', objectFit: 'contain' }}
      />
    </div>
  );
}

export default Logo;
