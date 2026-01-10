import React from 'react';
import { Info, Scale, Handshake } from 'lucide-react';
import { useWizard } from '../index';
import { formatDate, formatProcessoJudicial, formatProcessoCCP, formatCNPJ } from '../../../utils/formatters';
import MunicipioSelect from '../../shared/MunicipioSelect';

export default function Step3ProcessInfo() {
  const { formData, updateFormData } = useWizard();
  const data = formData.infoProcesso || {};
  const dadosCompl = data.dadosCompl || {};

  const handleOrigemChange = (origem) => {
    // Limpa dados complementares ao mudar origem
    updateFormData('infoProcesso', { 
      ...data, 
      origem,
      dadosCompl: {} 
    });
  };

  const handleDadosComplChange = (field, value) => {
    const tipoCompl = data.origem === '1' ? 'infoProcJud' : 'infoCCP';
    updateFormData('infoProcesso', {
      ...data,
      dadosCompl: {
        [tipoCompl]: {
          ...dadosCompl[tipoCompl],
          [field]: value
        }
      }
    });
  };

  return (
    <div className="space-y-6">
      {/* Informações do Processo */}
      <div className="glass-card-light p-5">
        <div className="flex gap-3">
          <Info className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-semibold text-blue-900">Informações do Processo</p>
            <p className="text-sm text-gray-700 mt-1">
              Informe os dados do processo trabalhista ou acordo CCP/NINTER que originou as verbas a serem declaradas no S-2500.
            </p>
          </div>
        </div>
      </div>

      {/* Identificação do Processo */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
          <div className="w-2 h-8 bg-gradient-to-b from-primary-500 to-cyan-500 rounded-full"></div>
          Identificação do Processo
        </h3>
        <p className="text-sm text-gray-600 mb-6">Dados básicos do processo ou acordo</p>

        <div className="space-y-5">
          <div>
            <label className="block text-sm font-bold text-gray-800 mb-2">
              Origem do Processo <span className="text-error-500">*</span>
            </label>
            <select 
              className="glass-select w-full" 
              value={data.origem || ''} 
              onChange={(e) => handleOrigemChange(e.target.value)}
            >
              <option value="">Selecione...</option>
              <option value="1">1 - Processo Judicial</option>
              <option value="2">2 - Demanda CCP/NINTER</option>
            </select>
            <p className="text-xs text-gray-500 mt-1">Tipo de origem do processo trabalhista</p>
          </div>
          
          <div>
            <label className="block text-sm font-bold text-gray-800 mb-2">
              Número do Processo Trabalhista <span className="text-error-500">*</span>
            </label>
            <input 
              type="text" 
              className="glass-input w-full" 
              value={data.nrProcTrab || ''} 
              onChange={(e) => {
                const formatted = data.origem === '1' 
                  ? formatProcessoJudicial(e.target.value) 
                  : formatProcessoCCP(e.target.value);
                updateFormData('infoProcesso', { ...data, nrProcTrab: formatted });
              }}
              placeholder={data.origem === '1' ? 'NNNNNNN-DD.AAAA.J.TT.OOOO' : data.origem === '2' ? '15 dígitos' : 'Selecione a origem primeiro'}
            />
            <p className="text-xs text-gray-500 mt-1">
              {data.origem === '1' ? '20 dígitos com formatação automática (NNNNNNN-DD.AAAA.J.TT.OOOO)' : 
               data.origem === '2' ? '15 dígitos numéricos (apenas números)' : 
               'Número do processo ou identificação da conciliação'}
            </p>
          </div>
        </div>
      </div>

      {/* Informações do Processo Judicial */}
      {data.origem === '1' && (
        <div className="glass-card p-6 border-l-4 border-blue-500">
          <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
            <Scale className="w-6 h-6 text-blue-600" />
            Informações do Processo Judicial
          </h3>
          <p className="text-sm text-gray-600 mb-6">Dados da vara onde tramitou o processo</p>

          <div className="space-y-5">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  Data da Sentença <span className="text-error-500">*</span>
                </label>
                <input 
                  type="text" 
                  className="glass-input" 
                  value={dadosCompl.infoProcJud?.dtSent || ''} 
                  onChange={(e) => handleDadosComplChange('dtSent', formatDate(e.target.value))}
                  placeholder="DD/MM/AAAA"
                  maxLength={10}
                />
                <p className="text-xs text-gray-500 mt-1">Data em que a sentença judicial foi proferida</p>
              </div>

              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  UF da Vara <span className="text-error-500">*</span>
                </label>
                <select 
                  className="glass-select" 
                  value={dadosCompl.infoProcJud?.ufVara || ''} 
                  onChange={(e) => handleDadosComplChange('ufVara', e.target.value)}
                >
                  <option value="">Selecione...</option>
                  <option value="AC">AC</option>
                  <option value="AL">AL</option>
                  <option value="AP">AP</option>
                  <option value="AM">AM</option>
                  <option value="BA">BA</option>
                  <option value="CE">CE</option>
                  <option value="DF">DF</option>
                  <option value="ES">ES</option>
                  <option value="GO">GO</option>
                  <option value="MA">MA</option>
                  <option value="MT">MT</option>
                  <option value="MS">MS</option>
                  <option value="MG">MG</option>
                  <option value="PA">PA</option>
                  <option value="PB">PB</option>
                  <option value="PR">PR</option>
                  <option value="PE">PE</option>
                  <option value="PI">PI</option>
                  <option value="RJ">RJ</option>
                  <option value="RN">RN</option>
                  <option value="RS">RS</option>
                  <option value="RO">RO</option>
                  <option value="RR">RR</option>
                  <option value="SC">SC</option>
                  <option value="SP">SP</option>
                  <option value="SE">SE</option>
                  <option value="TO">TO</option>
                </select>
                <p className="text-xs text-gray-500 mt-1">UF onde está localizada a vara trabalhista</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  Município da Vara <span className="text-error-500">*</span>
                </label>
                <MunicipioSelect
                  uf={dadosCompl.infoProcJud?.ufVara}
                  value={dadosCompl.infoProcJud?.codMunic || ''}
                  onChange={(codigo, municipio) => {
                    // Salvar codMunic e nomeMunic juntos para evitar race condition
                    const tipoCompl = data.origem === '1' ? 'infoProcJud' : 'infoCCP';
                    const updates = {
                      ...dadosCompl[tipoCompl],
                      codMunic: codigo
                    };
                    if (municipio) {
                      updates.nomeMunic = municipio.nome;
                    }
                    updateFormData('infoProcesso', {
                      ...data,
                      dadosCompl: {
                        [tipoCompl]: updates
                      }
                    });
                  }}
                  className="glass-select"
                  disabled={!dadosCompl.infoProcJud?.ufVara}
                />
              </div>

              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  ID da Vara
                </label>
                <input 
                  type="text" 
                  className="glass-input" 
                  value={dadosCompl.infoProcJud?.idVara || ''} 
                  onChange={(e) => handleDadosComplChange('idVara', e.target.value)}
                  placeholder="0000"
                  maxLength={4}
                />
                <p className="text-xs text-gray-500 mt-1">Identificação da vara no sistema (opcional)</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Informações CCP/NINTER */}
      {data.origem === '2' && (
        <div className="glass-card p-6 border-l-4 border-green-500">
          <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
            <Handshake className="w-6 h-6 text-green-600" />
            Informações CCP/NINTER
          </h3>
          <p className="text-sm text-gray-600 mb-6">Dados do acordo ou Núcleo Intersindical</p>

          <div className="space-y-5">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  Data do Acordo CCP/NINTER <span className="text-error-500">*</span>
                </label>
                <input 
                  type="text" 
                  className="glass-input" 
                  value={dadosCompl.infoCCP?.dtCCP || ''} 
                  onChange={(e) => handleDadosComplChange('dtCCP', formatDate(e.target.value))}
                  placeholder="DD/MM/AAAA"
                  maxLength={10}
                />
                <p className="text-xs text-gray-500 mt-1">Data da celebração do acordo</p>
              </div>

              <div>
                <label className="block text-sm font-bold text-gray-800 mb-2">
                  Tipo de CCP <span className="text-error-500">*</span>
                </label>
                <select 
                  className="glass-select" 
                  value={dadosCompl.infoCCP?.tpCCP || ''} 
                  onChange={(e) => handleDadosComplChange('tpCCP', e.target.value)}
                >
                  <option value="">Selecione...</option>
                  <option value="1">1 - Comissão: sindicato trabalhadores + sindicato patronal</option>
                  <option value="2">2 - Comissão: sindicato trabalhadores + empresa(s)</option>
                  <option value="3">3 - Comissão instituída pela empresa</option>
                  <option value="4">4 - Núcleo Intersindical</option>
                </select>
                <p className="text-xs text-gray-500 mt-1">Tipo de comissão ou núcleo</p>
              </div>
            </div>

            {/* CNPJ da CCP - aparece apenas para tipo 2 */}
            {dadosCompl.infoCCP?.tpCCP === '2' && (
              <div className="pt-4 border-t border-green-200">
                <div className="glass-card-light p-4 mb-4">
                  <div className="flex gap-2">
                    <Info className="w-4 h-4 text-green-600 flex-shrink-0 mt-0.5" />
                    <p className="text-sm text-gray-700">
                      <span className="font-semibold">CNPJ Obrigatório:</span> Para comissão instituída pelo sindicato de trabalhadores e empresa(s), informe o CNPJ da CCP.
                    </p>
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-bold text-gray-800 mb-2">
                    CNPJ da CCP <span className="text-error-500">*</span>
                  </label>
                  <input 
                    type="text" 
                    className="glass-input" 
                    value={dadosCompl.infoCCP?.cnpjCCP || ''} 
                    onChange={(e) => handleDadosComplChange('cnpjCCP', formatCNPJ(e.target.value))}
                    placeholder="00.000.000/0000-00"
                    maxLength={18}
                  />
                  <p className="text-xs text-gray-500 mt-1">CNPJ da Comissão de Conciliação Prévia (14 dígitos)</p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Observações - Movido para o final */}
      {(data.origem === '1' || data.origem === '2') && (
        <div className="glass-card p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Observações Adicionais</h3>
          <div>
            <label className="block text-sm font-bold text-gray-800 mb-2">
              Observações sobre o Processo
            </label>
            <textarea 
              className="glass-input w-full" 
              rows={4}
              maxLength={999}
              value={data.obsProcTrab || ''} 
              onChange={(e) => updateFormData('infoProcesso', { ...data, obsProcTrab: e.target.value })}
              placeholder="Campo livre para observações relacionadas ao processo judicial ou à demanda CCP/NINTER (opcional, até 999 caracteres)"
            />
            <div className="flex justify-between items-center mt-1">
              <p className="text-xs text-gray-500">Campo opcional para observações complementares</p>
              <p className="text-xs text-gray-400">{data.obsProcTrab?.length || 0}/999</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
