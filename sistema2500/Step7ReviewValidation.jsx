import React from 'react';
import { CheckCircle } from 'lucide-react';
import { useWizard } from '../index';

export default function Step7ReviewValidation() {
  const { formData } = useWizard();

  return (
    <div className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex items-center gap-3 mb-4">
          <CheckCircle className="w-6 h-6 text-success-600" />
          <h3 className="text-lg font-bold text-gray-900">Dados Preenchidos</h3>
        </div>
        <pre className="glass-card-light p-5 rounded-xl text-sm overflow-auto max-h-96 font-mono text-gray-800">
          {JSON.stringify(formData, null, 2)}
        </pre>
      </div>
      
      <button className="glass-button-success px-8 py-4 rounded-xl font-bold text-lg w-full hover-lift animate-pulse-gentle">
        <CheckCircle className="w-5 h-5 inline mr-2" />
        Validar Dados
      </button>
    </div>
  );
}
