/**
 * Step 6 - Revisão e Validação do S-2500 contra XSD
 * 
 * Este componente:
 * 1. Envia para o backend que gera o XML e valida contra as regras do XSD
 * 2. Exibe os erros de validação reais do eSocial
 * 3. Mostra preview do XML gerado
 */

import React, { useState, useEffect, useCallback } from 'react';
import { useWizard } from '../index';
import { 
  CheckCircle, 
  XCircle, 
  AlertTriangle, 
  ChevronDown, 
  ChevronUp,
  RefreshCw,
  FileCode,
  Server,
  Loader2,
  Download,
  Copy
} from 'lucide-react';
import axios from 'axios';

interface XSDValidationError {
  path: string;
  message: string;
  severity: string;
  rule: string;
}

interface XSDValidationResult {
  isValid: boolean;
  errors: XSDValidationError[];
  warnings: XSDValidationError[];
  errorCount: number;
  warningCount: number;
  summary: string;
}

// Mapeamento de paths XSD para steps
const pathToStep: Record<string, number> = {
  'ideEvento': 1,
  'ideEmpregador': 2,
  'infoProcesso': 3,
  'ideTrab/cpfTrab': 4,
  'ideTrab/nmTrab': 4,
  'ideTrab/dtNascto': 4,
  'infoContr': 5,
  'ideEstab': 5,
  'infoVlr': 5,
};

// Labels amigáveis para paths XSD
const xsdPathLabels: Record<string, string> = {
  'ideEvento/indRetif': 'Indicador de Retificação',
  'ideEvento/nrRecibo': 'Número do Recibo',
  'ideEvento/tpAmb': 'Tipo de Ambiente',
  'ideEvento/procEmi': 'Processo de Emissão',
  'ideEvento/verProc': 'Versão do Processo',
  'ideEmpregador/tpInsc': 'Tipo de Inscrição',
  'ideEmpregador/nrInsc': 'CNPJ/CPF do Empregador',
  'infoProcesso/origem': 'Origem do Processo',
  'infoProcesso/nrProcTrab': 'Número do Processo',
  'infoProcesso/dadosCompl': 'Dados Complementares',
  'infoProcesso/dadosCompl/infoProcJud': 'Informações Processo Judicial',
  'infoProcJud/dtSent': 'Data da Sentença',
  'infoProcJud/ufVara': 'UF da Vara',
  'infoProcJud/codMunic': 'Código do Município',
  'infoProcJud/idVara': 'ID da Vara',
  'ideTrab/cpfTrab': 'CPF do Trabalhador',
  'ideTrab/infoContr': 'Informações do Contrato',
  'infoContr[0]/tpContr': 'Tipo de Contrato',
  'infoContr[0]/indContr': 'Indicador de Contrato',
  'infoContr[0]/indCateg': 'Indicador de Categoria',
  'infoContr[0]/indNatAtiv': 'Indicador Natureza Atividade',
  'infoContr[0]/indMotDeslig': 'Indicador Motivo Desligamento',
  'infoContr[0]/matricula': 'Matrícula',
  'infoContr[0]/codCateg': 'Código de Categoria',
  'infoContr[0]/dtAdmOrig': 'Data Admissão Original',
  'infoContr[0]/indReint': 'Indicativo Reintegração',
  'infoContr[0]/ideEstab': 'Identificação Estabelecimento',
  'infoContr[0]/ideEstab/tpInsc': 'Tipo Inscrição Estabelecimento',
  'infoContr[0]/ideEstab/nrInsc': 'CNPJ Estabelecimento',
  'infoContr[0]/ideEstab/infoVlr': 'Informações de Valores',
  'infoContr[0]/ideEstab/infoVlr/compIni': 'Competência Inicial',
  'infoContr[0]/ideEstab/infoVlr/compFim': 'Competência Final',
  'infoContr[0]/ideEstab/infoVlr/indReperc': 'Indicativo Repercussão',
  'infoContr[0]/ideEstab/infoVlr/idePeriodo': 'Períodos de Referência',
};

function getStepFromPath(path: string): number {
  for (const [key, step] of Object.entries(pathToStep)) {
    if (path.includes(key)) return step;
  }
  return 5;
}

function getLabelFromPath(path: string): string {
  if (xsdPathLabels[path]) return xsdPathLabels[path];
  for (const [key, label] of Object.entries(xsdPathLabels)) {
    if (path.includes(key)) return label;
  }
  const parts = path.split('/');
  return parts[parts.length - 1];
}

export default function Step6ReviewValidation() {
  const { formData, eventId, goToStep } = useWizard();
  const [isValidating, setIsValidating] = useState(false);
  const [xsdValidation, setXsdValidation] = useState<XSDValidationResult | null>(null);
  const [generatedXml, setGeneratedXml] = useState<string | null>(null);
  const [showXml, setShowXml] = useState(false);
  const [expandedSections, setExpandedSections] = useState<string[]>(['xsd-errors', 'xsd-warnings']);
  const [backendError, setBackendError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  // Função para baixar o XML - via endpoint do backend
  const downloadXml = useCallback(() => {
    if (!eventId) return;
    
    // Abrir URL do endpoint de download diretamente
    // Isso força o navegador a baixar o arquivo corretamente
    window.open(`http://localhost:8000/api/s2500/${eventId}/download-xml`, '_blank');
  }, [eventId]);

  // Função para copiar o XML
  const copyXml = useCallback(() => {
    if (!generatedXml) return;
    navigator.clipboard.writeText(generatedXml);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }, [generatedXml]);

  const validateWithBackend = useCallback(async () => {
    if (!eventId) {
      setBackendError('Evento não salvo. Salve o rascunho antes de validar.');
      return;
    }

    setIsValidating(true);
    setBackendError(null);
    
    try {
      const response = await axios.post(
        `http://localhost:8000/api/s2500/${eventId}/validate-xml`
      );
      
      setXsdValidation(response.data.validation);
      setGeneratedXml(response.data.xml);
    } catch (error: any) {
      console.error('Erro ao validar:', error);
      if (error.response?.data?.detail) {
        setBackendError(error.response.data.detail);
      } else {
        setBackendError('Erro ao conectar com o servidor de validação');
      }
    } finally {
      setIsValidating(false);
    }
  }, [eventId]);

  useEffect(() => {
    if (eventId) {
      validateWithBackend();
    }
  }, [eventId, validateWithBackend]);

  const toggleSection = (sectionId: string) => {
    setExpandedSections(prev => 
      prev.includes(sectionId) 
        ? prev.filter(s => s !== sectionId)
        : [...prev, sectionId]
    );
  };

  const isValid = xsdValidation?.isValid ?? false;
  const totalErrors = xsdValidation?.errorCount ?? 0;
  const totalWarnings = xsdValidation?.warningCount ?? 0;

  return (
    <div className="space-y-6">
      {/* Header com status geral */}
      <div className={`p-6 rounded-xl border-2 transition-all duration-300 ${
        !xsdValidation 
          ? 'bg-gray-50 border-gray-200'
          : isValid 
            ? 'bg-green-50 border-green-200' 
            : 'bg-red-50 border-red-200'
      }`}>
        <div className="flex items-center gap-4">
          {!xsdValidation ? (
            <Server className="w-12 h-12 text-gray-400" />
          ) : isValid ? (
            <CheckCircle className="w-12 h-12 text-green-500" />
          ) : (
            <XCircle className="w-12 h-12 text-red-500" />
          )}
          <div className="flex-1">
            <h2 className="text-xl font-bold text-gray-900">
              {!xsdValidation 
                ? 'Validação XSD Pendente'
                : isValid 
                  ? 'XML Válido!' 
                  : 'Erros de Validação XSD'}
            </h2>
            <p className="text-sm text-gray-600 mt-1">
              {!xsdValidation 
                ? 'Clique em "Validar XML" para verificar o evento contra as regras do eSocial'
                : xsdValidation.summary}
            </p>
          </div>
          <button
            onClick={validateWithBackend}
            disabled={isValidating || !eventId}
            className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isValidating ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <RefreshCw className="w-4 h-4" />
            )}
            {isValidating ? 'Validando...' : 'Validar XML'}
          </button>
        </div>

        {xsdValidation && (
          <div className="mt-4 flex gap-4">
            <div className="flex items-center gap-2 px-3 py-1 bg-white rounded-full">
              <XCircle className="w-4 h-4 text-red-500" />
              <span className="text-sm font-medium">{totalErrors} erros</span>
            </div>
            <div className="flex items-center gap-2 px-3 py-1 bg-white rounded-full">
              <AlertTriangle className="w-4 h-4 text-yellow-500" />
              <span className="text-sm font-medium">{totalWarnings} avisos</span>
            </div>
            <div className="flex items-center gap-2 px-3 py-1 bg-white rounded-full">
              <FileCode className="w-4 h-4 text-blue-500" />
              <span className="text-sm font-medium">
                {isValid ? 'XML Pronto' : 'XML com Pendências'}
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Erro de backend */}
      {backendError && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-xl">
          <div className="flex items-center gap-3">
            <XCircle className="w-5 h-5 text-red-500" />
            <div>
              <p className="font-medium text-red-800">Erro de Validação</p>
              <p className="text-sm text-red-600">{backendError}</p>
            </div>
          </div>
        </div>
      )}

      {/* Sem eventId */}
      {!eventId && (
        <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-xl">
          <div className="flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 text-yellow-500" />
            <div>
              <p className="font-medium text-yellow-800">Rascunho não salvo</p>
              <p className="text-sm text-yellow-600">
                É necessário ter um rascunho salvo para validar o XML. 
                O sistema salva automaticamente conforme você preenche.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Erros XSD */}
      {xsdValidation && xsdValidation.errors.length > 0 && (
        <div className="rounded-xl border border-red-200 bg-red-50/50 overflow-hidden">
          <button
            onClick={() => toggleSection('xsd-errors')}
            className="w-full flex items-center justify-between p-4 hover:bg-white/50 transition-colors"
          >
            <div className="flex items-center gap-3">
              <XCircle className="w-5 h-5 text-red-500" />
              <span className="font-semibold text-gray-900">
                Erros de Validação XSD ({xsdValidation.errors.length})
              </span>
            </div>
            {expandedSections.includes('xsd-errors') ? (
              <ChevronUp className="w-5 h-5 text-gray-500" />
            ) : (
              <ChevronDown className="w-5 h-5 text-gray-500" />
            )}
          </button>

          {expandedSections.includes('xsd-errors') && (
            <div className="px-4 pb-4 space-y-2">
              {xsdValidation.errors.map((error, idx) => (
                <div 
                  key={idx}
                  className="flex items-start gap-3 p-3 bg-white rounded-lg border border-red-100"
                >
                  <XCircle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
                  <div className="flex-1 min-w-0">
                    <span className="font-medium text-gray-900">
                      {getLabelFromPath(error.path)}
                    </span>
                    <p className="text-sm text-gray-600">{error.message}</p>
                    <p className="text-xs text-gray-400 mt-1 font-mono">
                      {error.path} • {error.rule}
                    </p>
                  </div>
                  <button
                    onClick={() => goToStep(getStepFromPath(error.path))}
                    className="px-3 py-1 text-xs font-medium text-blue-600 bg-blue-50 rounded hover:bg-blue-100 flex-shrink-0"
                  >
                    Ir para Step {getStepFromPath(error.path)}
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Avisos XSD */}
      {xsdValidation && xsdValidation.warnings.length > 0 && (
        <div className="rounded-xl border border-yellow-200 bg-yellow-50/50 overflow-hidden">
          <button
            onClick={() => toggleSection('xsd-warnings')}
            className="w-full flex items-center justify-between p-4 hover:bg-white/50 transition-colors"
          >
            <div className="flex items-center gap-3">
              <AlertTriangle className="w-5 h-5 text-yellow-500" />
              <span className="font-semibold text-gray-900">
                Avisos ({xsdValidation.warnings.length})
              </span>
            </div>
            {expandedSections.includes('xsd-warnings') ? (
              <ChevronUp className="w-5 h-5 text-gray-500" />
            ) : (
              <ChevronDown className="w-5 h-5 text-gray-500" />
            )}
          </button>

          {expandedSections.includes('xsd-warnings') && (
            <div className="px-4 pb-4 space-y-2">
              {xsdValidation.warnings.map((warning, idx) => (
                <div 
                  key={idx}
                  className="flex items-start gap-3 p-3 bg-white rounded-lg border border-yellow-100"
                >
                  <AlertTriangle className="w-5 h-5 text-yellow-500 flex-shrink-0 mt-0.5" />
                  <div className="flex-1 min-w-0">
                    <span className="font-medium text-gray-900">
                      {getLabelFromPath(warning.path)}
                    </span>
                    <p className="text-sm text-gray-600">{warning.message}</p>
                    <p className="text-xs text-gray-400 mt-1 font-mono">
                      {warning.path}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Mostrar XML gerado */}
      {generatedXml && (
        <div className="rounded-xl border border-gray-200 bg-white overflow-hidden">
          <div className="flex items-center justify-between p-4 border-b border-gray-100">
            <div className="flex items-center gap-3">
              <FileCode className="w-5 h-5 text-blue-500" />
              <span className="font-semibold text-gray-900">
                XML Gerado {isValid ? '✅' : '(com pendências)'}
              </span>
            </div>
            <div className="flex items-center gap-2">
              {/* Botão Download XML */}
              <button
                onClick={downloadXml}
                className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
              >
                <Download className="w-4 h-4" />
                Baixar XML
              </button>
              {/* Botão Copiar */}
              <button
                onClick={copyXml}
                className="flex items-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 text-sm font-medium rounded-lg hover:bg-gray-200 transition-colors"
              >
                <Copy className="w-4 h-4" />
                {copied ? 'Copiado!' : 'Copiar'}
              </button>
              {/* Toggle mostrar/esconder */}
              <button
                onClick={() => setShowXml(!showXml)}
                className="flex items-center gap-2 px-3 py-2 text-gray-500 hover:text-gray-700"
              >
                {showXml ? (
                  <ChevronUp className="w-5 h-5" />
                ) : (
                  <ChevronDown className="w-5 h-5" />
                )}
              </button>
            </div>
          </div>

          {showXml && (
            <div className="p-4">
              <pre className="bg-gray-900 text-green-400 p-4 rounded-lg text-xs overflow-x-auto max-h-96 overflow-y-auto font-mono">
                {generatedXml}
              </pre>
            </div>
          )}
        </div>
      )}

      {/* Sucesso */}
      {xsdValidation && isValid && (
        <div className="p-6 bg-gradient-to-r from-green-50 to-emerald-50 rounded-xl border border-green-200">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center">
              <CheckCircle className="w-8 h-8 text-green-500" />
            </div>
            <div className="flex-1">
              <h3 className="font-bold text-gray-900 text-lg">
                ✅ XML Válido - Pronto para eSocial
              </h3>
              <p className="text-sm text-gray-600">
                O evento S-2500 foi validado com sucesso contra as regras do XSD do eSocial.
                Baixe o XML para enviar ao eSocial ou para análise.
              </p>
            </div>
            <button
              onClick={downloadXml}
              className="flex items-center gap-2 px-6 py-3 bg-green-600 text-white font-medium rounded-lg hover:bg-green-700 transition-colors shadow-lg"
            >
              <Download className="w-5 h-5" />
              Baixar XML Validado
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
