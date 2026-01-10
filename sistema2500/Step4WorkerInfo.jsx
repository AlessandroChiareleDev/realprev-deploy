import React from 'react';
import { Info } from 'lucide-react';
import { useWizard } from '../index';
import { formatDate } from '../../../utils/formatters';

export default function Step4WorkerInfo() {
  const { formData, updateFormData } = useWizard();
  const data = formData.ideTrab || {};

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div>
          <label className="block text-sm font-bold text-gray-800 mb-2">
            CPF do Trabalhador <span className="text-error-500">*</span>
          </label>
          <input 
            type="text" 
            className="glass-input" 
            maxLength={11} 
            value={data.cpfTrab || ''} 
            onChange={(e) => updateFormData('ideTrab', { cpfTrab: e.target.value })}
            placeholder="11 dígitos"
          />
        </div>
        
        <div>
          <label className="block text-sm font-bold text-gray-800 mb-2">
            Nome Completo <span className="text-error-500">*</span>
          </label>
          <input 
            type="text" 
            className="glass-input" 
            value={data.nmTrab || ''} 
            onChange={(e) => updateFormData('ideTrab', { nmTrab: e.target.value })}
            placeholder="Nome completo do trabalhador"
          />
        </div>
        
        <div>
          <label className="block text-sm font-bold text-gray-800 mb-2">
            Data de Nascimento <span className="text-error-500">*</span>
          </label>
          <input 
            type="text" 
            className="glass-input" 
            value={data.dtNascto || ''} 
            onChange={(e) => updateFormData('ideTrab', { dtNascto: formatDate(e.target.value) })}
            placeholder="DD/MM/AAAA"
            maxLength={10}
          />
          <p className="text-xs text-gray-500 mt-1">Formato: DD/MM/AAAA</p>
        </div>
        
        <div>
          <label className="block text-sm font-bold text-gray-800 mb-2">
            Sequencial (1-999) <span className="text-error-500">*</span>
          </label>
          <input 
            type="number" 
            className="glass-input" 
            min={1} 
            max={999} 
            value={data.ideSeqTrab || ''} 
            onChange={(e) => updateFormData('ideTrab', { ideSeqTrab: e.target.value })}
            placeholder="Número sequencial"
          />
        </div>
      </div>

      <div className="glass-card-light p-5">
        <div className="flex gap-3">
          <Info className="w-5 h-5 text-primary-600 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-bold text-primary-900">Privacidade</p>
            <p className="text-sm text-gray-700 mt-1">
              Os dados pessoais são tratados conforme a LGPD e enviados de forma segura ao eSocial.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
