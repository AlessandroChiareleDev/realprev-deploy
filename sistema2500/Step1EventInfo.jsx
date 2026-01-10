/**
 * Step 1: Event Information
 * Simple JSX version
 */

import React from 'react';
import { Info } from 'lucide-react';
import { useWizard } from '../index';

export default function Step1EventInfo() {
  const { formData, updateFormData } = useWizard();
  const data = formData.ideEvento || {};

  const handleChange = (field, value) => {
    updateFormData('ideEvento', { [field]: value });
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Tipo de Evento */}
        <div>
          <label className="block text-sm font-bold text-gray-800 mb-2">
            Tipo de Evento <span className="text-error-500">*</span>
          </label>
          <select
            value={data.indRetif || ''}
            onChange={(e) => handleChange('indRetif', e.target.value)}
            className="glass-select"
            required
          >
            <option value="">Selecione...</option>
            <option value="1">1 - Arquivo Original</option>
            <option value="2">2 - Arquivo de Retificação</option>
          </select>
        </div>

        {/* Ambiente */}
        <div>
          <label className="block text-sm font-bold text-gray-800 mb-2">
            Ambiente <span className="text-error-500">*</span>
          </label>
          <select
            value={data.tpAmb || ''}
            onChange={(e) => handleChange('tpAmb', e.target.value)}
            className="glass-select"
            required
          >
            <option value="">Selecione...</option>
            <option value="1">1 - Produção</option>
            <option value="2">2 - Pré-Produção (Ambiente de Testes)</option>
          </select>
        </div>

        {/* Processo de Emissão */}
        <div>
          <label className="block text-sm font-bold text-gray-800 mb-2">
            Processo de Emissão <span className="text-error-500">*</span>
          </label>
          <select
            value={data.procEmi || ''}
            onChange={(e) => handleChange('procEmi', e.target.value)}
            className="glass-select"
            required
          >
            <option value="">Selecione...</option>
            <option value="1">1 - Aplicativo do Empregador</option>
            <option value="2">2 - Aplicativo Governamental</option>
          </select>
        </div>

        {/* Versão do Processo */}
        <div>
          <label className="block text-sm font-bold text-gray-800 mb-2">
            Versão do Processo <span className="text-error-500">*</span>
          </label>
          <input
            type="text"
            value={data.verProc || ''}
            onChange={(e) => handleChange('verProc', e.target.value)}
            placeholder="Ex: 1.0"
            className="glass-input"
            required
          />
        </div>
      </div>

      {/* Recibo (se retificação) */}
      {data.indRetif === '2' && (
        <div className="glass-card border-warning-300 p-6 animate-slide-down">
          <label className="block text-sm font-bold text-gray-800 mb-2">
            Número do Recibo (Retificação) <span className="text-error-500">*</span>
          </label>
          <input
            type="text"
            value={data.nrRecibo || ''}
            onChange={(e) => handleChange('nrRecibo', e.target.value)}
            placeholder="Digite o número do recibo a ser retificado"
            className="glass-input glass-input-warning"
            maxLength={23}
          />
        </div>
      )}

      <div className="glass-card-light p-5">
        <div className="flex gap-3">
          <Info className="w-5 h-5 text-primary-600 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-bold text-primary-900">Dica</p>
            <p className="text-sm text-gray-700 mt-1">
              Para ambiente de testes, selecione "Pré-Produção". Para envios reais ao eSocial, use "Produção".
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
