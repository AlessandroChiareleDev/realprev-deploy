import React from 'react';
import { useWizard, STEPS } from './WizardContext';

/**
 * Stepper visual do Wizard S-2500
 * - Azul: Step atual (onde você está agora)
 * - Verde: Step completo (passou e preencheu tudo)
 * - Amarelo: Step visitado mas incompleto (passou mas não preencheu tudo)
 * - Cinza: Step não visitado ainda
 */
export default function WizardStepper() {
  const { currentStep, goToStep, isStepComplete, isStepVisited } = useWizard();

  const styles = {
    container: {
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'flex-start',
      padding: '20px 0',
      marginBottom: '30px',
      overflowX: 'auto'
    },
    step: {
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      flex: 1,
      minWidth: '100px',
      position: 'relative',
      cursor: 'pointer'
    },
    circle: {
      width: '36px',
      height: '36px',
      borderRadius: '50%',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      fontSize: '14px',
      fontWeight: 'bold',
      marginBottom: '8px',
      transition: 'all 0.3s ease',
      zIndex: 2
    },
    // Azul - Step atual
    circleActive: {
      backgroundColor: '#1976d2',
      color: 'white',
      boxShadow: '0 2px 8px rgba(25, 118, 210, 0.4)'
    },
    // Verde - Step completo
    circleCompleted: {
      backgroundColor: '#4caf50',
      color: 'white'
    },
    // Amarelo - Visitado mas incompleto
    circleIncomplete: {
      backgroundColor: '#ff9800',
      color: 'white'
    },
    // Cinza - Não visitado
    circleInactive: {
      backgroundColor: '#e0e0e0',
      color: '#999'
    },
    title: {
      fontSize: '12px',
      fontWeight: '500',
      textAlign: 'center',
      maxWidth: '80px'
    },
    titleActive: {
      color: '#1976d2',
      fontWeight: '600'
    },
    titleCompleted: {
      color: '#4caf50'
    },
    titleIncomplete: {
      color: '#ff9800'
    },
    titleInactive: {
      color: '#999'
    },
    line: {
      position: 'absolute',
      top: '18px',
      left: '50%',
      width: '100%',
      height: '2px',
      backgroundColor: '#e0e0e0',
      zIndex: 1
    },
    lineCompleted: {
      backgroundColor: '#4caf50'
    },
    lineIncomplete: {
      backgroundColor: '#ff9800'
    }
  };

  // Determinar estilo do círculo baseado no estado do step
  // stepIndex é 0-based (0 a 7)
  const getCircleStyle = (stepIndex) => {
    // Step atual = Azul
    if (stepIndex === currentStep) {
      return { ...styles.circle, ...styles.circleActive };
    }
    // Step completo = Verde
    if (isStepComplete(stepIndex)) {
      return { ...styles.circle, ...styles.circleCompleted };
    }
    // Step visitado mas incompleto = Amarelo
    if (isStepVisited(stepIndex)) {
      return { ...styles.circle, ...styles.circleIncomplete };
    }
    // Step não visitado = Cinza
    return { ...styles.circle, ...styles.circleInactive };
  };

  const getTitleStyle = (stepIndex) => {
    if (stepIndex === currentStep) {
      return { ...styles.title, ...styles.titleActive };
    }
    if (isStepComplete(stepIndex)) {
      return { ...styles.title, ...styles.titleCompleted };
    }
    if (isStepVisited(stepIndex)) {
      return { ...styles.title, ...styles.titleIncomplete };
    }
    return { ...styles.title, ...styles.titleInactive };
  };

  const getLineStyle = (stepIndex) => {
    if (isStepComplete(stepIndex)) {
      return { ...styles.line, ...styles.lineCompleted };
    }
    if (isStepVisited(stepIndex)) {
      return { ...styles.line, ...styles.lineIncomplete };
    }
    return styles.line;
  };

  // Determinar o que mostrar dentro do círculo
  const getCircleContent = (stepIndex, displayNumber) => {
    if (isStepComplete(stepIndex)) {
      return '✓';
    }
    if (stepIndex === currentStep) {
      return displayNumber;
    }
    if (isStepVisited(stepIndex)) {
      return '!';
    }
    return displayNumber;
  };

  return (
    <div style={styles.container}>
      {STEPS.map((step, index) => (
        <div 
          key={step.id} 
          style={styles.step}
          onClick={() => goToStep(index)}
          title={step.description}
        >
          {index < STEPS.length - 1 && (
            <div style={getLineStyle(index)} />
          )}
          <div style={getCircleStyle(index)}>
            {getCircleContent(index, step.id)}
          </div>
          <span style={getTitleStyle(index)}>{step.title}</span>
        </div>
      ))}
    </div>
  );
}
