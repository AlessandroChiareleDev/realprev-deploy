import React, { useState } from 'react';
import { useWizard } from './WizardContext';

/**
 * Step 8: Geração XML S-2500
 */
export default function Step8XMLGeneration() {
  const { formData } = useWizard();
  const [xmlContent, setXmlContent] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [saveResult, setSaveResult] = useState(null);

  const generateXML = () => {
    setIsGenerating(true);
    
    setTimeout(() => {
      const xml = buildXML();
      setXmlContent(xml);
      setIsGenerating(false);
    }, 500);
  };

  const buildXML = () => {
    const { ideEvento, ideEmpregador, infoProcesso, ideTrab, infoContr, infoBaseTrib } = formData;
    
    const evtId = `ID${ideEmpregador?.nrInsc?.replace(/\D/g, '') || '00000000000000'}${Date.now()}`;
    
    let xml = `<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_02_00">
  <evtProcTrab Id="${evtId}">
    <ideEvento>
      <indRetif>${ideEvento?.indRetif || '1'}</indRetif>
${ideEvento?.indRetif === '2' ? `      <nrRecibo>${ideEvento?.nrRecibo || ''}</nrRecibo>\n` : ''}\
      <tpAmb>${ideEvento?.tpAmb || '2'}</tpAmb>
      <procEmi>${ideEvento?.procEmi || '1'}</procEmi>
      <verProc>1.0.0</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>${ideEmpregador?.tpInsc || '1'}</tpInsc>
      <nrInsc>${(ideEmpregador?.nrInsc || '').replace(/\D/g, '')}</nrInsc>
    </ideEmpregador>`;

    // Responsável indireto (opcional)
    if (ideEmpregador?.ideRespIndir?.nrInsc) {
      xml += `
    <ideRespIndir>
      <tpInsc>${ideEmpregador.ideRespIndir.tpInsc || '1'}</tpInsc>
      <nrInsc>${(ideEmpregador.ideRespIndir.nrInsc || '').replace(/\D/g, '')}</nrInsc>
    </ideRespIndir>`;
    }

    // Info Processo
    xml += `
    <infoProcesso>
      <origem>${infoProcesso?.origem || '1'}</origem>
      <nrProcTrab>${(infoProcesso?.nrProcTrab || '').replace(/\D/g, '')}</nrProcTrab>`;

    // Dados complementares
    if (infoProcesso?.dadosCompl) {
      xml += `
      <dadosCompl>`;
      
      if (infoProcesso.origem === '1' && infoProcesso.dadosCompl.infoProcJud) {
        const jud = infoProcesso.dadosCompl.infoProcJud;
        xml += `
        <infoProcJud>
          <dtSent>${jud.dtSent || ''}</dtSent>
          <ufVara>${jud.ufVara || ''}</ufVara>
          <codMunic>${jud.codMunic || ''}</codMunic>
          <idVara>${jud.idVara || ''}</idVara>
        </infoProcJud>`;
      }
      
      if (infoProcesso.origem === '2' && infoProcesso.dadosCompl.infoCCP) {
        const ccp = infoProcesso.dadosCompl.infoCCP;
        xml += `
        <infoCCP>
          <dtCCP>${ccp.dtCCP || ''}</dtCCP>
          <tpCCP>${ccp.tpCCP || ''}</tpCCP>
          <cnpjCCP>${(ccp.cnpjCCP || '').replace(/\D/g, '')}</cnpjCCP>
        </infoCCP>`;
      }
      
      xml += `
      </dadosCompl>`;
    }
    
    xml += `
    </infoProcesso>`;

    // Identificação do trabalhador
    xml += `
    <ideTrab>
      <cpfTrab>${(ideTrab?.cpfTrab || '').replace(/\D/g, '')}</cpfTrab>
      <nmTrab>${ideTrab?.nmTrab || ''}</nmTrab>
${ideTrab?.dtNascto ? `      <dtNascto>${ideTrab.dtNascto}</dtNascto>\n` : ''}\
    </ideTrab>`;

    // Informações do contrato
    xml += `
    <infoContr>
      <tpContr>${infoContr?.tpContr || ''}</tpContr>
      <indContr>${infoContr?.indContr || ''}</indContr>
${infoContr?.dtAdmOrig ? `      <dtAdmOrig>${infoContr.dtAdmOrig}</dtAdmOrig>\n` : ''}\
${infoContr?.indReint ? `      <indReint>${infoContr.indReint}</indReint>\n` : ''}\
${infoContr?.natAtividade ? `      <natAtividade>${infoContr.natAtividade}</natAtividade>\n` : ''}\
      <codCateg>${infoContr?.codCateg || ''}</codCateg>
${infoContr?.matricula ? `      <matricula>${infoContr.matricula}</matricula>\n` : ''}\
${infoContr?.dtInicio ? `      <dtInicio>${infoContr.dtInicio}</dtInicio>\n` : ''}\
${infoContr?.indContrEnc ? `      <indContrEnc>${infoContr.indContrEnc}</indContrEnc>\n` : ''}\
    </infoContr>`;

    // Informações da base de cálculo dos tributos
    if (infoBaseTrib?.periodos && infoBaseTrib.periodos.length > 0) {
      xml += `
    <infoBaseTrib>`;
      
      infoBaseTrib.periodos.forEach(periodo => {
        xml += `
      <infoCp>
        <perRef>${periodo.perRef || ''}</perRef>
        <vrBcCpMensal>${parseFloat(periodo.vrBcCpMensal || 0).toFixed(2)}</vrBcCpMensal>
${periodo.vrBcCp13 ? `        <vrBcCp13>${parseFloat(periodo.vrBcCp13).toFixed(2)}</vrBcCp13>\n` : ''}\
        <vrDescCp>${parseFloat(periodo.vrDescCp || 0).toFixed(2)}</vrDescCp>
${periodo.vrDescCp13 ? `        <vrDescCp13>${parseFloat(periodo.vrDescCp13).toFixed(2)}</vrDescCp13>\n` : ''}\
        <grauExp>${periodo.grauExp || '0'}</grauExp>
      </infoCp>`;
      });
      
      xml += `
    </infoBaseTrib>`;
    }

    xml += `
  </evtProcTrab>
</eSocial>`;

    return xml;
  };

  const downloadXML = () => {
    if (!xmlContent) return;
    
    const blob = new Blob([xmlContent], { type: 'application/xml' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `S-2500_${formData.ideTrab?.cpfTrab?.replace(/\D/g, '') || 'evento'}_${new Date().toISOString().slice(0, 10)}.xml`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(xmlContent);
    alert('XML copiado para a área de transferência!');
  };

  const saveToMongoDB = async () => {
    setIsSaving(true);
    setSaveResult(null);
    
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('/api/s2500/draft', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          formData,
          xmlContent,
          status: 'draft',
          createdAt: new Date().toISOString()
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        setSaveResult({ success: true, message: `Rascunho salvo com ID: ${data.id}` });
      } else {
        setSaveResult({ success: false, message: 'Erro ao salvar rascunho' });
      }
    } catch (error) {
      setSaveResult({ success: false, message: 'Erro de conexão com o servidor' });
    } finally {
      setIsSaving(false);
    }
  };

  const styles = {
    container: {
      padding: '20px'
    },
    section: {
      backgroundColor: '#fff',
      borderRadius: '8px',
      padding: '24px',
      marginBottom: '20px',
      border: '1px solid #e0e0e0'
    },
    sectionTitle: {
      fontSize: '16px',
      fontWeight: '600',
      color: '#1976d2',
      marginBottom: '20px',
      paddingBottom: '10px',
      borderBottom: '2px solid #e3f2fd'
    },
    buttonGroup: {
      display: 'flex',
      gap: '12px',
      marginBottom: '20px',
      flexWrap: 'wrap'
    },
    primaryButton: {
      padding: '12px 24px',
      backgroundColor: '#1976d2',
      color: 'white',
      border: 'none',
      borderRadius: '8px',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '600',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    secondaryButton: {
      padding: '12px 24px',
      backgroundColor: '#f5f5f5',
      color: '#333',
      border: '1px solid #ddd',
      borderRadius: '8px',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '500',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    successButton: {
      padding: '12px 24px',
      backgroundColor: '#4caf50',
      color: 'white',
      border: 'none',
      borderRadius: '8px',
      cursor: 'pointer',
      fontSize: '14px',
      fontWeight: '600',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    disabledButton: {
      opacity: 0.5,
      cursor: 'not-allowed'
    },
    xmlContainer: {
      backgroundColor: '#1e1e1e',
      borderRadius: '8px',
      padding: '16px',
      maxHeight: '500px',
      overflow: 'auto'
    },
    xmlContent: {
      fontFamily: 'Consolas, Monaco, "Courier New", monospace',
      fontSize: '12px',
      color: '#d4d4d4',
      whiteSpace: 'pre-wrap',
      wordBreak: 'break-all',
      margin: 0
    },
    placeholder: {
      textAlign: 'center',
      padding: '60px 20px',
      color: '#666'
    },
    placeholderIcon: {
      fontSize: '48px',
      marginBottom: '16px',
      opacity: 0.5
    },
    resultBox: {
      padding: '12px 16px',
      borderRadius: '8px',
      marginTop: '16px',
      display: 'flex',
      alignItems: 'center',
      gap: '8px'
    },
    successBox: {
      backgroundColor: '#e8f5e9',
      border: '1px solid #4caf50',
      color: '#2e7d32'
    },
    errorBox: {
      backgroundColor: '#ffebee',
      border: '1px solid #f44336',
      color: '#c62828'
    },
    infoBox: {
      backgroundColor: '#e3f2fd',
      padding: '16px',
      borderRadius: '8px',
      marginBottom: '20px',
      display: 'flex',
      alignItems: 'flex-start',
      gap: '12px'
    },
    infoIcon: {
      fontSize: '20px'
    }
  };

  const isValid = formData.validacao?.isValid;

  return (
    <div>
      {/* Info Box */}
      <div style={styles.infoBox}>
        <span style={styles.infoIcon}>ℹ️</span>
        <div>
          <strong>Geração do XML S-2500</strong>
          <p style={{ margin: '4px 0 0 0', fontSize: '14px', color: '#666' }}>
            Clique em "Gerar XML" para criar o arquivo do evento S-2500 - Processo Trabalhista.
            Você pode baixar o arquivo ou salvar como rascunho no sistema.
          </p>
        </div>
      </div>

      {/* Validação Status */}
      {!isValid && (
        <div style={{ ...styles.resultBox, ...styles.errorBox, marginBottom: '20px' }}>
          <span>⚠️</span>
          <span>Existem erros de validação. Volte ao Step 7 para corrigir antes de gerar o XML.</span>
        </div>
      )}

      {/* Botões */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>🛠️ Ações</h3>
        
        <div style={styles.buttonGroup}>
          <button 
            onClick={generateXML} 
            style={{
              ...styles.primaryButton,
              ...(isGenerating ? styles.disabledButton : {})
            }}
            disabled={isGenerating}
          >
            {isGenerating ? '⏳ Gerando...' : '📄 Gerar XML'}
          </button>
          
          <button 
            onClick={downloadXML} 
            style={{
              ...styles.successButton,
              ...(!xmlContent ? styles.disabledButton : {})
            }}
            disabled={!xmlContent}
          >
            💾 Download XML
          </button>
          
          <button 
            onClick={copyToClipboard} 
            style={{
              ...styles.secondaryButton,
              ...(!xmlContent ? styles.disabledButton : {})
            }}
            disabled={!xmlContent}
          >
            📋 Copiar
          </button>

          <button 
            onClick={saveToMongoDB} 
            style={{
              ...styles.secondaryButton,
              ...((!xmlContent || isSaving) ? styles.disabledButton : {})
            }}
            disabled={!xmlContent || isSaving}
          >
            {isSaving ? '⏳ Salvando...' : '💿 Salvar Rascunho'}
          </button>
        </div>

        {saveResult && (
          <div style={{ 
            ...styles.resultBox, 
            ...(saveResult.success ? styles.successBox : styles.errorBox) 
          }}>
            <span>{saveResult.success ? '✅' : '❌'}</span>
            <span>{saveResult.message}</span>
          </div>
        )}
      </div>

      {/* XML Preview */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>📝 Preview do XML</h3>
        
        {xmlContent ? (
          <div style={styles.xmlContainer}>
            <pre style={styles.xmlContent}>{xmlContent}</pre>
          </div>
        ) : (
          <div style={styles.placeholder}>
            <div style={styles.placeholderIcon}>📄</div>
            <p>Clique em "Gerar XML" para visualizar o conteúdo do evento S-2500</p>
          </div>
        )}
      </div>
    </div>
  );
}
