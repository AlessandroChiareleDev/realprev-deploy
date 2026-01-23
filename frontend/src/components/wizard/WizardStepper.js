import React from 'react';
import { useWizard, STEPS } from './WizardContext';

/**
 * Stepper visual do Wizard S-2500
 */
export default function WizardStepper() {
  const { currentStep, goToStep, isStepComplete } = useWizard();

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
    circleActive: {
      backgroundColor: '#1976d2',
      color: 'white',
      boxShadow: '0 2px 8px rgba(25, 118, 210, 0.4)'
    },
    circleCompleted: {
      backgroundColor: '#4caf50',
      color: 'white'
    },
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
      color: '#1976d2'
    },
    titleCompleted: {
      color: '#4caf50'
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
    }
  };

  const getCircleStyle = (stepId) => {
    if (stepId === currentStep) return { ...styles.circle, ...styles.circleActive };
    if (isStepComplete(stepId)) return { ...styles.circle, ...styles.circleCompleted };
    return { ...styles.circle, ...styles.circleInactive };
  };

  const getTitleStyle = (stepId) => {
    if (stepId === currentStep) return { ...styles.title, ...styles.titleActive };
    if (isStepComplete(stepId)) return { ...styles.title, ...styles.titleCompleted };
    return { ...styles.title, ...styles.titleInactive };
  };

  const getLineStyle = (stepId) => {
    if (isStepComplete(stepId)) return { ...styles.line, ...styles.lineCompleted };
    return styles.line;
  };

  return (
    <div style={styles.container}>
      {STEPS.map((step, index) => (
        <div 
          key={step.id} 
          style={styles.step}
          onClick={() => goToStep(step.id)}
          title={step.description}
        >
          {index < STEPS.length - 1 && (
            <div style={getLineStyle(step.id)} />
          )}
          <div style={getCircleStyle(step.id)}>
            {isStepComplete(step.id) ? '✓' : step.id}
          </div>
          <span style={getTitleStyle(step.id)}>{step.title}</span>
        </div>
      ))}
    </div>
  );
}
