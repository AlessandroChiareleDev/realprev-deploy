import React from 'react';
import { WizardProvider, useWizard } from './WizardContext';
import WizardStepper from './WizardStepper';
import Step1EventInfo from './Step1EventInfo';
import Step2EmployerInfo from './Step2EmployerInfo';
import Step3ProcessInfo from './Step3ProcessInfo';
import Step4WorkerInfo from './Step4WorkerInfo';
import Step5ContractInfo from './Step5ContractInfo';
import Step6BaseTributos from './Step6BaseTributos';
import Step7Validation from './Step7Validation';
import Step8XMLGeneration from './Step8XMLGeneration';

/**
 * Main Wizard S-2500 Component
 */
function WizardContent() {
  const { currentStep, nextStep, prevStep, steps: STEPS } = useWizard();

  const renderStep = () => {
    switch (currentStep) {
      case 0:
        return <Step1EventInfo />;
      case 1:
        return <Step2EmployerInfo />;
      case 2:
        return <Step3ProcessInfo />;
      case 3:
        return <Step4WorkerInfo />;
      case 4:
        return <Step5ContractInfo />;
      case 5:
        return <Step6BaseTributos />;
      case 6:
        return <Step7Validation />;
      case 7:
        return <Step8XMLGeneration />;
      default:
        return <Step1EventInfo />;
    }
  };

  const styles = {
    container: {
      maxWidth: '1200px',
      margin: '0 auto',
      padding: '20px'
    },
    header: {
      backgroundColor: '#1976d2',
      color: 'white',
      padding: '24px 32px',
      borderRadius: '12px 12px 0 0',
      marginBottom: '0'
    },
    title: {
      margin: 0,
      fontSize: '24px',
      fontWeight: '600',
      display: 'flex',
      alignItems: 'center',
      gap: '12px'
    },
    subtitle: {
      margin: '8px 0 0 0',
      fontSize: '14px',
      opacity: 0.9
    },
    content: {
      backgroundColor: '#f5f5f5',
      padding: '24px',
      borderRadius: '0 0 12px 12px',
      minHeight: '500px'
    },
    stepContent: {
      backgroundColor: '#fff',
      borderRadius: '8px',
      padding: '24px',
      marginTop: '20px',
      boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
    },
    stepTitle: {
      fontSize: '18px',
      fontWeight: '600',
      color: '#333',
      marginBottom: '20px',
      paddingBottom: '12px',
      borderBottom: '2px solid #e3f2fd',
      display: 'flex',
      alignItems: 'center',
      gap: '10px'
    },
    navigation: {
      display: 'flex',
      justifyContent: 'space-between',
      marginTop: '24px',
      paddingTop: '20px',
      borderTop: '1px solid #e0e0e0'
    },
    navButton: {
      padding: '12px 32px',
      border: 'none',
      borderRadius: '8px',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '600',
      display: 'flex',
      alignItems: 'center',
      gap: '8px',
      transition: 'all 0.2s ease'
    },
    prevButton: {
      backgroundColor: '#f5f5f5',
      color: '#666',
      border: '1px solid #ddd'
    },
    nextButton: {
      backgroundColor: '#1976d2',
      color: 'white'
    },
    disabledButton: {
      opacity: 0.5,
      cursor: 'not-allowed'
    },
    invisibleButton: {
      visibility: 'hidden'
    }
  };

  const currentStepInfo = STEPS[currentStep];

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <h1 style={styles.title}>
          <span>⚖️</span>
          Wizard S-2500 - Processo Trabalhista
        </h1>
        <p style={styles.subtitle}>
          Geração de evento S-2500 do eSocial para processos trabalhistas
        </p>
      </div>

      {/* Content */}
      <div style={styles.content}>
        {/* Stepper */}
        <WizardStepper />

        {/* Step Content */}
        <div style={styles.stepContent}>
          <h2 style={styles.stepTitle}>
            <span>{currentStepInfo.icon}</span>
            {currentStepInfo.title}
          </h2>
          
          {renderStep()}

          {/* Navigation */}
          <div style={styles.navigation}>
            <button
              onClick={prevStep}
              disabled={currentStep === 0}
              style={{
                ...styles.navButton,
                ...styles.prevButton,
                ...(currentStep === 0 ? styles.invisibleButton : {})
              }}
            >
              ← Anterior
            </button>

            {currentStep < STEPS.length - 1 ? (
              <button
                onClick={nextStep}
                style={{
                  ...styles.navButton,
                  ...styles.nextButton
                }}
              >
                Próximo →
              </button>
            ) : (
              <div style={{ width: '120px' }} /> // Placeholder for last step
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

/**
 * WizardS2500 - Wrapper with Provider
 */
export default function WizardS2500() {
  return (
    <WizardProvider>
      <WizardContent />
    </WizardProvider>
  );
}
