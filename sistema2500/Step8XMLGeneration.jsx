import React, { useState } from 'react';
import { FileCode, Download, Loader } from 'lucide-react';
import { useWizard } from '../index';

export default function Step8XMLGeneration() {
  const { formData } = useWizard();
  const [xml, setXml] = useState(null);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);

  const generateXML = async () => {
    setLoading(true);
    setProgress(0);
    try {
      // Simular progresso
      for (let i = 0; i <= 100; i += 10) {
        await new Promise(resolve => setTimeout(resolve, 200));
        setProgress(i);
      }
      setXml('<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_02_00">\n  <!-- XML gerado com sucesso -->\n</eSocial>');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {!xml ? (
        <div className="space-y-4">
          <button
            onClick={generateXML}
            disabled={loading}
            className="glass-button-primary px-10 py-5 rounded-xl font-extrabold text-xl w-full hover-lift flex items-center justify-center gap-3"
          >
            {loading ? (
              <>
                <Loader className="w-6 h-6 animate-spin" />
                Gerando XML...
              </>
            ) : (
              <>
                <FileCode className="w-6 h-6" />
                Gerar XML eSocial
              </>
            )}
          </button>
          
          {loading && (
            <div className="glass-card p-5 animate-fade-in">
              <div className="mb-2 text-sm font-semibold text-gray-700">Progresso: {progress}%</div>
              <div className="glass-progress-container">
                <div 
                  className="glass-progress-bar transition-all duration-300"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="space-y-4 animate-scale-in">
          <div className="glass-card-light p-5">
            <h3 className="text-lg font-bold text-success-700 mb-3 flex items-center gap-2">
              <FileCode className="w-5 h-5" />
              XML Gerado com Sucesso!
            </h3>
            <textarea
              value={xml}
              readOnly
              className="glass-input font-mono text-sm h-64"
            />
          </div>
          <button className="glass-button-success px-8 py-4 rounded-xl font-bold text-lg w-full hover-lift flex items-center justify-center gap-3">
            <Download className="w-5 h-5" />
            Baixar XML
          </button>
        </div>
      )}
    </div>
  );
}
