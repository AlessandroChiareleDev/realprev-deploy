import React, { useState } from 'react';
import { useWizard } from './WizardContext';

/**
 * Step 8: Geração XML S-2500
 * Versão: XSD evtProcTrab v_S_01_03_00
 * 
 * Gera XML completo conforme estrutura:
 * - ideEvento
 * - ideEmpregador (+ ideResp se tpContr=8)
 * - infoProcesso (dadosCompl: infoProcJud ou infoCCP)
 * - ideTrab
 * - infoContr (+ infoCompl se indContr=N, + unicContr se tpContr=9, + mudCategAtiv se indCateg/indNatAtiv=S)
 * - ideEstab (+ infoVlr + idePeriodo se indReperc=1,5)
 */
export default function Step8XMLGeneration() {
  const { formData, updateFormData } = useWizard();
  const [xmlContent, setXmlContent] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [saveResult, setSaveResult] = useState(null);

  const generateXML = () => {
    setIsGenerating(true);
    
    setTimeout(() => {
      const xml = buildXML();
      setXmlContent(xml);
      updateFormData('xmlGerado', xml);
      setIsGenerating(false);
    }, 500);
  };

  // Helper para escapar XML
  const escapeXml = (str) => {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&apos;');
  };

  // Helper para formatar valor monetário
  const formatMoney = (value) => {
    const num = parseFloat(value || 0);
    return num.toFixed(2);
  };

  // Helper para remover caracteres não numéricos
  const onlyNumbers = (str) => (str || '').replace(/\D/g, '');

  const buildXML = () => {
    const { ideEvento, ideEmpregador, infoProcesso, ideTrab, infoContr } = formData;
    
    // Gerar ID do evento: ID + tpInsc(1) + nrInsc(14) + yyyyMMddHHmmss + sequencial(5)
    const now = new Date();
    const timestamp = now.toISOString().replace(/[-T:.Z]/g, '').slice(0, 14);
    const seq = String(Math.floor(Math.random() * 99999)).padStart(5, '0');
    const evtId = `ID${ideEmpregador?.tpInsc || '1'}${onlyNumbers(ideEmpregador?.nrInsc).padStart(14, '0')}${timestamp}${seq}`;
    
    let xml = `<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00">
  <evtProcTrab Id="${evtId}">
    <ideEvento>
      <indRetif>${ideEvento?.indRetif || '1'}</indRetif>
${ideEvento?.indRetif === '2' && ideEvento?.nrRecibo ? `      <nrRecibo>${escapeXml(ideEvento.nrRecibo)}</nrRecibo>\n` : ''}\
      <tpAmb>${ideEvento?.tpAmb || '2'}</tpAmb>
      <procEmi>${ideEvento?.procEmi || '1'}</procEmi>
      <verProc>${escapeXml(ideEvento?.verProc || '1.0.0')}</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>${ideEmpregador?.tpInsc || '1'}</tpInsc>
      <nrInsc>${onlyNumbers(ideEmpregador?.nrInsc)}</nrInsc>
    </ideEmpregador>`;

    // ideResp - Responsável indireto (OBRIGATÓRIO quando tpContr=8)
    if (ideEmpregador?.ideResp && ideEmpregador.ideResp.nrInsc) {
      xml += `
    <ideResp>
      <tpInsc>${ideEmpregador.ideResp.tpInsc || '1'}</tpInsc>
      <nrInsc>${onlyNumbers(ideEmpregador.ideResp.nrInsc)}</nrInsc>
${ideEmpregador.ideResp.dtAdmResp ? `      <dtAdmResp>${ideEmpregador.ideResp.dtAdmResp}</dtAdmResp>\n` : ''}\
${ideEmpregador.ideResp.indAcJud ? `      <indAcJud>${ideEmpregador.ideResp.indAcJud}</indAcJud>\n` : ''}\
    </ideResp>`;
    }

    // infoProcesso
    xml += `
    <infoProcesso>
      <origem>${infoProcesso?.origem || '1'}</origem>
      <nrProcTrab>${onlyNumbers(infoProcesso?.nrProcTrab)}</nrProcTrab>
${infoProcesso?.obsProcTrab ? `      <obsProcTrab>${escapeXml(infoProcesso.obsProcTrab)}</obsProcTrab>\n` : ''}\
      <dadosCompl>`;
    
    // infoProcJud (origem = 1 - Justiça do Trabalho)
    if (infoProcesso?.origem === '1' && infoProcesso?.dadosCompl?.infoProcJud) {
      const jud = infoProcesso.dadosCompl.infoProcJud;
      xml += `
        <infoProcJud>
          <dtSent>${jud.dtSent || ''}</dtSent>
          <ufVara>${jud.ufVara || ''}</ufVara>
          <codMunic>${jud.codMunic || ''}</codMunic>
          <idVara>${jud.idVara || ''}</idVara>
        </infoProcJud>`;
    }
    
    // infoCCP (origem = 2 - CCP/NINTER)
    if (infoProcesso?.origem === '2' && infoProcesso?.dadosCompl?.infoCCP) {
      const ccp = infoProcesso.dadosCompl.infoCCP;
      xml += `
        <infoCCP>
          <dtCCP>${ccp.dtCCP || ''}</dtCCP>
          <tpCCP>${ccp.tpCCP || ''}</tpCCP>
${ccp.tpCCP && ['2', '3'].includes(ccp.tpCCP) && ccp.cnpjCCP ? `          <cnpjCCP>${onlyNumbers(ccp.cnpjCCP)}</cnpjCCP>\n` : ''}\
        </infoCCP>`;
    }
    
    xml += `
      </dadosCompl>
    </infoProcesso>`;

    // ideTrab - Identificação do trabalhador
    xml += `
    <ideTrab>
      <cpfTrab>${onlyNumbers(ideTrab?.cpfTrab)}</cpfTrab>
      <nmTrab>${escapeXml(ideTrab?.nmTrab)}</nmTrab>
${ideTrab?.dtNascto ? `      <dtNascto>${ideTrab.dtNascto}</dtNascto>\n` : ''}\
    </ideTrab>`;

    // infoContr - Informações do contrato
    xml += `
    <infoContr>
      <tpContr>${infoContr?.tpContr || ''}</tpContr>
      <indContr>${infoContr?.indContr || ''}</indContr>
${infoContr?.dtAdmOrig ? `      <dtAdmOrig>${infoContr.dtAdmOrig}</dtAdmOrig>\n` : ''}\
${infoContr?.indReint ? `      <indReint>${infoContr.indReint}</indReint>\n` : ''}\
${infoContr?.indCateg ? `      <indCateg>${infoContr.indCateg}</indCateg>\n` : ''}\
${infoContr?.indNatAtiv ? `      <indNatAtiv>${infoContr.indNatAtiv}</indNatAtiv>\n` : ''}\
${infoContr?.indMotDeslig ? `      <indMotDeslig>${infoContr.indMotDeslig}</indMotDeslig>\n` : ''}\
${infoContr?.matricula ? `      <matricula>${escapeXml(infoContr.matricula)}</matricula>\n` : ''}\
      <codCateg>${infoContr?.codCateg || ''}</codCateg>
${infoContr?.dtInicio ? `      <dtInicio>${infoContr.dtInicio}</dtInicio>\n` : ''}`;

    // infoCompl - Obrigatório quando indContr = N
    if (infoContr?.indContr === 'N' && infoContr?.infoCompl) {
      const compl = infoContr.infoCompl;
      xml += `      <infoCompl>
${compl.codCBO ? `        <codCBO>${compl.codCBO}</codCBO>\n` : ''}\
${compl.natAtividade ? `        <natAtividade>${compl.natAtividade}</natAtividade>\n` : ''}`;
      
      // remuneracao[]
      if (compl.remuneracao && compl.remuneracao.length > 0) {
        compl.remuneracao.forEach(rem => {
          xml += `        <remuneracao>
          <dtRemun>${rem.dtRemun || ''}</dtRemun>
          <vrSalFx>${formatMoney(rem.vrSalFx)}</vrSalFx>
          <undSalFixo>${rem.undSalFixo || '5'}</undSalFixo>
${rem.dscSalVar ? `          <dscSalVar>${escapeXml(rem.dscSalVar)}</dscSalVar>\n` : ''}\
        </remuneracao>\n`;
        });
      }
      
      // infoVinc
      if (compl.infoVinc && infoContr?.tpContr !== '6') {
        const vinc = compl.infoVinc;
        xml += `        <infoVinc>
${vinc.tpRegTrab ? `          <tpRegTrab>${vinc.tpRegTrab}</tpRegTrab>\n` : ''}\
${vinc.tpRegPrev ? `          <tpRegPrev>${vinc.tpRegPrev}</tpRegPrev>\n` : ''}\
${vinc.dtAdm ? `          <dtAdm>${vinc.dtAdm}</dtAdm>\n` : ''}\
${vinc.tmpParc ? `          <tmpParc>${vinc.tmpParc}</tmpParc>\n` : ''}`;
        
        // duracao
        if (vinc.duracao && vinc.duracao.tpContr) {
          xml += `          <duracao>
            <tpContr>${vinc.duracao.tpContr}</tpContr>
${vinc.duracao.tpContr === '2' && vinc.duracao.dtTerm ? `            <dtTerm>${vinc.duracao.dtTerm}</dtTerm>\n` : ''}\
${vinc.duracao.clauAssec ? `            <clauAssec>${vinc.duracao.clauAssec}</clauAssec>\n` : ''}\
          </duracao>\n`;
        }
        
        // infoDeslig
        if (vinc.infoDeslig && vinc.infoDeslig.dtDeslig) {
          const desl = vinc.infoDeslig;
          xml += `          <infoDeslig>
            <dtDeslig>${desl.dtDeslig}</dtDeslig>
${desl.mtvDeslig ? `            <mtvDeslig>${desl.mtvDeslig}</mtvDeslig>\n` : ''}\
${desl.dtProjFimAPI ? `            <dtProjFimAPI>${desl.dtProjFimAPI}</dtProjFimAPI>\n` : ''}\
${desl.pensAlim ? `            <pensAlim>${desl.pensAlim}</pensAlim>\n` : ''}\
${desl.percAliment ? `            <percAliment>${formatMoney(desl.percAliment)}</percAliment>\n` : ''}\
${desl.vrAlim ? `            <vrAlim>${formatMoney(desl.vrAlim)}</vrAlim>\n` : ''}\
          </infoDeslig>\n`;
        }
        
        xml += `        </infoVinc>\n`;
      }
      
      xml += `      </infoCompl>\n`;
    }

    // mudCategAtiv - Se indCateg=S ou indNatAtiv=S
    if ((infoContr?.indCateg === 'S' || infoContr?.indNatAtiv === 'S') && 
        infoContr?.mudCategAtiv && infoContr.mudCategAtiv.length > 0) {
      infoContr.mudCategAtiv.forEach(mud => {
        xml += `      <mudCategAtiv>
        <codCateg>${mud.codCateg || ''}</codCateg>
        <natAtividade>${mud.natAtividade || ''}</natAtividade>
        <dtMudCategAtiv>${mud.dtMudCategAtiv || ''}</dtMudCategAtiv>
      </mudCategAtiv>\n`;
      });
    }

    // unicContr - Se tpContr=9 (Unicidade contratual)
    if (infoContr?.tpContr === '9' && infoContr?.unicContr && infoContr.unicContr.length > 0) {
      infoContr.unicContr.forEach(unic => {
        xml += `      <unicContr>
        <matUnic>${escapeXml(unic.matUnic)}</matUnic>
        <codCateg>${unic.codCateg || ''}</codCateg>
        <dtInicio>${unic.dtInicio || ''}</dtInicio>
      </unicContr>\n`;
      });
    }

    // ideEstab - Identificação do estabelecimento
    const estab = infoContr?.ideEstab || {};
    const infoVlr = estab.infoVlr || {};
    
    xml += `      <ideEstab>
        <tpInsc>${estab.tpInsc || '1'}</tpInsc>
        <nrInsc>${onlyNumbers(estab.nrInsc || ideEmpregador?.nrInsc)}</nrInsc>
        <infoVlr>
          <compIni>${infoVlr.compIni || ''}</compIni>
          <compFim>${infoVlr.compFim || ''}</compFim>
          <indReperc>${infoVlr.indReperc || ''}</indReperc>
${infoVlr.indenSD ? `          <indenSD>${infoVlr.indenSD}</indenSD>\n` : ''}\
${infoVlr.indenAbono ? `          <indenAbono>${infoVlr.indenAbono}</indenAbono>\n` : ''}`;

    // abono[] (se indenAbono = S)
    if (infoVlr.indenAbono === 'S' && infoVlr.abono && infoVlr.abono.length > 0) {
      infoVlr.abono.forEach(ab => {
        xml += `          <abono>
            <anoBase>${ab.anoBase || ''}</anoBase>
          </abono>\n`;
      });
    }

    // idePeriodo[] - Obrigatório quando indReperc = 1 ou 5
    if (['1', '5'].includes(infoVlr.indReperc) && infoVlr.idePeriodo && infoVlr.idePeriodo.length > 0) {
      infoVlr.idePeriodo.forEach(periodo => {
        xml += `          <idePeriodo>
            <perRef>${periodo.perRef || ''}</perRef>
            <baseCalculo>
              <vrBcCpMensal>${formatMoney(periodo.baseCalculo?.vrBcCpMensal)}</vrBcCpMensal>
${periodo.baseCalculo?.vrBcCp13 ? `              <vrBcCp13>${formatMoney(periodo.baseCalculo.vrBcCp13)}</vrBcCp13>\n` : ''}\
              <infoAgNocivo>
                <grauExp>${periodo.baseCalculo?.infoAgNocivo?.grauExp || '1'}</grauExp>
              </infoAgNocivo>
            </baseCalculo>`;
        
        // infoFGTS (opcional)
        if (periodo.infoFGTS) {
          xml += `
            <infoFGTS>
${periodo.infoFGTS.vrBcFGTSProcTrab ? `              <vrBcFGTSProcTrab>${formatMoney(periodo.infoFGTS.vrBcFGTSProcTrab)}</vrBcFGTSProcTrab>\n` : ''}\
${periodo.infoFGTS.vrBcFGTSSefip ? `              <vrBcFGTSSefip>${formatMoney(periodo.infoFGTS.vrBcFGTSSefip)}</vrBcFGTSSefip>\n` : ''}\
${periodo.infoFGTS.vrBcFGTSDecAnt ? `              <vrBcFGTSDecAnt>${formatMoney(periodo.infoFGTS.vrBcFGTSDecAnt)}</vrBcFGTSDecAnt>\n` : ''}\
            </infoFGTS>`;
        }
        
        // baseMudCateg (se indCateg=S)
        if (periodo.baseMudCateg && periodo.baseMudCateg.codCateg) {
          xml += `
            <baseMudCateg>
              <codCateg>${periodo.baseMudCateg.codCateg}</codCateg>
              <vrBcCPrev>${formatMoney(periodo.baseMudCateg.vrBcCPrev)}</vrBcCPrev>
            </baseMudCateg>`;
        }
        
        // infoInterm (se codCateg=111 - intermitente)
        if (periodo.infoInterm && periodo.infoInterm.length > 0) {
          periodo.infoInterm.forEach(interm => {
            xml += `
            <infoInterm>
              <dia>${interm.dia || ''}</dia>
${interm.hrsTrab ? `              <hrsTrab>${interm.hrsTrab}</hrsTrab>\n` : ''}\
            </infoInterm>`;
          });
        }
        
        xml += `
          </idePeriodo>\n`;
      });
    }

    xml += `        </infoVlr>
      </ideEstab>
    </infoContr>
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
