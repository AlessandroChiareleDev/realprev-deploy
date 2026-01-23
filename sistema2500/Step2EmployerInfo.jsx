import React, { useState, useEffect } from 'react';
import { Info, AlertCircle } from 'lucide-react';
import { useWizard } from '../index';
import { useLocation } from 'react-router-dom';
import { formatDate } from '../../../utils/formatters';

export default function Step2EmployerInfo() {
  const { formData, updateFormData } = useWizard();
  const location = useLocation();
  const { company } = location.state || {};
  
  const data = formData.ideEmpregador || {};
  const [showResponsavelIndireto, setShowResponsavelIndireto] = useState(false);
  const [ideResp, setIdeResp] = useState(data.ideResp || {});

  // Preencher automaticamente CNPJ da empresa ao montar
  useEffect(() => {
    if (company && (!data.tpInsc || !data.nrInsc)) {
      updateFormData('ideEmpregador', {
        ...data,
        tpInsc: '1', // CNPJ
        nrInsc: company.cnpj || company.cpf || ''
      });
    }
  }, [company]);

  // Sincronizar ideResp com formData
  useEffect(() => {
    if (data.ideResp) {
      setIdeResp(data.ideResp);
      setShowResponsavelIndireto(true);
    }
  }, []);

  const handleResponsavelCheckbox = (checked) => {
    setShowResponsavelIndireto(checked);
    if (!checked) {
      // Remove ideResp se desmarcado
      const { ideResp, ...rest } = data;
      updateFormData('ideEmpregador', rest);
      setIdeResp({});
    }
  };

  const handleIdeRespChange = (field, value) => {
    const updated = { ...ideResp, [field]: value };
    setIdeResp(updated);
    updateFormData('ideEmpregador', { ...data, ideResp: updated });
  };

  return (
    <div className="space-y-6">
      {/* Dados do Empregador */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
          <div className="w-2 h-8 bg-gradient-to-b from-primary-500 to-cyan-500 rounded-full"></div>
          Dados do Empregador
        </h3>
        <p className="text-sm text-gray-600 mb-6">Informações de inscrição do empregador declarante</p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          <div>
            <label className="block text-sm font-bold text-gray-800 mb-2">
              Tipo de Inscrição <span className="text-error-500">*</span>
            </label>
            <select 
              className="glass-select" 
              value={data.tpInsc || ''} 
              onChange={(e) => updateFormData('ideEmpregador', { ...data, tpInsc: e.target.value })}
            >
              <option value="">Selecione...</option>
              <option value="1">1 - CNPJ</option>
              <option value="2">2 - CPF</option>
            </select>
            <p className="text-xs text-gray-500 mt-1">Tipo de documento do empregador</p>
          </div>
          
          <div>
            <label className="block text-sm font-bold text-gray-800 mb-2">
              {data.tpInsc === '1' ? 'CNPJ do Empregador' : data.tpInsc === '2' ? 'CPF do Empregador' : 'Número de Inscrição'} <span className="text-error-500">*</span>
            </label>
            <input 
              type="text" 
              className="glass-input" 
              value={data.nrInsc || ''} 
              onChange={(e) => updateFormData('ideEmpregador', { ...data, nrInsc: e.target.value })}
              placeholder={data.tpInsc === '1' ? '33.396.139/0001-55' : data.tpInsc === '2' ? 'CPF (11 dígitos)' : 'Selecione o tipo primeiro'}
              maxLength={data.tpInsc === '1' ? 18 : 14}
            />
            <p className="text-xs text-gray-500 mt-1">
              {data.tpInsc === '1' ? 'Número do CNPJ do empregador declarante' : 'Número de inscrição'}
            </p>
          </div>
        </div>
      </div>

      {/* Responsável Indireto */}
      <div className="glass-card p-6">
        <div className="flex items-start gap-3 mb-4">
          <input
            type="checkbox"
            id="showResponsavel"
            checked={showResponsavelIndireto}
            onChange={(e) => handleResponsavelCheckbox(e.target.checked)}
            className="mt-1 w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
          />
          <div className="flex-1">
            <label htmlFor="showResponsavel" className="text-base font-bold text-gray-900 cursor-pointer">
              Informar responsável indireto
            </label>
            <p className="text-sm text-gray-600 mt-1">
              Preencha apenas se houver responsável indireto pelas verbas
            </p>
          </div>
        </div>

        {showResponsavelIndireto && (
          <div className="space-y-5 mt-6 pt-6 border-t border-gray-200">
            <div className="glass-card-light p-4">
              <div className="flex gap-3">
                <AlertCircle className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm font-semibold text-blue-900">Responsável Indireto:</p>
                  <p className="text-sm text-gray-700 mt-1">
                    Quando a decisão judicial ou acordo atribui responsabilidade solidária ou subsidiária a outra pessoa jurídica ou física pelo pagamento das verbas trabalhistas.
                  </p>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  Tipo de Inscrição do Responsável
                </label>
                <select 
                  className="glass-select" 
                  value={ideResp.tpInsc || ''} 
                  onChange={(e) => handleIdeRespChange('tpInsc', e.target.value)}
                >
                  <option value="">Selecione...</option>
                  <option value="1">1 - CNPJ</option>
                  <option value="2">2 - CPF</option>
                </select>
                <p className="text-xs text-gray-500 mt-1">Tipo de documento do responsável</p>
              </div>

              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  Data de Admissão do Responsável Direto
                </label>
                <input 
                  type="text" 
                  className="glass-input" 
                  value={ideResp.dtAdm || ''} 
                  onChange={(e) => handleIdeRespChange('dtAdm', formatDate(e.target.value))}
                  placeholder="DD/MM/AAAA"
                  maxLength={10}
                />
                <p className="text-xs text-gray-500 mt-1">Data em que o responsável direto assumiu a responsabilidade (opcional)</p>
              </div>

              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  Matrícula do Responsável Direto
                </label>
                <input 
                  type="text" 
                  className="glass-input" 
                  value={ideResp.matricula || ''} 
                  onChange={(e) => handleIdeRespChange('matricula', e.target.value)}
                  placeholder="Ex: 123456"
                  maxLength={30}
                />
                <p className="text-xs text-gray-500 mt-1">Matrícula do responsável direto no sistema (opcional, até 30 caracteres)</p>
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="glass-card-light p-5">
        <div className="flex gap-3">
          <Info className="w-5 h-5 text-primary-600 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-bold text-primary-900">Atenção</p>
            <p className="text-sm text-gray-700 mt-1">
              {data.tpInsc === '1' ? 'CNPJ deve conter 14 dígitos numéricos.' : 
               data.tpInsc === '2' ? 'CPF deve conter 11 dígitos numéricos.' : 
               'Selecione o tipo de inscrição para ver os requisitos.'}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
