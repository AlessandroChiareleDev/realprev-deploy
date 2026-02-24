import React from 'react';
import { useWizard, STEPS } from './WizardContext';

/**
 * Navegação por Tabs do Wizard S-2500
 * Estilo pills/capsulas igual ao S-2501
 * Usa classes CSS do App.css (.tabs, .tab-btn, .tab-btn.active)
 * 
 * Indicadores de status:
 * - Tab ativa: gradiente roxo (classe .active)
 * - Tab completa: badge verde ✓
 * - Tab visitada incompleta: badge amarelo !
 * - Tab não visitada: sem badge
 */
export default function WizardStepper() {
  const { currentStep, goToStep, isStepComplete, isStepVisited } = useWizard();

  // Badge de status (pequeno indicador no canto da pill)
  const getBadge = (stepIndex) => {
    if (stepIndex === currentStep) return null;
    
    if (isStepComplete(stepIndex)) {
      return (
        <span style={{
          marginLeft: '6px',
          display: 'inline-flex',
          alignItems: 'center',
          justifyContent: 'center',
          width: '18px',
          height: '18px',
          borderRadius: '50%',
          backgroundColor: '#4caf50',
          color: '#fff',
          fontSize: '11px',
          fontWeight: 'bold',
          lineHeight: 1
        }}>✓</span>
      );
    }
    
    if (isStepVisited(stepIndex)) {
      return (
        <span style={{
          marginLeft: '6px',
          display: 'inline-flex',
          alignItems: 'center',
          justifyContent: 'center',
          width: '18px',
          height: '18px',
          borderRadius: '50%',
          backgroundColor: '#ff9800',
          color: '#fff',
          fontSize: '11px',
          fontWeight: 'bold',
          lineHeight: 1
        }}>!</span>
      );
    }
    
    return null;
  };

  return (
    <div className="tabs">
      {STEPS.map((step, index) => (
        <button
          key={step.id}
          type="button"
          className={`tab-btn${index === currentStep ? ' active' : ''}`}
          onClick={() => goToStep(index)}
          title={step.description}
        >
          {step.id}. {step.title}
          {getBadge(index)}
        </button>
      ))}
    </div>
  );
}
