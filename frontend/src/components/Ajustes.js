/**
 * Ajustes.js - Central Settings Hub
 * Modern hub page for all system configuration options
 */

import React from 'react';
import { Link } from 'react-router-dom';
import './Ajustes.css';

const Ajustes = () => {
  const cards = [
    {
      id: 'settings',
      title: 'Configurações de Sistema',
      description: 'Gerencie as configurações gerais do sistema, preferências de ambiente e parâmetros globais.',
      icon: '⚙️',
      path: '/settings',
      features: ['Parâmetros', 'Ambiente', 'Preferências'],
      className: 'settings'
    },
    {
      id: 'admin',
      title: 'Administração de Usuários',
      description: 'Controle de acesso, gerenciamento de usuários, permissões e políticas de segurança.',
      icon: '👥',
      path: '/admin',
      features: ['Usuários', 'Permissões', 'RBAC'],
      className: 'admin'
    },
    {
      id: 'logs',
      title: 'Logs de Auditoria',
      description: 'Visualize registros de atividades, eventos do sistema e trilha de auditoria.',
      icon: '📋',
      path: '/logs',
      features: ['Eventos', 'Auditoria', 'Histórico'],
      className: 'logs'
    },
    {
      id: 'tabelas',
      title: 'Tabelas de Referência',
      description: 'Acesse e gerencie tabelas auxiliares, códigos de categoria e dados de referência.',
      icon: '📊',
      path: '/tabelas',
      features: ['CodCateg', 'Naturezas', 'Referências'],
      className: 'tabelas'
    }
  ];

  return (
    <div className="ajustes-container">
      {/* Header */}
      <header className="ajustes-header">
        <div className="ajustes-gear-container">
          <span className="ajustes-gear secondary left">⚙️</span>
          <span className="ajustes-gear main">⚙️</span>
          <span className="ajustes-gear secondary right">⚙️</span>
        </div>
        <h1 className="ajustes-title">Central de Ajustes</h1>
        <p className="ajustes-subtitle">
          Gerencie configurações, usuários, logs e tabelas do sistema
        </p>
      </header>

      {/* Cards Grid */}
      <div className="ajustes-grid">
        {cards.map((card) => (
          <Link
            key={card.id}
            to={card.path}
            className={`ajustes-card ${card.className}`}
          >
            <div className="ajustes-card-icon">
              {card.icon}
            </div>
            <h3 className="ajustes-card-title">{card.title}</h3>
            <p className="ajustes-card-description">{card.description}</p>
            <div className="ajustes-card-features">
              {card.features.map((feature, idx) => (
                <span key={idx} className="ajustes-feature-tag">
                  {feature}
                </span>
              ))}
            </div>
            <span className="ajustes-card-arrow">→</span>
          </Link>
        ))}
      </div>

      {/* Footer */}
      <footer className="ajustes-footer">
        <p className="ajustes-footer-text">
          <span className="ajustes-footer-icon">⚙️</span>
          Sistema eSocial S-2500/S-2501 - Painel de Ajustes
        </p>
      </footer>
    </div>
  );
};

export default Ajustes;
