import React, { useState, useEffect, memo } from 'react';
import axios from 'axios';
import './App.css';
import eSocialLogo from './image2.png';
import ReposWebService from './components/ReposWebService';
import logger from './utils/logger';

// Helper functions for formatting data between frontend and backend
const toCurrency = (num) => {
    if (num === null || num === undefined || num === '') return '';
    const value = parseFloat(num).toFixed(2);
    const [integerPart, decimalPart] = value.split('.');
    const formattedIntegerPart = integerPart.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    return `${formattedIntegerPart},${decimalPart}`;
};

const toMonthYearString = (dateStr) => {
    if (!dateStr) return '';
    try {
        const dateObj = new Date(dateStr); // Use dateStr directly, as it should be ISO format
        if (isNaN(dateObj.getTime())) {
            return '';
        }
        const month = String(dateObj.getUTCMonth() + 1).padStart(2, '0');
        const year = dateObj.getUTCFullYear();
        return `${month}/${year}`;
    } catch (e) {
        return '';
    }
};

const toDateString = (dateStr) => {
    if (!dateStr) return '';
    try {
        const dateObj = new Date(dateStr); // Use dateStr directly, as it should be ISO format
        if (isNaN(dateObj.getTime())) {
            return '';
        }
        const day = String(dateObj.getUTCDate()).padStart(2, '0');
        const month = String(dateObj.getUTCMonth() + 1).padStart(2, '0');
        const year = dateObj.getUTCFullYear();
        return `${day}/${month}/${year}`;
    } catch (e) {
        return '';
    }
};

const formatCPF = (cpf) => {
    const cleaned = ('' + cpf).replace(/\D/g, '');
    const match = cleaned.match(/^(\d{0,3})(\d{0,3})(\d{0,3})(\d{0,2})$/);
    if (!match) return cpf;
    return !match[2] ? match[1] :
        match[1] + '.' + match[2] + (match[3] ? '.' + match[3] : '') + (match[4] ? '-' + match[4] : '');
};

// Função para validar CPF
const validateCPF = (cpf) => {
    const cleaned = ('' + cpf).replace(/\D/g, '');
    
    if (cleaned.length !== 11) {
        return { valid: false, message: 'CPF deve ter 11 dígitos' };
    }
    
    // Eliminar CPFs inválidos conhecidos
    if (/^(\d)\1{10}$/.test(cleaned)) {
        return { valid: false, message: 'CPF inválido' };
    }
    
    // Validar primeiro dígito verificador
    let soma = 0;
    for (let i = 0; i < 9; i++) {
        soma += parseInt(cleaned.charAt(i)) * (10 - i);
    }
    let resto = 11 - (soma % 11);
    let digitoVerificador1 = resto === 10 || resto === 11 ? 0 : resto;
    
    if (digitoVerificador1 !== parseInt(cleaned.charAt(9))) {
        return { valid: false, message: 'CPF inválido' };
    }
    
    // Validar segundo dígito verificador
    soma = 0;
    for (let i = 0; i < 10; i++) {
        soma += parseInt(cleaned.charAt(i)) * (11 - i);
    }
    resto = 11 - (soma % 11);
    let digitoVerificador2 = resto === 10 || resto === 11 ? 0 : resto;
    
    if (digitoVerificador2 !== parseInt(cleaned.charAt(10))) {
        return { valid: false, message: 'CPF inválido' };
    }
    
    return { valid: true, message: '' };
};

// Função para validar CNPJ
const validateCNPJ = (cnpj) => {
    const cleaned = ('' + cnpj).replace(/\D/g, '');
    
    if (cleaned.length !== 14) {
        return { valid: false, message: 'CNPJ deve ter 14 dígitos' };
    }
    
    // Eliminar CNPJs inválidos conhecidos
    if (/^(\d)\1{13}$/.test(cleaned)) {
        return { valid: false, message: 'CNPJ inválido' };
    }
    
    // Validar primeiro dígito verificador
    let tamanho = cleaned.length - 2;
    let numeros = cleaned.substring(0, tamanho);
    const digitos = cleaned.substring(tamanho);
    let soma = 0;
    let pos = tamanho - 7;
    
    for (let i = tamanho; i >= 1; i--) {
        soma += numeros.charAt(tamanho - i) * pos--;
        if (pos < 2) pos = 9;
    }
    
    let resultado = soma % 11 < 2 ? 0 : 11 - (soma % 11);
    if (resultado !== parseInt(digitos.charAt(0))) {
        return { valid: false, message: 'CNPJ inválido' };
    }
    
    // Validar segundo dígito verificador
    tamanho = tamanho + 1;
    numeros = cleaned.substring(0, tamanho);
    soma = 0;
    pos = tamanho - 7;
    
    for (let i = tamanho; i >= 1; i--) {
        soma += numeros.charAt(tamanho - i) * pos--;
        if (pos < 2) pos = 9;
    }
    
    resultado = soma % 11 < 2 ? 0 : 11 - (soma % 11);
    if (resultado !== parseInt(digitos.charAt(1))) {
        return { valid: false, message: 'CNPJ inválido' };
    }
    
    return { valid: true, message: '' };
};

const formatBackendData = (data) => {
    const s = (val) => val || '';
    const n = (val) => val === null || val === undefined ? '' : String(val);
    const c = (val) => toCurrency(val);
    const d = (val) => toDateString(val);

    const emptyForm = {
        ideEmpregador: { tplnsc: '', nrinsc: '', codCNAE: '', natJur: '', fae_id: '' },
        evtContProc: { tpProc: '', nrProcTrab: '', perApurPgto: '', ideSeqProc: '', obs: '', perprocini: '', perprocfim: '' },
        ideTrab: { cpfTrab: '', observacao: '' },
        calculoTributos: [],
        infoCRIRRF: [{ tpCR: '', vrCR: '', vrCR13: '' }],
        infoIR: [{ vrRendTrib: '', vrRendTrib13: '', vrRendMoleGrave: '', vrRendMoleGrave13: '', vrRendIsen65: '', vrRendIsen65Dec: '', vrPrevOficial: '', vrPrevOficial13: '', vrJurosMora: '', vrJurosMora13: '', vlrRendIsenNTrib: '', descRedimentolsenNTrib: '' }],
        infoRRA: { descRRA: '', qtdMesesRRA: '' },
        despProcJud: { vlrDespCustas: '', vlrDespAdvogados: '' },
        ideAdv: { tplnsc: '', nrlnsc: '', vlrAdv: '' },
        rendIsen0561: { vlrDiarias: '', vlrAjudaCusto: '', vlrindResContrato: '', vlrAbonoPec: '', vlrAuxMoradia: '' },
        dedDepen: [{ tpRend: '', cpfDep: '', vlrDeducao: '' }],
        penAlim: [{ tpRend: '', cpfDep: '', vlrPensao: '' }],
        infoProcRet: { tpProcRet: '', nrProcRet: '', codSusp: '' },
        infoValores: { indApuracao: '', vlrNRetido: '', vlrDepJud: '', vlrCmpAnoCal: '', vlrCmpAnoAnt: '', vlrRendSusp: '' },
        dedSusp: [],
        benefPen: [],
        infoIRComplem: { dtLaudo: '', infoDep: [] },
        parcelamentos: [] 
    };

    if (!data) return emptyForm;

    // Processar arrays de IR
    const infoCRIRRFArray = [];
    const infoIRArray = [];
    const dedDepenArray = [];
    const penAlimArray = [];

    // Se houver códigos de receita, processar cada um
    if (data.infoCRIRRFs && data.infoCRIRRFs.length > 0) {
        data.infoCRIRRFs.forEach(crirrf => {
            // infoCRIRRF
            infoCRIRRFArray.push({
                tpCR: n(crirrf.tpCR),
                vrCR: c(crirrf.vrCR),
                vrCR13: c(crirrf.vrCR13),
            });

            // infoIR
            const infoIR = crirrf.infoIR || {};
            infoIRArray.push({
                vrRendTrib: c(infoIR.vrRendTrib),
                vrRendTrib13: c(infoIR.vrRendTrib13),
                vrRendMoleGrave: c(infoIR.vrRendMoleGrave),
                vrRendMoleGrave13: c(infoIR.vrRendMoleGrave13),
                vrRendIsen65: c(infoIR.vrRendIsen65),
                vrRendIsen65Dec: c(infoIR.vrRendIsen65Dec),
                vrPrevOficial: c(infoIR.vrPrevOficial),
                vrPrevOficial13: c(infoIR.vrPrevOficial13),
                vrJurosMora: c(infoIR.vrJurosMora),
                vrJurosMora13: c(infoIR.vrJurosMora13),
                vlrRendIsenNTrib: c(infoIR.vlrRendIsenNTrib),
                descRedimentolsenNTrib: s(infoIR.descRedimentolsenNTrib),
                vlrDiarias: c(infoIR.rendIsen0561?.vlrDiarias),
                vlrAjudaCusto: c(infoIR.rendIsen0561?.vlrAjudaCusto),
                vlrindResContrato: c(infoIR.rendIsen0561?.vlrindResContrato),
                vlrAbonoPec: c(infoIR.rendIsen0561?.vlrAbonoPec),
                vlrAuxMoradia: c(infoIR.rendIsen0561?.vlrAuxMoradia),
            });

            // dedDepen - só adiciona se existir
            if (crirrf.dedDepen && crirrf.dedDepen.cpfDep) {
                dedDepenArray.push({
                    tpRend: n(crirrf.dedDepen.tpRend),
                    cpfDep: formatCPF(s(crirrf.dedDepen.cpfDep)),
                    vlrDeducao: c(crirrf.dedDepen.vlrDeducao),
                });
            } else {
                // Adiciona objeto vazio para manter sincronização de índices
                dedDepenArray.push({
                    tpRend: '',
                    cpfDep: '',
                    vlrDeducao: '',
                });
            }

            // penAlim - só adiciona se existir
            if (crirrf.penAlim && crirrf.penAlim.cpfDep) {
                penAlimArray.push({
                    tpRend: n(crirrf.penAlim.tpRend),
                    cpfDep: formatCPF(s(crirrf.penAlim.cpfDep)),
                    vlrPensao: c(crirrf.penAlim.vlrPensao),
                });
            } else {
                // Adiciona objeto vazio para manter sincronização de índices
                penAlimArray.push({
                    tpRend: '',
                    cpfDep: '',
                    vlrPensao: '',
                });
            }
        });
    }

    // Pegar dados do primeiro código para infoRRA, ideAdv, infoProcRet (dados gerais)
    const firstCRIRRF = data.infoCRIRRFs && data.infoCRIRRFs.length > 0 ? data.infoCRIRRFs[0] : {};
    const infoRRA = firstCRIRRF.infoRRA || {};
    const despProcJud = infoRRA.despProcJud || {};
    const ideAdv = infoRRA.ideAdv && infoRRA.ideAdv.length > 0 ? infoRRA.ideAdv[0] : {};
    const infoProcRet = firstCRIRRF.infoProcRet || {};
    const infoValores = infoProcRet.infoValores || {};
    const infoIRComplem = data.infoIRComplem || emptyForm.infoIRComplem;

    return {
        ideEmpregador: {
            tplnsc: n(data.evtContProc?.ideEmpregador?.tplnsc),
            nrinsc: s(data.evtContProc?.ideEmpregador?.nrinsc),
            codCNAE: s(data.evtContProc?.ideEmpregador?.codCNAE),
            natJur: s(data.evtContProc?.ideEmpregador?.natJur),
			fae_id: s(data.evtContProc?.ideEmpregador?.fae_id),
        },
        evtContProc: {
            tpProc: n(data.evtContProc?.tpProc),
            nrProcTrab: s(data.evtContProc?.nrProcTrab),
            perApurPgto: s(data.evtContProc?.perApurPgto),
            ideSeqProc: s(data.evtContProc?.ideSeqProc),
            obs: s(data.evtContProc?.obs),
            perprocini: s(data.evtContProc?.perprocini),
            perprocfim: s(data.evtContProc?.perprocfim),
        },
        ideTrab: {
            cpfTrab: formatCPF(s(data.cpfTrab)),
            observacao: s(data.observacao),
            has_installment: data.has_installment || false,
            installment_type: s(data.installment_type),
            num_installments: data.num_installments || null,
            manual_entry_mode: s(data.manual_entry_mode),
        },
        calculoTributos: (data.calcTribs || []).map(calc => ({
            perRef: s(calc.perRef),
            vrBcCpMensal: c(calc.vrBcCpMensal),
            vrinss: c(calc.vrinss),
			vrBcCp13: c(calc.vrBcCp13),
			vrinss13: c(calc.vrinss13),
			
            infoCRContrib: (calc.infoCRContrib || []).map(contrib => ({
                tpCR: n(contrib.tpCR),
                vrCR: c(contrib.vrCR),
                descrRec: s(contrib.descrRec),
            })),
        })),
        infoCRIRRF: infoCRIRRFArray,
        infoIR: infoIRArray,
        infoRRA: {
            descRRA: s(infoRRA.descRRA),
            qtdMesesRRA: n(infoRRA.qtdMesesRRA),
        },
        despProcJud: {
            vlrDespCustas: c(despProcJud.vlrDespCustas),
            vlrDespAdvogados: c(despProcJud.vlrDespAdvogados),
        },
        ideAdv: {
            tplnsc: n(ideAdv.tplnsc),
            nrlnsc: s(ideAdv.nrlnsc),
            vlrAdv: c(ideAdv.vlrAdv),
        },
        rendIsen0561: {
            vlrDiarias: c(firstCRIRRF.infoIR?.rendIsen0561?.vlrDiarias),
            vlrAjudaCusto: c(firstCRIRRF.infoIR?.rendIsen0561?.vlrAjudaCusto),
            vlrindResContrato: c(firstCRIRRF.infoIR?.rendIsen0561?.vlrindResContrato),
            vlrAbonoPec: c(firstCRIRRF.infoIR?.rendIsen0561?.vlrAbonoPec),
            vlrAuxMoradia: c(firstCRIRRF.infoIR?.rendIsen0561?.vlrAuxMoradia),
        },
        dedDepen: dedDepenArray,
        penAlim: penAlimArray,
        infoProcRet: {
            tpProcRet: n(infoProcRet.tpProcRet),
            nrProcRet: s(infoProcRet.nrProcRet),
            codSusp: s(infoProcRet.codSusp),
        },
        infoValores: {
            indApuracao: n(infoValores.indApuracao),
            vlrNRetido: c(infoValores.vlrNRetido),
            vlrDepJud: c(infoValores.vlrDepJud),
            vlrCmpAnoCal: c(infoValores.vlrCmpAnoCal),
            vlrCmpAnoAnt: c(infoValores.vlrCmpAnoAnt),
            vlrRendSusp: c(infoValores.vlrRendSusp),
        },
        dedSusp: (infoValores.dedSusp || []).map(d => ({
            indTpDeducao: n(d.indTpDeducao),
            vlrDedSusp: c(d.vlrDedSusp),
//            codSusp: s(d.codSusp),
        })),
        benefPen: ((infoValores.dedSusp || []).flatMap(d => d.benefPen || [])).map(b => ({
            cpfDep: formatCPF(s(b.cpfDep)),
            vlrDepenSusp: c(b.vlrDepenSusp),
//            codSusp: s(b.codSusp),
        })),
        infoIRComplem: {
             dtLaudo: d(infoIRComplem.dtLaudo),
             infoDep: (infoIRComplem.infoDep || []).map(dep => ({
                cpfDep: formatCPF(s(dep.cpfDep)),
                dtNascto: d(dep.dtNascto),
                nome: s(dep.nome),
                depIRRF: s(dep.depIRRF),
                tpDep: n(dep.tpDep),
                descrDep: s(dep.descrDep),
            })),
        },
        parcelamentos: (data.parcelamentos || []).map(parcela => ({
            parcela: parcela.parcela,
            mesano_pagto: parcela.mesano_pagto,
            cpf: parcela.cpf,
            proceso: parcela.proceso,
            periodo: parcela.periodo,
            basecal: parcela.basecal,
            basecaldec: parcela.basecaldec,
            insscal: parcela.insscal,
            inssdec: parcela.inssdec,
            insstotal: parcela.insstotal,
            codreceitainss: parcela.codreceitainss,
            gilrat: parcela.gilrat,
            codreceitagilrat: parcela.codreceitagilrat,
            contribpatronal: parcela.contribpatronal,
            contribpatrondecreceita: parcela.contribpatrondecreceita,
            saleduc: parcela.saleduc,
            saleducreceita: parcela.saleducreceita,
            incra: parcela.incra,
            incrareceita: parcela.incrareceita,
            senai: parcela.senai,
            senaireceita: parcela.senaireceita,
            sesi: parcela.sesi,
            sesireceita: parcela.sesireceita,
            sebrae: parcela.sebrae,
            sebraireceita: parcela.sebraireceita,
            senac: parcela.senac,
            senacreceita: parcela.senacreceita,
            sesc: parcela.sesc,
            sescreceita: parcela.sescreceita,
            dpc: parcela.dpc,
            dpcreceita: parcela.dpc_receita, // Corrigido aqui
            fundaerov: parcela.fundaerov,
            fundaerocreceita: parcela.fundaerocreceita,
            sest: parcela.sest,
            sestreceita: parcela.sestreceita,
            senat: parcela.senat,
            senatreceita: parcela.senatreceita,
            senar: parcela.senar,
            senarreceita: parcela.senarreceita,
            sescoop: parcela.sescoop,
            sescoopreceita: parcela.sescoopreceita,
        })),
    };
};

// Context to control whether the form is editable
const FormEditContext = React.createContext(true);

const InputField = React.forwardRef(({ label, name, value, onChange, section, index, subindex, containerClassName, error, onBlur, required, ...props }, ref) => {
    const isEditable = React.useContext(FormEditContext);
    return (
        <div className={`form-group ${containerClassName || ''} ${error ? 'has-error' : ''}`} title={error || ''}>
            <label>
                {label}
                {required && <span className="required-asterisk" style={{ color: 'red', marginLeft: '4px' }}>*</span>}
            </label>
            <input 
                ref={ref} 
                name={name} 
                value={value || ''} 
                onChange={onChange} 
                data-section={section} 
                data-index={index} 
                data-subindex={subindex} 
                onBlur={onBlur} 
                disabled={!isEditable}
                style={error ? { borderColor: '#e74c3c', boxShadow: '0 0 5px rgba(231, 76, 60, 0.5)' } : {}}
                {...props} 
            />
        </div>
    );
});

const SelectField = memo(({ label, name, value, onChange, section, index, children, error, required, ...props }) => {
    const isEditable = React.useContext(FormEditContext);
    return (
        <div className={`form-group ${error ? 'has-error' : ''}`} title={error || ''}>
            <label>
                {label}
                {required && <span className="required-asterisk" style={{ color: 'red', marginLeft: '4px' }}>*</span>}
            </label>
            <select 
                name={name} 
                value={value || ''} 
                onChange={onChange} 
                data-section={section} 
                data-index={index} 
                disabled={!isEditable}
                style={error ? { borderColor: '#e74c3c', boxShadow: '0 0 5px rgba(231, 76, 60, 0.5)' } : {}}
                {...props}
            >
                {children}
            </select>
        </div>
    );
});

const TextAreaField = memo(({ label, name, value, onChange, section, index, containerStyle, error, onBlur, ...props }) => {
    const textAreaRef = React.useRef(null);

    useEffect(() => {
        if (textAreaRef.current) {
            textAreaRef.current.style.height = 'auto';
            textAreaRef.current.style.height = textAreaRef.current.scrollHeight + 'px';
        }
    }, [value]);

    return (
        <div className="form-group" style={containerStyle}>
            <label>{label}</label>
            <textarea
                ref={textAreaRef}
                name={name}
                value={value || ''}
                onChange={onChange}
                data-section={section}
                data-index={index}
                onBlur={onBlur}
                style={{ overflowY: 'hidden' }}
                disabled={!React.useContext(FormEditContext)}
                {...props}
            />
            {error && <div className="error-message">{error}</div>}
        </div>
    );
});

const ResultadosModal = ({ data, onClose, title, logs }) => {
    const exportToTXT = () => {
        let txtContent = '=' + '='.repeat(78) + '\n';
        txtContent += 'RELATÓRIO DE CÁLCULO TRIBUTÁRIO\n';
        txtContent += 'Data: ' + new Date().toLocaleString('pt-BR') + '\n';
        txtContent += '=' + '='.repeat(78) + '\n\n';
        
        // Adicionar dados da tabela
        data.forEach((record, idx) => {
            const periodoStr = record.periodo ? 
                (typeof record.periodo === 'string' ? record.periodo : 
                 record.periodo.toLocaleString ? record.periodo.toLocaleString('pt-BR').substring(0, 7) : 
                 String(record.periodo)) : 'N/A';
            
            txtContent += `PERÍODO ${idx + 1}: ${periodoStr}\n`;
            txtContent += '-'.repeat(80) + '\n';
            Object.entries(record).forEach(([key, value]) => {
                if (value && value !== '' && value !== '0' && value !== 0) {
                    txtContent += `${key}: ${value}\n`;
                }
            });
            txtContent += '\n';
        });
        
        // Adicionar logs
        if (logs && logs.length > 0) {
            txtContent += '\n' + '='.repeat(80) + '\n';
            txtContent += 'LOGS DETALHADOS DO CÁLCULO\n';
            txtContent += '-'.repeat(80) + '\n';
            txtContent += logs.join('\n');
        }
        
        const blob = new Blob([txtContent], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `calculo_tributos_${new Date().toISOString().slice(0,10)}.txt`;
        link.click();
        URL.revokeObjectURL(url);
    };
    
    const exportToXLSX = () => {
        // Criar CSV (compatível com Excel)
        let csvContent = 'sep=,\n'; // Força Excel a usar vírgula como separador
        
        // Cabeçalho
        const headers = Object.keys(data[0] || {});
        csvContent += headers.join(',') + '\n';
        
        // Dados
        data.forEach(record => {
            const row = headers.map(header => {
                const value = record[header];
                if (value === null || value === undefined) return '';
                // Escapar vírgulas e aspas
                const strValue = String(value).replace(/"/g, '""');
                return `"${strValue}"`;
            });
            csvContent += row.join(',') + '\n';
        });
        
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `calculo_tributos_${new Date().toISOString().slice(0,10)}.csv`;
        link.click();
        URL.revokeObjectURL(url);
    };
    
    if (!data || data.length === 0) {
        return (
            <div className="modal-overlay">
                <div className="modal-content">
                    <h2>{title}</h2>
                    <button onClick={onClose} className="modal-close-button">Fechar</button>
                    <div className="modal-body">
                        <p>Nenhum dado para exibir.</p>
                    </div>
                </div>
            </div>
        );
    }

    const formatCurrency = (value) => {
        const num = parseFloat(value);
        if (isNaN(num)) return value;
        return num.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
    };

    const getVisibleColumns = (records) => {
        const allColumns = [
            { key: 'periodo', label: 'Período', format: (val) => toMonthYearString(val) },
            { key: 'codfpas', label: 'FPAS' },
            { key: 'cod_terc', label: 'Cód. Terceiros' },
            { key: 'basecal', label: 'Base Cálculo Mensal', format: formatCurrency },
            { key: 'basecaldec', label: 'Base Cálculo 13º', format: formatCurrency },
            { key: 'insscal', label: 'INSS Mensal', format: formatCurrency },
            { key: 'inssdec', label: 'INSS 13º', format: formatCurrency },
            { key: 'insstotal', label: 'INSS Total', format: formatCurrency },
            { key: 'codreceitainss', label: 'Cod. Receita INSS' },
            { key: 'gilrat', label: 'GILRAT', format: formatCurrency },
            { key: 'codreceitagilrat', label: 'Cod. Receita GILRAT' },
            { key: 'contribpatronal', label: 'Contrib. Patronal', format: formatCurrency },
            { key: 'contribpatrondecreceita', label: 'Cod. Receita Patronal' },
            { key: 'saleduc', label: 'Salário-Educação', format: formatCurrency },
            { key: 'saleducreceita', label: 'Cod. Receita Salário-Educ.' },
            { key: 'incra', label: 'Incra', format: formatCurrency },
            { key: 'incrareceita', label: 'Cod. Receita Incra' },
            { key: 'senai', label: 'SENAI', format: formatCurrency },
            { key: 'senaireceita', label: 'Cod. Receita SENAI' },
            { key: 'sesi', label: 'SESI', format: formatCurrency },
            { key: 'sesireceita', label: 'Cod. Receita SESI' },
            { key: 'sebrae', label: 'SEBRAE', format: formatCurrency },
            { key: 'sebraireceita', label: 'Cod. Receita SEBRAE' },
            { key: 'senac', label: 'SENAC', format: formatCurrency },
            { key: 'senacreceita', label: 'Cod. Receita SENAC' },
            { key: 'sesc', label: 'SESC', format: formatCurrency },
            { key: 'sescreceita', 'label': 'Cod. Receita SESC' },
            { key: 'dpc', label: 'DPC', format: formatCurrency },
            { key: 'dpcreceita', label: 'Cod. Receita DPC' },
            { key: 'fundaerov', label: 'Fundaerov', format: formatCurrency },
            { key: 'fundaerocreceita', label: 'Cod. Receita Fundaerov' },
            { key: 'sest', label: 'SEST', format: formatCurrency },
            { key: 'sestreceita', label: 'Cod. Receita SEST' },
            { key: 'senat', label: 'SENAT', format: formatCurrency },
            { key: 'senatreceita', label: 'Cod. Receita SENAT' },
            { key: 'senar', label: 'SENAR', format: formatCurrency },
            { key: 'senarreceita', label: 'Cod. Receita SENAR' },
            { key: 'sescoop', label: 'SESCOOP', format: formatCurrency },
            { key: 'sescoopreceita', label: 'Cod. Receita SESCOOP' } // Vírgula removida aqui
        ];

        // Mapeamento de códigos de receita para suas colunas de valor correspondentes
        const receitaToValorMap = {
            'codreceitainss': 'insstotal',
            'codreceitagilrat': 'gilrat',
            'contribpatrondecreceita': 'contribpatronal',
            'saleducreceita': 'saleduc',
            'incrareceita': 'incra',
            'senaireceita': 'senai',
            'sesireceita': 'sesi',
            'sebraireceita': 'sebrae',
            'senacreceita': 'senac',
            'sescreceita': 'sesc',
            'dpcreceita': 'dpc',
            'fundaerocreceita': 'fundaerov',
            'sestreceita': 'sest',
            'senatreceita': 'senat',
            'senarreceita': 'senar',
            'sescoopreceita': 'sescoop'
        };

        const visibleKeys = new Set(['periodo', 'codfpas', 'cod_terc']);
        if (records && records.length > 0) {
            records.forEach(record => {
                for (const col of allColumns) {
                    const value = record[col.key];
                    
                    // Se for uma coluna de código de receita, verificar se a coluna de valor correspondente existe
                    if (receitaToValorMap[col.key]) {
                        const valorKey = receitaToValorMap[col.key];
                        const valorValue = record[valorKey];
                        
                        // Só adiciona o código de receita se houver valor monetário correspondente
                        if (valorValue && typeof valorValue === 'number' && valorValue > 0) {
                            visibleKeys.add(col.key);
                        } else if (valorValue && typeof valorValue === 'string') {
                            const numericValue = parseFloat(String(valorValue).replace(/\./g, '').replace(',', '.'));
                            if (!isNaN(numericValue) && numericValue > 0) {
                                visibleKeys.add(col.key);
                            }
                        }
                    } else {
                        // Para colunas normais (não códigos de receita), manter lógica original
                        if (typeof value === 'number' && value > 0) {
                            visibleKeys.add(col.key);
                        } else if (typeof value === 'string' && value.trim() !== '') {
                            const numericValue = parseFloat(String(value).replace(/\./g, '').replace(',', '.'));
                            if (!isNaN(numericValue) && numericValue > 0) {
                                visibleKeys.add(col.key);
                            } else if (isNaN(numericValue)) {
                                visibleKeys.add(col.key);
                            }
                        }
                    }
                }
            });
        }
        return allColumns.filter(col => visibleKeys.has(col.key));
    };

    const visibleColumns = getVisibleColumns(data);

    return (
        <div className="modal-overlay">
            <div className="modal-content" style={{ maxWidth: '95vw', width: '1400px', maxHeight: '85vh', overflowY: 'auto' }}>
                <h2>{title}</h2>
                <div style={{ display: 'flex', gap: '10px', marginBottom: '15px' }}>
                    <button onClick={onClose} className="modal-close-button" style={{ position: 'relative', top: 'auto', right: 'auto' }}>
                        Fechar
                    </button>
                    <button 
                        onClick={exportToTXT} 
                        className="gradient-button"
                        style={{ padding: '8px 16px', fontSize: '14px' }}
                    >
                        📄 Exportar TXT
                    </button>
                    <button 
                        onClick={exportToXLSX} 
                        className="gradient-button"
                        style={{ padding: '8px 16px', fontSize: '14px' }}
                    >
                        📊 Exportar Excel
                    </button>
                </div>
                <div className="modal-body">
                    <table>
                        <thead>
                            <tr>
                                {visibleColumns.map(col => <th key={col.key}>{col.label}</th>)}
                            </tr>
                        </thead>
                        <tbody>
                            {data.map((record, index) => (
                                <tr key={index}>
                                    {visibleColumns.map(col => (
                                        <td key={col.key}>
                                            {col.format ? col.format(record[col.key]) : record[col.key]}
                                        </td>
                                    ))}
                                </tr>
                            ))}
                        </tbody>
                    </table>
                    
                    {/* Seção de Logs Detalhados */}
                    {logs && logs.length > 0 && (
                        <div style={{ 
                            marginTop: '30px', 
                            padding: '15px', 
                            border: '2px solid #2196F3', 
                            borderRadius: '8px',
                            backgroundColor: '#f8f9fa'
                        }}>
                            <h3 style={{ 
                                marginBottom: '15px', 
                                color: '#2196F3',
                                borderBottom: '1px solid #ddd',
                                paddingBottom: '8px'
                            }}>
                                📋 Logs Detalhados do Cálculo
                            </h3>
                            <div style={{
                                maxHeight: '400px',
                                overflowY: 'auto',
                                backgroundColor: '#1e1e1e',
                                color: '#d4d4d4',
                                padding: '15px',
                                borderRadius: '4px',
                                fontFamily: 'Consolas, Monaco, monospace',
                                fontSize: '12px',
                                lineHeight: '1.6',
                                whiteSpace: 'pre-wrap'
                            }}>
                                {logs.map((line, idx) => (
                                    <div key={idx} style={{
                                        marginBottom: line.startsWith('=') ? '8px' : '2px',
                                        color: line.includes('✅') ? '#4caf50' : 
                                               line.includes('❌') || line.includes('⚠️') ? '#ff9800' :
                                               line.includes('🏠') || line.includes('🏪') ? '#9c27b0' :
                                               line.includes('📊') || line.includes('💰') || line.includes('⚡') ? '#2196f3' :
                                               '#d4d4d4'
                                    }}>
                                        {line || '\u00A0'}
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

const ParcelamentoModal = ({ data, onClose, title, logs }) => {
    const exportToTXT = () => {
        let txtContent = '=' + '='.repeat(78) + '\n';
        txtContent += 'RELATÓRIO DE PARCELAMENTO\n';
        txtContent += 'Data: ' + new Date().toLocaleString('pt-BR') + '\n';
        txtContent += 'Total de Parcelas: ' + data.length + '\n';
        txtContent += '=' + '='.repeat(78) + '\n\n';
        
        // Adicionar dados das parcelas
        data.forEach((record, idx) => {
            const mesanoPgto = record.mesano_pagto || 'N/A';
            txtContent += `PARCELA ${record.parcela || idx + 1}: Pagamento ${mesanoPgto}\n`;
            txtContent += '-'.repeat(80) + '\n';
            Object.entries(record).forEach(([key, value]) => {
                if (value && value !== '' && value !== '0' && value !== 0) {
                    txtContent += `${key}: ${value}\n`;
                }
            });
            txtContent += '\n';
        });
        
        // Adicionar logs
        if (logs && logs.length > 0) {
            txtContent += '\n' + '='.repeat(80) + '\n';
            txtContent += 'LOGS DETALHADOS DO CÁLCULO\n';
            txtContent += '-'.repeat(80) + '\n';
            txtContent += logs.join('\n');
        }
        
        const blob = new Blob([txtContent], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `parcelamento_${new Date().toISOString().slice(0,10)}.txt`;
        link.click();
        URL.revokeObjectURL(url);
    };
    
    const exportToXLSX = () => {
        // Criar CSV (compatível com Excel)
        let csvContent = 'sep=,\n';
        
        // Cabeçalho
        const headers = Object.keys(data[0] || {});
        csvContent += headers.join(',') + '\n';
        
        // Dados
        data.forEach(record => {
            const row = headers.map(header => {
                const value = record[header];
                if (value === null || value === undefined) return '';
                const strValue = String(value).replace(/"/g, '""');
                return `"${strValue}"`;
            });
            csvContent += row.join(',') + '\n';
        });
        
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `parcelamento_${new Date().toISOString().slice(0,10)}.csv`;
        link.click();
        URL.revokeObjectURL(url);
    };
    
    if (!data || data.length === 0) {
        return (
            <div className="modal-overlay">
                <div className="modal-content" style={{ maxWidth: '95vw', width: '1400px', maxHeight: '85vh', overflow: 'auto' }}>
                    <h2>{title}</h2>
                    <div style={{ display: 'flex', gap: '10px', marginBottom: '15px' }}>
                        <button onClick={onClose} className="modal-close-button" style={{ position: 'relative', top: 'auto', right: 'auto' }}>
                            Fechar
                        </button>
                    </div>
                    <div className="modal-body">
                        <p style={{ color: '#dc3545', textAlign: 'center', padding: '20px' }}>
                            Nenhum dado de parcelamento para exibir.
                        </p>
                    </div>
                </div>
            </div>
        );
    }

    const formatCurrencyTrib = (value) => {
        // Os valores do banco vêm como números decimais (ex: 233.33)
        // Não precisamos converter formato brasileiro, apenas formatar para exibição
        const num = parseFloat(value);
        if (isNaN(num) || num === 0) return null;
        return num.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
    };

    // Agrupar por período
    const periodos = [...new Set(data.map(d => d.periodo))];
    
    // Calcular totais gerais
    const calcularTotais = () => {
        const totais = {
            basecal: 0, basecaldec: 0, insscal: 0, inssdec: 0, insstotal: 0,
            gilrat: 0, contribpatronal: 0, saleduc: 0, incra: 0,
            senai: 0, sesi: 0, sebrae: 0, senac: 0, sesc: 0,
            dpc: 0, fundaerov: 0, sest: 0, senat: 0, senar: 0, sescoop: 0
        };
        data.forEach(record => {
            Object.keys(totais).forEach(key => {
                // Os valores do banco vêm como números decimais
                const val = parseFloat(record[key] || 0);
                if (!isNaN(val)) totais[key] += val;
            });
        });
        return totais;
    };
    const totaisGerais = calcularTotais();

    // Verificar quais colunas têm valores
    const hasValue = (key) => data.some(d => {
        // Os valores do banco vêm como números decimais
        const val = parseFloat(d[key] || 0);
        return !isNaN(val) && val > 0;
    });

    return (
        <div className="modal-overlay">
            <div className="modal-content" style={{ maxWidth: '95vw', width: '1400px', maxHeight: '85vh', overflowY: 'auto' }}>
                <h2>{title}</h2>
                <p style={{ marginBottom: '10px' }}>
                    <strong>Total de Parcelas:</strong> {data.length}
                    <span style={{ marginLeft: '15px' }}><strong>Períodos:</strong> {periodos.length}</span>
                </p>
                <div style={{ display: 'flex', gap: '10px', marginBottom: '15px' }}>
                    <button onClick={onClose} className="modal-close-button" style={{ position: 'relative', top: 'auto', right: 'auto' }}>
                        Fechar
                    </button>
                    <button 
                        onClick={exportToTXT} 
                        className="gradient-button"
                        style={{ padding: '8px 16px', fontSize: '14px' }}
                    >
                        📄 Exportar TXT
                    </button>
                    <button 
                        onClick={exportToXLSX} 
                        className="gradient-button"
                        style={{ padding: '8px 16px', fontSize: '14px' }}
                    >
                        📊 Exportar Excel
                    </button>
                </div>
                
                <div className="modal-body" style={{ overflowX: 'auto', paddingBottom: '10px' }}>
                    {/* Seção Bases de Cálculo e INSS */}
                    <div style={{ 
                        marginBottom: '25px', 
                        padding: '15px', 
                        border: '2px solid #4CAF50', 
                        borderRadius: '8px',
                        backgroundColor: '#f8f9fa'
                    }}>
                        <h3 style={{ 
                            marginBottom: '15px', 
                            color: '#4CAF50',
                            borderBottom: '1px solid #ddd',
                            paddingBottom: '8px'
                        }}>
                            📊 Bases de Cálculo e INSS
                        </h3>
                        <div style={{ overflowX: 'auto', WebkitOverflowScrolling: 'touch' }}>
                            <table style={{ width: '100%', minWidth: '800px', borderCollapse: 'collapse', fontSize: '12px' }}>
                                <thead>
                                    <tr style={{ backgroundColor: '#e8f5e9' }}>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', whiteSpace: 'nowrap' }}>Parcela</th>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', whiteSpace: 'nowrap' }}>Período Pgto</th>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center', whiteSpace: 'nowrap' }}>Período Ref</th>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>BC Mensal</th>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>BC 13º</th>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>INSS Mensal</th>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>INSS 13º</th>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>INSS Total</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {data.map((record, idx) => (
                                        <tr key={idx}>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{record.parcela}ª</td>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{toMonthYearString(record.mesano_pagto)}</td>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{toMonthYearString(record.periodo)}</td>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.basecal) || '-'}</td>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.basecaldec) || '-'}</td>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.insscal) || '-'}</td>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.inssdec) || '-'}</td>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.insstotal) || '-'}</td>
                                        </tr>
                                    ))}
                                    <tr style={{ backgroundColor: '#c8e6c9', fontWeight: 'bold' }}>
                                        <td colSpan="3" style={{ padding: '8px', border: '1px solid #ddd' }}>TOTAL</td>
                                        <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.basecal) || '-'}</td>
                                        <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.basecaldec) || '-'}</td>
                                        <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.insscal) || '-'}</td>
                                        <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.inssdec) || '-'}</td>
                                        <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.insstotal) || '-'}</td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>

                    {/* Seção GILRAT e Contribuição Patronal */}
                    {(hasValue('gilrat') || hasValue('contribpatronal')) && (
                    <div style={{ 
                        marginBottom: '25px', 
                        padding: '15px', 
                        border: '2px solid #FF9800', 
                        borderRadius: '8px',
                        backgroundColor: '#f8f9fa'
                    }}>
                        <h3 style={{ 
                            marginBottom: '15px', 
                            color: '#FF9800',
                            borderBottom: '1px solid #ddd',
                            paddingBottom: '8px'
                        }}>
                            🏭 GILRAT e Contribuição Patronal
                        </h3>
                        <div style={{ overflowX: 'auto' }}>
                            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
                                <thead>
                                    <tr style={{ backgroundColor: '#fff3e0' }}>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center' }}>Parcela</th>
                                        <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center' }}>Período Pgto</th>
                                        {hasValue('gilrat') && <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>GILRAT</th>}
                                        {hasValue('contribpatronal') && <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>Contrib. Patronal</th>}
                                    </tr>
                                </thead>
                                <tbody>
                                    {data.map((record, idx) => (
                                        <tr key={idx}>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{record.parcela}ª</td>
                                            <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{toMonthYearString(record.mesano_pagto)}</td>
                                            {hasValue('gilrat') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.gilrat) || '-'}</td>}
                                            {hasValue('contribpatronal') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.contribpatronal) || '-'}</td>}
                                        </tr>
                                    ))}
                                    <tr style={{ backgroundColor: '#ffe0b2', fontWeight: 'bold' }}>
                                        <td colSpan="2" style={{ padding: '8px', border: '1px solid #ddd' }}>TOTAL</td>
                                        {hasValue('gilrat') && <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.gilrat) || '-'}</td>}
                                        {hasValue('contribpatronal') && <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.contribpatronal) || '-'}</td>}
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                    )}

                    {/* Seção Terceiros */}
                    {(hasValue('saleduc') || hasValue('incra') || hasValue('senai') || hasValue('sesi') || 
                      hasValue('sebrae') || hasValue('senac') || hasValue('sesc') || hasValue('sest') || 
                      hasValue('senat') || hasValue('senar') || hasValue('sescoop') || hasValue('dpc') || hasValue('fundaerov')) && (
                    <div style={{ 
                        marginBottom: '25px', 
                        padding: '15px', 
                        border: '2px solid #2196F3', 
                        borderRadius: '8px',
                        backgroundColor: '#f8f9fa'
                    }}>
                        <h3 style={{ 
                            marginBottom: '15px', 
                            color: '#2196F3',
                            borderBottom: '1px solid #ddd',
                            paddingBottom: '8px'
                        }}>
                            🏢 Contribuições de Terceiros
                        </h3>
                        <div style={{ overflowX: 'auto', WebkitOverflowScrolling: 'touch' }}>
                            <table style={{ width: '100%', minWidth: '1200px', borderCollapse: 'collapse', fontSize: '11px' }}>
                                <thead>
                                    <tr style={{ backgroundColor: '#e3f2fd' }}>
                                        <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center', whiteSpace: 'nowrap' }}>Parc.</th>
                                        <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center', whiteSpace: 'nowrap' }}>Período</th>
                                        {hasValue('saleduc') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>Sal-Educ</th>}
                                        {hasValue('incra') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>INCRA</th>}
                                        {hasValue('senai') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SENAI</th>}
                                        {hasValue('sesi') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SESI</th>}
                                        {hasValue('sebrae') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SEBRAE</th>}
                                        {hasValue('senac') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SENAC</th>}
                                        {hasValue('sesc') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SESC</th>}
                                        {hasValue('sest') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SEST</th>}
                                        {hasValue('senat') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SENAT</th>}
                                        {hasValue('senar') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SENAR</th>}
                                        {hasValue('sescoop') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>SESCOOP</th>}
                                        {hasValue('dpc') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>DPC</th>}
                                        {hasValue('fundaerov') && <th style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>Fundaerov</th>}
                                    </tr>
                                </thead>
                                <tbody>
                                    {data.map((record, idx) => (
                                        <tr key={idx}>
                                            <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'center' }}>{record.parcela}ª</td>
                                            <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'center' }}>{toMonthYearString(record.mesano_pagto)}</td>
                                            {hasValue('saleduc') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.saleduc) || '-'}</td>}
                                            {hasValue('incra') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.incra) || '-'}</td>}
                                            {hasValue('senai') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.senai) || '-'}</td>}
                                            {hasValue('sesi') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.sesi) || '-'}</td>}
                                            {hasValue('sebrae') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.sebrae) || '-'}</td>}
                                            {hasValue('senac') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.senac) || '-'}</td>}
                                            {hasValue('sesc') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.sesc) || '-'}</td>}
                                            {hasValue('sest') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.sest) || '-'}</td>}
                                            {hasValue('senat') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.senat) || '-'}</td>}
                                            {hasValue('senar') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.senar) || '-'}</td>}
                                            {hasValue('sescoop') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.sescoop) || '-'}</td>}
                                            {hasValue('dpc') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.dpc) || '-'}</td>}
                                            {hasValue('fundaerov') && <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(record.fundaerov) || '-'}</td>}
                                        </tr>
                                    ))}
                                    <tr style={{ backgroundColor: '#bbdefb', fontWeight: 'bold' }}>
                                        <td colSpan="2" style={{ padding: '6px', border: '1px solid #ddd' }}>TOTAL</td>
                                        {hasValue('saleduc') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.saleduc) || '-'}</td>}
                                        {hasValue('incra') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.incra) || '-'}</td>}
                                        {hasValue('senai') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.senai) || '-'}</td>}
                                        {hasValue('sesi') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.sesi) || '-'}</td>}
                                        {hasValue('sebrae') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.sebrae) || '-'}</td>}
                                        {hasValue('senac') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.senac) || '-'}</td>}
                                        {hasValue('sesc') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.sesc) || '-'}</td>}
                                        {hasValue('sest') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.sest) || '-'}</td>}
                                        {hasValue('senat') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.senat) || '-'}</td>}
                                        {hasValue('senar') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.senar) || '-'}</td>}
                                        {hasValue('sescoop') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.sescoop) || '-'}</td>}
                                        {hasValue('dpc') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.dpc) || '-'}</td>}
                                        {hasValue('fundaerov') && <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyTrib(totaisGerais.fundaerov) || '-'}</td>}
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                    )}

                    {/* Resumo Total */}
                    <div style={{ 
                        marginTop: '20px', 
                        padding: '15px', 
                        backgroundColor: '#4CAF50', 
                        color: 'white',
                        borderRadius: '8px'
                    }}>
                        <h3 style={{ marginBottom: '10px' }}>📋 Resumo Total do Parcelamento</h3>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px', fontSize: '13px' }}>
                            <p><strong>BC Mensal:</strong> {formatCurrencyTrib(totaisGerais.basecal) || 'R$ 0,00'}</p>
                            <p><strong>BC 13º:</strong> {formatCurrencyTrib(totaisGerais.basecaldec) || 'R$ 0,00'}</p>
                            <p><strong>INSS Total:</strong> {formatCurrencyTrib(totaisGerais.insstotal) || 'R$ 0,00'}</p>
                            {totaisGerais.gilrat > 0 && <p><strong>GILRAT:</strong> {formatCurrencyTrib(totaisGerais.gilrat)}</p>}
                            {totaisGerais.contribpatronal > 0 && <p><strong>Patronal:</strong> {formatCurrencyTrib(totaisGerais.contribpatronal)}</p>}
                            {totaisGerais.saleduc > 0 && <p><strong>Sal-Educação:</strong> {formatCurrencyTrib(totaisGerais.saleduc)}</p>}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

// Modal para exibir resultado do parcelamento IRRF
const ParcelamentoIRRFModal = ({ data, onClose, title, logs = [] }) => {
    if (!data) {
        return (
            <div className="modal-overlay">
                <div className="modal-content">
                    <h2>{title}</h2>
                    <button onClick={onClose} className="modal-close-button">Fechar</button>
                    <div className="modal-body">
                        <p>Nenhum dado de parcelamento IRRF para exibir.</p>
                    </div>
                </div>
            </div>
        );
    }

    const formatCurrencyIRRF = (value) => {
        const num = parseFloat(value);
        if (isNaN(num)) return 'R$ 0,00';
        return num.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
    };

    // Verificar se há grupos com parcelas
    const grupos = data.grupos || [];
    const hasGrupos = grupos.length > 0;

    return (
        <div className="modal-overlay">
            <div className="modal-content" style={{ maxWidth: '1100px', maxHeight: '85vh', overflow: 'auto' }}>
                <h2>{title}</h2>
                <p style={{ marginBottom: '10px' }}>
                    <strong>Tipo:</strong> {data.tipo_parcelamento === 'art916' ? 'Art. 916 (7 parcelas: 30% + 6x)' : `Judicial (${data.num_parcelas} parcelas iguais)`}
                    {hasGrupos && <span style={{ marginLeft: '15px' }}><strong>Grupos:</strong> {grupos.length}</span>}
                </p>
                <div style={{ display: 'flex', gap: '10px', marginBottom: '15px' }}>
                    <button onClick={onClose} className="modal-close-button" style={{ position: 'relative', top: 'auto', right: 'auto' }}>
                        Fechar
                    </button>
                    <span style={{ color: '#666', fontSize: '0.9em', alignSelf: 'center' }}>
                        (O parcelamento será salvo automaticamente ao salvar os dados do formulário)
                    </span>
                </div>
                
                <div className="modal-body" style={{ overflowX: 'auto' }}>
                    {!hasGrupos ? (
                        <p style={{ color: '#dc3545', textAlign: 'center', padding: '20px' }}>
                            Nenhum valor encontrado para parcelamento.
                        </p>
                    ) : (
                        <>
                            {grupos.map((grupo, grupoIdx) => {
                                const parcelas = grupo.parcelas || [];
                                const hasCRValues = parcelas.some(p => p.vrCR > 0 || p.vrCR13 > 0);
                                // Incluir todos os campos de IR na verificação
                                const hasIRValues = parcelas.some(p => 
                                    p.vrRendTrib > 0 || p.vrRendTrib13 > 0 || 
                                    p.vrJurosMora > 0 || p.vrJurosMora13 > 0 ||
                                    p.vrPrevOficial > 0 || p.vrPrevOficial13 > 0 ||
                                    p.vrRendMoleGrave > 0 || p.vrRendMoleGrave13 > 0 ||
                                    p.vrRendIsen65 > 0 || p.vrRendIsen65Dec > 0 ||
                                    p.vlrRendIsenNTrib > 0
                                );
                                
                                return (
                                    <div key={grupoIdx} style={{ 
                                        marginBottom: '25px', 
                                        padding: '15px', 
                                        border: '2px solid #1976D2', 
                                        borderRadius: '8px',
                                        backgroundColor: '#f8f9fa'
                                    }}>
                                        <h3 style={{ 
                                            marginBottom: '15px', 
                                            color: '#1976D2',
                                            borderBottom: '1px solid #ddd',
                                            paddingBottom: '8px'
                                        }}>
                                            Grupo {grupo.grupo_id} - Código Receita: {grupo.tpCR || 'N/A'}
                                        </h3>
                                        
                                        {/* Tabela CRIRF do Grupo */}
                                        {hasCRValues && (
                                            <div style={{ marginBottom: '15px' }}>
                                                <h4 style={{ marginBottom: '8px', color: '#333' }}>Valores IRRF</h4>
                                                <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                                                    <thead>
                                                        <tr style={{ backgroundColor: '#e3f2fd' }}>
                                                            <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center' }}>Parcela</th>
                                                            <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'center' }}>Período Pgto</th>
                                                            <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>Valor IR</th>
                                                            <th style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>Valor IR 13º</th>
                                                        </tr>
                                                    </thead>
                                                    <tbody>
                                                        {parcelas.map((parcela, idx) => (
                                                            <tr key={idx}>
                                                                <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{parcela.nro_parcela}ª</td>
                                                                <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'center' }}>{parcela.per_apur_pgto}</td>
                                                                <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrCR)}</td>
                                                                <td style={{ padding: '6px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrCR13)}</td>
                                                            </tr>
                                                        ))}
                                                        <tr style={{ backgroundColor: '#bbdefb', fontWeight: 'bold' }}>
                                                            <td colSpan="2" style={{ padding: '8px', border: '1px solid #ddd' }}>TOTAL GRUPO</td>
                                                            <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>
                                                                {formatCurrencyIRRF(grupo.totais?.vrCR || 0)}
                                                            </td>
                                                            <td style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'right' }}>
                                                                {formatCurrencyIRRF(grupo.totais?.vrCR13 || 0)}
                                                            </td>
                                                        </tr>
                                                    </tbody>
                                                </table>
                                            </div>
                                        )}

                                        {/* Tabela IR Detalhado do Grupo */}
                                        {hasIRValues && (
                                            <div style={{ overflowX: 'auto' }}>
                                                <h4 style={{ marginBottom: '8px', color: '#333' }}>Detalhamento IR</h4>
                                                <table style={{ minWidth: '1200px', borderCollapse: 'collapse', fontSize: '12px' }}>
                                                    <thead>
                                                        <tr style={{ backgroundColor: '#e3f2fd' }}>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'center', whiteSpace: 'nowrap' }}>Parc.</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'center', whiteSpace: 'nowrap' }}>Período</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Rend. Trib.</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Rend. 13º</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Mol. Grave</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Mol. 13º</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Isen. 65</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Isen. Dec</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Juros Mora</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Juros 13º</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Rend. Isen.</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Prev. Ofic.</th>
                                                            <th style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right', whiteSpace: 'nowrap' }}>Prev. 13º</th>
                                                        </tr>
                                                    </thead>
                                                    <tbody>
                                                        {parcelas.map((parcela, idx) => (
                                                            <tr key={idx}>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'center' }}>{parcela.nro_parcela}ª</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'center', whiteSpace: 'nowrap' }}>{parcela.per_apur_pgto}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrRendTrib)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrRendTrib13)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrRendMoleGrave)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrRendMoleGrave13)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrRendIsen65)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrRendIsen65Dec)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrJurosMora)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrJurosMora13)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vlrRendIsenNTrib)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrPrevOficial)}</td>
                                                                <td style={{ padding: '4px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(parcela.vrPrevOficial13)}</td>
                                                            </tr>
                                                        ))}
                                                        <tr style={{ backgroundColor: '#bbdefb', fontWeight: 'bold' }}>
                                                            <td colSpan="2" style={{ padding: '5px', border: '1px solid #ddd' }}>TOTAL</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrRendTrib || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrRendTrib13 || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrRendMoleGrave || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrRendMoleGrave13 || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrRendIsen65 || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrRendIsen65Dec || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrJurosMora || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrJurosMora13 || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vlrRendIsenNTrib || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrPrevOficial || 0)}</td>
                                                            <td style={{ padding: '5px', border: '1px solid #ddd', textAlign: 'right' }}>{formatCurrencyIRRF(grupo.totais?.vrPrevOficial13 || 0)}</td>
                                                        </tr>
                                                    </tbody>
                                                </table>
                                            </div>
                                        )}
                                        
                                        {!hasCRValues && !hasIRValues && (
                                            <p style={{ color: '#666', fontStyle: 'italic' }}>Nenhum valor neste grupo.</p>
                                        )}
                                    </div>
                                );
                            })}
                            
                            {/* Total Geral - Sempre exibir quando houver grupos */}
                            {grupos.length >= 1 && (
                                <div style={{ 
                                    marginTop: '20px', 
                                    padding: '15px', 
                                    backgroundColor: '#1976D2', 
                                    color: 'white',
                                    borderRadius: '8px'
                                }}>
                                    <h3 style={{ marginBottom: '10px' }}>📋 Resumo Total do Parcelamento IRRF</h3>
                                    
                                    {/* Calcular totais dos grupos - soma das parcelas */}
                                    {(() => {
                                        // Calcular totais somando diretamente das parcelas de cada grupo
                                        const totais = grupos.reduce((acc, grupo) => {
                                            const parcelas = grupo.parcelas || [];
                                            parcelas.forEach(p => {
                                                acc.vrCR += parseFloat(p.vrCR || 0);
                                                acc.vrCR13 += parseFloat(p.vrCR13 || 0);
                                                acc.vrRendTrib += parseFloat(p.vrRendTrib || 0);
                                                acc.vrRendTrib13 += parseFloat(p.vrRendTrib13 || 0);
                                                acc.vrRendMoleGrave += parseFloat(p.vrRendMoleGrave || 0);
                                                acc.vrRendMoleGrave13 += parseFloat(p.vrRendMoleGrave13 || 0);
                                                acc.vrRendIsen65 += parseFloat(p.vrRendIsen65 || 0);
                                                acc.vrRendIsen65Dec += parseFloat(p.vrRendIsen65Dec || 0);
                                                acc.vrJurosMora += parseFloat(p.vrJurosMora || 0);
                                                acc.vrJurosMora13 += parseFloat(p.vrJurosMora13 || 0);
                                                acc.vlrRendIsenNTrib += parseFloat(p.vlrRendIsenNTrib || 0);
                                                acc.vrPrevOficial += parseFloat(p.vrPrevOficial || 0);
                                                acc.vrPrevOficial13 += parseFloat(p.vrPrevOficial13 || 0);
                                            });
                                            return acc;
                                        }, {
                                            vrCR: 0, vrCR13: 0,
                                            vrRendTrib: 0, vrRendTrib13: 0,
                                            vrRendMoleGrave: 0, vrRendMoleGrave13: 0,
                                            vrRendIsen65: 0, vrRendIsen65Dec: 0,
                                            vrJurosMora: 0, vrJurosMora13: 0,
                                            vlrRendIsenNTrib: 0,
                                            vrPrevOficial: 0, vrPrevOficial13: 0
                                        });
                                        
                                        return (
                                            <>
                                                {/* Valores IRRF */}
                                                <div style={{ marginBottom: '15px' }}>
                                                    <h4 style={{ marginBottom: '8px', fontSize: '14px', borderBottom: '1px solid rgba(255,255,255,0.3)', paddingBottom: '5px' }}>Valores IRRF</h4>
                                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '5px' }}>
                                                        <p><strong>Total IR:</strong> {formatCurrencyIRRF(totais.vrCR)}</p>
                                                        <p><strong>Total IR 13º:</strong> {formatCurrencyIRRF(totais.vrCR13)}</p>
                                                    </div>
                                                </div>
                                                
                                                {/* Detalhamento IR */}
                                                <div>
                                                    <h4 style={{ marginBottom: '8px', fontSize: '14px', borderBottom: '1px solid rgba(255,255,255,0.3)', paddingBottom: '5px' }}>Detalhamento Informações de IR</h4>
                                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '5px', fontSize: '13px' }}>
                                                        <p><strong>Rend. Tributável:</strong> {formatCurrencyIRRF(totais.vrRendTrib)}</p>
                                                        <p><strong>Rend. Trib. 13º:</strong> {formatCurrencyIRRF(totais.vrRendTrib13)}</p>
                                                        <p><strong>Mol. Grave:</strong> {formatCurrencyIRRF(totais.vrRendMoleGrave)}</p>
                                                        <p><strong>Mol. Grave 13º:</strong> {formatCurrencyIRRF(totais.vrRendMoleGrave13)}</p>
                                                        <p><strong>Isento 65+:</strong> {formatCurrencyIRRF(totais.vrRendIsen65)}</p>
                                                        <p><strong>Isento Dec.:</strong> {formatCurrencyIRRF(totais.vrRendIsen65Dec)}</p>
                                                        <p><strong>Juros Mora:</strong> {formatCurrencyIRRF(totais.vrJurosMora)}</p>
                                                        <p><strong>Juros Mora 13º:</strong> {formatCurrencyIRRF(totais.vrJurosMora13)}</p>
                                                        <p><strong>Rend. Isento N.Trib:</strong> {formatCurrencyIRRF(totais.vlrRendIsenNTrib)}</p>
                                                        <p><strong>Prev. Oficial:</strong> {formatCurrencyIRRF(totais.vrPrevOficial)}</p>
                                                        <p><strong>Prev. Oficial 13º:</strong> {formatCurrencyIRRF(totais.vrPrevOficial13)}</p>
                                                    </div>
                                                </div>
                                            </>
                                        );
                                    })()}
                                </div>
                            )}
                        </>
                    )}
                    
                    {/* Seção de Logs Detalhados - Comentada temporariamente */}
                    {/* {logs && logs.length > 0 && (
                        <div style={{ 
                            marginTop: '30px', 
                            padding: '15px', 
                            border: '2px solid #2196F3', 
                            borderRadius: '8px',
                            backgroundColor: '#f8f9fa'
                        }}>
                            <h3 style={{ 
                                marginBottom: '15px', 
                                color: '#2196F3',
                                borderBottom: '1px solid #ddd',
                                paddingBottom: '8px'
                            }}>
                                📋 Logs Detalhados do Cálculo
                            </h3>
                            <div style={{
                                maxHeight: '400px',
                                overflowY: 'auto',
                                backgroundColor: '#1e1e1e',
                                color: '#d4d4d4',
                                padding: '15px',
                                borderRadius: '4px',
                                fontFamily: 'Consolas, Monaco, monospace',
                                fontSize: '12px',
                                lineHeight: '1.6',
                                whiteSpace: 'pre-wrap'
                            }}>
                                {logs.map((line, idx) => (
                                    <div key={idx} style={{
                                        marginBottom: line.startsWith('=') ? '8px' : '2px',
                                        color: line.includes('✅') ? '#4caf50' : 
                                               line.includes('❌') || line.includes('⚠️') ? '#ff9800' :
                                               line.includes('🏠') || line.includes('🏪') ? '#9c27b0' :
                                               line.includes('📊') || line.includes('💰') || line.includes('⚡') ? '#2196f3' :
                                               '#d4d4d4'
                                    }}>
                                        {line || '\u00A0'}
                                    </div>
                                ))}
                            </div>
                        </div>
                    )} */}
                </div>
            </div>
        </div>
    );
};

const SelectWorkerModal = ({ workers = [], onSelect, onClose }) => {
    const [searchTerm, setSearchTerm] = useState('');

    // Normalize workers input to an array of CPF strings
    const workerCpfs = Array.isArray(workers)
        ? workers.map(w => {
            if (!w) return '';
            if (typeof w === 'string') return w;
            if (typeof w === 'object') return w.cpfTrab || w.cpf || w.cpf_trab || '';
            return String(w);
        }).filter(Boolean)
        : [];

    const cleanedSearch = searchTerm.replace(/\D/g, '');

    const filteredWorkers = cleanedSearch.length > 0
        ? workerCpfs.filter(cpf => (cpf.replace(/\D/g, '')).includes(cleanedSearch))
        : workerCpfs;

    return (
        <div className="modal-overlay">
            <div className="modal-content">
                <h2>Selecionar Trabalhador</h2>
                <button onClick={onClose} className="modal-close-button">Fechar</button>
                <div className="modal-body">
                    <InputField
                        label="Buscar CPF"
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        placeholder="Digite CPF ou parte dele..."
                    />
                    <div className="worker-list">
                        {filteredWorkers.length === 0 && (
                            <p>Nenhum trabalhador encontrado.</p>
                        )}
                        {filteredWorkers.map(cpf => (
                            <button
                                key={cpf}
                                className="worker-list-item"
                                onClick={() => onSelect(cpf)}
                            >
                                {formatCPF(cpf)}
                            </button>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
};

function MainForm({ 
    initialData = null, 
    fromS2500DraftId = null, 
    s2500ProcessNumber = null,
    readOnlyFields = [],
    initialTab = 'empregador'
}) {
    const decodeJwtRole = () => {
        try {
            const token = localStorage.getItem('access_token');
            if (!token) return null;
            const parts = token.split('.');
            if (parts.length !== 3) return null;
            const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
            const jsonPayload = decodeURIComponent(atob(base64).split('').map(function(c) {
                return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
            }).join(''));
            const payload = JSON.parse(jsonPayload);
            return payload.role || null;
        } catch (e) {
            return null;
        }
    };
    const userRole = decodeJwtRole() || 'user';
    const rbacStrict = (() => {
        try {
            const v = localStorage.getItem('rbac_strict');
            return v === null ? true : JSON.parse(v);
        } catch {
            return true;
        }
    })();

    const defaultPolicy = {
        admin: { canSave: true, canEdit: true, canConsult: true, canDelete: true, canCalculate: true, canSettings: true, canAdmin: true, canTabelas: true },
        operador: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false, canTabelas: false },
        consulta: { canSave: false, canEdit: false, canConsult: true, canDelete: false, canCalculate: false, canSettings: false, canAdmin: false, canTabelas: false },
        user: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false, canTabelas: false },
    };
    const storedPolicy = (() => {
        try {
            const v = localStorage.getItem('rbac_policy');
            return v ? JSON.parse(v) : null;
        } catch {
            return null;
        }
    })();
    const policy = storedPolicy || defaultPolicy;
    const basePerms = policy[userRole] || policy.user;
    const perms = rbacStrict
        ? basePerms
        : { canSave: true, canEdit: true, canConsult: true, canDelete: userRole === 'admin', canCalculate: true };
    const getAuthHeaders = () => {
        const token = localStorage.getItem('access_token');
        return token ? { 'Authorization': `Bearer ${token}` } : {};
    };

    const [faeList, setFaeList] = useState([]);
    const [tipoDepenData, setTipoDepenData] = useState([]);
    const [hasInstallment, setHasInstallment] = useState(false);
    const [crData, setCrData] = useState([]);
    const [installmentType, setInstallmentType] = useState('');
    const [numInstallments, setNumInstallments] = useState('');
    const [manualEntryMode, setManualEntryMode] = useState(null); // null, 'sim', 'nao'
    const [isSaving, setIsSaving] = useState(false); // Flag para prevenir salvamentos simultâneos
    const bcCpMensalRef = React.useRef(null);
    const receitaRefs = React.useRef([]);
    const manualEntrySimRef = React.useRef(null);
    const manualEntryNaoRef = React.useRef(null);
    const calcularBtnRef = React.useRef(null);
    const visualizarParcelamentoBtnRef = React.useRef(null);
    const consultarTributosBtnRef = React.useRef(null);
    const excluirCalculoBtnRef = React.useRef(null);
    const hasInstallmentRef = React.useRef(null);
    const installmentTypeRef = React.useRef(null);
    const gilratFirstRef = React.useRef(null);
    const proximoBtnRef = React.useRef(null);
    const [formData, setFormData] = useState({
        ideEmpregador: { tplnsc: '', nrinsc: '', codCNAE: '', natJur: '', fae_id: '' },
        evtContProc: { tpProc: '', nrProcTrab: '', perApurPgto: '', ideSeqProc: '', obs: '', perprocini: '', perprocfim: '' },
        ideTrab: { cpfTrab: '', observacao: '' },
        calculoTributos: [],
        infoCRIRRF: [{ tpCR: '', vrCR: '', vrCR13: '' }],
        infoIR: [{ vrRendTrib: '', vrRendTrib13: '', vrRendMoleGrave: '', vrRendMoleGrave13: '', vrRendIsen65: '', vrRendIsen65Dec: '', vrPrevOficial: '', vrPrevOficial13: '', vrJurosMora: '', vrJurosMora13: '', vlrRendIsenNTrib: '', descRedimentolsenNTrib: '' }],
        infoRRA: { descRRA: '', qtdMesesRRA: '' },
        despProcJud: { vlrDespCustas: '', vlrDespAdvogados: '' },
        ideAdv: { tplnsc: '', nrlnsc: '', vlrAdv: '' },
        rendIsen0561: { vlrDiarias: '', vlrAjudaCusto: '', vlrindResContrato: '', vlrAbonoPec: '', vlrAuxMoradia: '' },
        dedDepen: [{ tpRend: '', cpfDep: '', vlrDeducao: '' }],
        penAlim: [{ tpRend: '', cpfDep: '', vlrPensao: '' }],
        infoProcRet: { tpProcRet: '', nrProcRet: '', codSusp: '' },
        infoValores: { indApuracao: '', vlrNRetido: '', vlrDepJud: '', vlrCmpAnoCal: '', vlrCmpAnoAnt: '', vlrRendSusp: '' },
        dedSusp: [],
        benefPen: [],
        infoIRComplem: { dtLaudo: '', infoDep: [] },
        parcelamentos: []
    });
    const [currentPeriodIndex, setCurrentPeriodIndex] = useState(0);
    const [isProcessoInfoCollapsed, setIsProcessoInfoCollapsed] = useState(false);
    const [isIdeEmpregadorCollapsed, setIsIdeEmpregadorCollapsed] = useState(false);
    const [isIdeTrabalhadorCollapsed, setIsIdeTrabalhadorCollapsed] = useState(false);
    const [isCalculoTributosCollapsed, setIsCalculoTributosCollapsed] = useState(false);
    const [isInfoIRCollapsed, setIsInfoIRCollapsed] = useState(false);
    const [isImpostoRendaCollapsed, setIsImpostoRendaCollapsed] = useState(false);
    const [isInfoRRACollapsed, setIsInfoRRACollapsed] = useState(false);
    const [isDespesasProcJudCollapsed, setIsDespesasProcJudCollapsed] = useState(false);
    const [isIdeAdvogadoCollapsed, setIsIdeAdvogadoCollapsed] = useState(false);
    const [isRendimentosIsentosCollapsed, setIsRendimentosIsentosCollapsed] = useState(false);
    const [isDedDependentesCollapsed, setIsDedDependentesCollapsed] = useState(false);
    const [isPensaoAlimenticiaCollapsed, setIsPensaoAlimenticiaCollapsed] = useState(false);
    const [isProcNaoRetencaoCollapsed, setIsProcNaoRetencaoCollapsed] = useState(false);
    const [isValoresCollapsed, setIsValoresCollapsed] = useState(false);
    const [isDeducoesSuspensasCollapsed, setIsDeducoesSuspensasCollapsed] = useState(false);
    const [isBeneficiariosPensaoCollapsed, setIsBeneficiariosPensaoCollapsed] = useState(false);
    const [isMolestiaGraveCollapsed, setIsMolestiaGraveCollapsed] = useState(false);
    const [isDependentesNaoCadastradosCollapsed, setIsDependentesNaoCadastradosCollapsed] = useState(false);
    // Parcelamento colapse removido do UI; estado não é mais necessário
    const [isResultadosModalOpen, setIsResultadosModalOpen] = useState(false);
    const [isParcelamentoModalOpen, setIsParcelamentoModalOpen] = useState(false);
    const [isSelectWorkerModalOpen, setIsSelectWorkerModalOpen] = useState(false);
    
    // Estados para modal de opções FPAS (antes de calcular)
    const [isFpasOptionsModalOpen, setIsFpasOptionsModalOpen] = useState(false);
    const [fpasOptions, setFpasOptions] = useState({ coop: 'N', ccp: 'N', agro: 'N', setor: 'industria' });
    const [cnaeOpcoes, setCnaeOpcoes] = useState([]);
    const [cnaeOrgFormatado, setCnaeOrgFormatado] = useState('');
    const [isLoadingCnaeOpcoes, setIsLoadingCnaeOpcoes] = useState(false);
    
    // Estados para Simples Nacional (modal FPAS)
    const [simplesNacionalData, setSimplesNacionalData] = useState(null);
    const [isLoadingSimplesNacional, setIsLoadingSimplesNacional] = useState(false);
    
    // Estados para parcelamento IRRF
    const [isParcelamentoIRRFModalOpen, setIsParcelamentoIRRFModalOpen] = useState(false);
    
    const [parcelamentoIRRFData, setParcelamentoIRRFData] = useState(null);
    const [isCalculatingIRRF, setIsCalculatingIRRF] = useState(false);
    const [isSavingParcelamento, setIsSavingParcelamento] = useState(false);
    const [calculationResults, setCalculationResults] = useState([]);
    const [calculationLogs, setCalculationLogs] = useState([]);
    const [workersList, setWorkersList] = useState([]);
    const [gilratAdjustments, setGilratAdjustments] = useState({});
    const [validationErrors, setValidationErrors] = useState({});
    const [cpfCnpjErrors, setCpfCnpjErrors] = useState({});
    const [isEditing, setIsEditing] = useState(true);
    const [originalFormData, setOriginalFormData] = useState(null);
    const [message, setMessage] = useState('');

    // Tabs navigation state
    // Normalizar tab inicial: aceitar 'webservice' ou 'repos' (ambos mapeiam para 'repos')
    const normalizedInitialTab = initialTab === 'webservice' ? 'repos' : initialTab;
    const [activeTab, setActiveTab] = useState(normalizedInitialTab);
    const [visitedTabs, setVisitedTabs] = useState(new Set([normalizedInitialTab || 'empregador'])); // Track visited tabs
    console.log('📑 MainForm - Aba inicial recebida:', initialTab);
    console.log('📑 MainForm - Aba normalizada:', normalizedInitialTab);
    console.log('📑 MainForm - activeTab state:', activeTab);
    
    const tabs = [
        { key: 'empregador', label: 'Empregador' },
        { key: 'processo', label: 'Processo' },
        { key: 'trabalhador', label: 'Trabalhador' },
        { key: 'calculos', label: 'Cálculos de Tributos' },
        { key: 'ir', label: 'Imposto de Renda / Moléstia Grave' },
        { key: 'rra', label: 'RRA' },
        { key: 'isentos', label: 'Rendimentos Isentos' },
        { key: 'deducoes', label: 'Deduções' },
        { key: 'pensao', label: 'Pensão Alimentícia' },
        { key: 'naoRetencao', label: 'Proc. Não Retenção' },
        { key: 'dependentes', label: 'Dependentes' },
        { key: 'repos', label: 'Repositório WebService' }
    ];

    // ============================================================
    // INTEGRAÇÃO S-2500 → S-2501
    // Carrega dados pré-preenchidos quando vindo do S-2500
    // ============================================================
    useEffect(() => {
        if (initialData) {
            logger.log('📋 S-2501: Carregando dados do S-2500...', initialData);
            logger.log('📋 Estado prevData antes do merge:', { 
                ideEmpregador: formData.ideEmpregador,
                evtContProc: formData.evtContProc,
                calculoTributos: formData.calculoTributos
            });
            
            setFormData(prevData => {
                const merged = {
                    ...prevData,
                    // SOBRESCREVER com dados do S-2500 (initialData vem por último)
                    ideEmpregador: {
                        ...prevData.ideEmpregador,
                        ...initialData.ideEmpregador
                    },
                    evtContProc: {
                        ...prevData.evtContProc,
                        ...initialData.evtContProc
                    },
                    ideTrab: {
                        ...prevData.ideTrab,
                        ...initialData.ideTrab
                    },
                    calculoTributos: initialData.calculoTributos || prevData.calculoTributos,
                    // Manter campos que não vêm do S-2500
                    infoCRIRRF: prevData.infoCRIRRF,
                    infoIR: prevData.infoIR,
                    infoRRA: prevData.infoRRA,
                    despProcJud: prevData.despProcJud,
                    ideAdv: prevData.ideAdv,
                    rendIsen0561: prevData.rendIsen0561,
                    dedDepen: prevData.dedDepen,
                    penAlim: prevData.penAlim,
                    infoProcRet: prevData.infoProcRet,
                    infoValores: prevData.infoValores,
                    dedSusp: prevData.dedSusp,
                    benefPen: prevData.benefPen,
                    infoIRComplem: prevData.infoIRComplem,
                    parcelamentos: prevData.parcelamentos
                };
                
                logger.log('📋 Dados após merge:', {
                    ideEmpregador: merged.ideEmpregador,
                    evtContProc: merged.evtContProc,
                    calculoTributos: merged.calculoTributos?.length || 0
                });

                // 🔍 DEBUG: Ver primeiros 3 períodos do calculoTributos
                if (merged.calculoTributos && merged.calculoTributos.length > 0) {
                    logger.log('🔍 Primeiros 3 períodos em formData.calculoTributos:', 
                        merged.calculoTributos.slice(0, 3).map(p => ({
                            perRef: p.perRef,
                            vrBcCpMensal: p.vrBcCpMensal,
                            vrBcCp13: p.vrBcCp13,
                            vrinss: p.vrinss,
                            vrinss13: p.vrinss13
                        }))
                    );
                }
                
                return merged;
            });
            
            // NÃO trocar de aba automaticamente - respeitar initialTab
            // (Removido: setActiveTab('calculos') que sobrescrevia o initialTab)
            
            logger.log('✅ S-2501: Dados carregados do S-2500 com sucesso');
        }
    }, [initialData]);


    // Navigation functions
    const goToNextTab = () => {
        const currentIndex = tabs.findIndex(t => t.key === activeTab);
        if (currentIndex < tabs.length - 1) {
            handleTabChange(tabs[currentIndex + 1].key);
        }
    };

    const goToPreviousTab = () => {
        const currentIndex = tabs.findIndex(t => t.key === activeTab);
        if (currentIndex > 0) {
            handleTabChange(tabs[currentIndex - 1].key);
        }
    };

    // Função para trocar de aba e focar no primeiro campo
    const handleTabChange = (tabKey) => {
        setActiveTab(tabKey);
        setVisitedTabs(prev => new Set([...prev, tabKey])); // Mark tab as visited
        // Focar no primeiro campo da aba após a renderização
        setTimeout(() => {
            // Para aba de cálculos, focar no botão SIM de lançamentos manuais
            if (tabKey === 'calculos') {
                if (manualEntrySimRef.current) {
                    manualEntrySimRef.current.focus();
                }
                return;
            }
            
            const firstFieldSelectors = {
                'empregador': '[name="tplnsc"][data-section="ideEmpregador"]',
                'processo': '[name="tpProc"]',
                'trabalhador': '[name="cpfTrab"]',
                'ir': '[name="tpCR"][data-section="infoCRIRRF"]',
                'rra': '[name="descRRA"]',
                'isentos': '[name="vlrDiarias"]',
                'deducoes': '[name="tpRend"][data-section="dedDepen"]',
                'pensao': '[name="tpRend"][data-section="penAlim"]',
                'naoRetencao': '[name="tpProcRet"]',
                'dependentes': '[name="dtLaudo"]',
                'repos': 'input, select, textarea'
            };
            const selector = firstFieldSelectors[tabKey];
            if (selector) {
                const field = document.querySelector(selector);
                if (field) field.focus();
            }
        }, 100);
    };

    const isFirstTab = tabs.findIndex(t => t.key === activeTab) === 0;
    const isLastTab = tabs.findIndex(t => t.key === activeTab) === tabs.length - 1;

    // Verificação de completude por aba (similar ao S-2500)
    const isTabComplete = (tabKey) => {
        switch (tabKey) {
            case 'empregador':
                return !!(formData.ideEmpregador?.tplnsc && formData.ideEmpregador?.nrinsc);
            case 'processo':
                return !!(formData.evtContProc?.tpProc && formData.evtContProc?.nrProcTrab);
            case 'trabalhador':
                return !!(formData.ideTrab?.cpfTrab);
            case 'calculos':
                return formData.calculoTributos?.length > 0;
            case 'ir':
                return formData.infoCRIRRF?.some(item => item.tpCR && item.vrCR);
            case 'rra':
                return !!(formData.infoRRA?.descRRA);
            case 'isentos':
                return !!(formData.rendIsen0561?.vlrDiarias || formData.rendIsen0561?.vlrAjudaCusto || formData.rendIsen0561?.vlrindResContrato || formData.rendIsen0561?.vlrAbonoPec || formData.rendIsen0561?.vlrAuxMoradia);
            case 'deducoes':
                return formData.dedDepen?.some(item => item.tpRend && item.vlrDeducao);
            case 'pensao':
                return formData.penAlim?.some(item => item.tpRend && item.vlrPensao);
            case 'naoRetencao':
                return !!(formData.infoProcRet?.tpProcRet && formData.infoProcRet?.nrProcRet);
            case 'dependentes':
                return !!(formData.infoIRComplem?.dtLaudo) || formData.infoIRComplem?.infoDep?.length > 0;
            case 'repos':
                return false; // Repositório nunca é "completo"
            default:
                return false;
        }
    };

    // Badge de status para tabs (✓ completa, ! visitada incompleta)
    const getTabBadge = (tabKey) => {
        if (tabKey === activeTab) return null;

        if (isTabComplete(tabKey)) {
            return (
                <span style={{
                    marginLeft: '6px',
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    width: '18px',
                    height: '18px',
                    borderRadius: '50%',
                    backgroundColor: '#4caf50',
                    color: '#fff',
                    fontSize: '11px',
                    fontWeight: 'bold',
                    lineHeight: 1
                }}>✓</span>
            );
        }

        if (visitedTabs.has(tabKey)) {
            return (
                <span style={{
                    marginLeft: '6px',
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    width: '18px',
                    height: '18px',
                    borderRadius: '50%',
                    backgroundColor: '#ff9800',
                    color: '#fff',
                    fontSize: '11px',
                    fontWeight: 'bold',
                    lineHeight: 1
                }}>!</span>
            );
        }

        return null;
    };

    useEffect(() => {
        // Apply initial editability based on role when RBAC is strict
        if (rbacStrict && userRole === 'consulta') {
            setIsEditing(false);
        }
        // persist the current strict flag so other components can read it
        try { localStorage.setItem('rbac_strict', JSON.stringify(rbacStrict)); } catch {}
    // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);

    // 🔍 DEBUG: Monitor formData.calculoTributos changes
    useEffect(() => {
        console.log('🔄 MONITOR: formData.calculoTributos mudou:', JSON.stringify(formData.calculoTributos, null, 2));
    }, [formData.calculoTributos]);

    useEffect(() => {
        // Scroll to top smoothly when switching tabs
        window.scrollTo({ top: 0, behavior: 'smooth' });
        
        // Focus on first visible input field of the active tab
        setTimeout(() => {
            // Para a tab de cálculos, focar no botão SIM da opção de lançamentos manuais
            if (activeTab === 'calculos') {
                if (manualEntrySimRef.current) {
                    manualEntrySimRef.current.focus();
                    return;
                }
            }
            
            // Get all input/select/textarea fields that are visible (including checkboxes and radios)
            const allInputs = Array.from(
                document.querySelectorAll(`fieldset input:not([type="hidden"]), fieldset select, fieldset textarea`)
            ).filter(input => {
                // Check if the input is actually visible (not in a collapsed section)
                const rect = input.getBoundingClientRect();
                return rect.width > 0 && rect.height > 0;
            });
            
            // Focus on the very first visible one
            if (allInputs.length > 0) {
                allInputs[0].focus();
            }
        }, 100);
        
        // Collapse all sections by default when switching tabs
        setIsIdeEmpregadorCollapsed(true);
        setIsProcessoInfoCollapsed(true);
        setIsIdeTrabalhadorCollapsed(true);
        setIsCalculoTributosCollapsed(true);
        setIsInfoIRCollapsed(true);
        setIsImpostoRendaCollapsed(true);
        setIsInfoRRACollapsed(true);
        setIsDespesasProcJudCollapsed(true);
        setIsIdeAdvogadoCollapsed(true);
        setIsRendimentosIsentosCollapsed(true);
        setIsDedDependentesCollapsed(true);
        setIsPensaoAlimenticiaCollapsed(true);
        setIsProcNaoRetencaoCollapsed(true);
        setIsValoresCollapsed(true);
        setIsDeducoesSuspensasCollapsed(true);
        setIsBeneficiariosPensaoCollapsed(true);
        setIsMolestiaGraveCollapsed(true);
        setIsDependentesNaoCadastradosCollapsed(true);
        // estado de parcelamento removido

        // Open the relevant section(s) for the chosen tab
        switch (activeTab) {
            case 'empregador':
                setIsIdeEmpregadorCollapsed(false);
                break;
            case 'processo':
                setIsProcessoInfoCollapsed(false);
                break;
            case 'trabalhador':
                setIsIdeTrabalhadorCollapsed(false);
                break;
            case 'calculos':
                // estado de parcelamento removido
                setIsCalculoTributosCollapsed(false);
                break;
            case 'ir':
                setIsImpostoRendaCollapsed(false);
                setIsInfoIRCollapsed(false);
                setIsMolestiaGraveCollapsed(false);
                break;
            case 'rra':
                setIsInfoRRACollapsed(false);
                setIsDespesasProcJudCollapsed(false);
                setIsIdeAdvogadoCollapsed(false);
                break;
            case 'isentos':
                setIsRendimentosIsentosCollapsed(false);
                break;
            case 'deducoes':
                setIsDedDependentesCollapsed(false);
                break;
            case 'pensao':
                setIsPensaoAlimenticiaCollapsed(false);
                break;
            case 'naoRetencao':
                setIsProcNaoRetencaoCollapsed(false);
                setIsValoresCollapsed(false);
                setIsDeducoesSuspensasCollapsed(false);
                setIsBeneficiariosPensaoCollapsed(false);
                break;
            case 'dependentes':
                setIsDependentesNaoCadastradosCollapsed(false);
                break;
            case 'repos':
                // Repositório WebService não tem seções colapsáveis
                break;
            default:
                break;
        }
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [activeTab]);

    const honorariosValue = parseFloat(formData.despProcJud.vlrDespAdvogados.replace(',', '.') || '0');
    const shouldDisableAdvogadoFields = honorariosValue <= 0;

    const toggleResultadosModal = () => {
        setIsResultadosModalOpen(prev => !prev);
    };

    // Carrega lista de Alíquotas FAE do backend
    useEffect(() => {
        let mounted = true;
        const loadFae = async () => {
            try {
                const resp = await axios.get('http://localhost:8001/api/fae/');
                if (!mounted) return;
                if (resp && resp.status === 200) {
                    setFaeList(Array.isArray(resp.data) ? resp.data : []);
                } else {
                    setFaeList([]);
                }
            } catch (err) {
                setFaeList([]);
            }
        };
        loadFae();
        return () => { mounted = false; };
    }, []);

    // Carrega lista de Tipos de Dependente do backend
    useEffect(() => {
        let mounted = true;
        const loadTipoDepen = async () => {
            try {
                const resp = await axios.get('http://localhost:8001/tipodepen/');
                if (!mounted) return;
                if (resp && resp.status === 200) {
                    setTipoDepenData(Array.isArray(resp.data) ? resp.data : []);
                } else {
                    setTipoDepenData([]);
                }
            } catch (err) {
                setTipoDepenData([]);
            }
        };
        loadTipoDepen();
        return () => { mounted = false; };
    }, []);

    // Carrega lista de Códigos de Receita (CR) para datalist
    useEffect(() => {
        let mounted = true;
        const loadCr = async () => {
            try {
                const resp = await axios.get('http://localhost:8001/tabcrprev/');
                if (!mounted) return;
                if (resp && resp.status === 200) {
                    setCrData(Array.isArray(resp.data) ? resp.data : []);
                }
            } catch (err) {
                // Silently fail
            }
        };
        loadCr();
        return () => { mounted = false; };
    }, []);

    const toggleParcelamentoModal = () => {
        setIsParcelamentoModalOpen(prev => !prev);
    };
	
    const toggleProcessoInfo = () => {
        setIsProcessoInfoCollapsed(prev => !prev);
    };

    const toggleIdeEmpregador = () => {
        setIsIdeEmpregadorCollapsed(prev => !prev);
    };

    const toggleIdeTrabalhador = () => {
        setIsIdeTrabalhadorCollapsed(prev => !prev);
    };

    const toggleCalculoTributos = () => {
        setIsCalculoTributosCollapsed(prev => !prev);
    };

    const toggleInfoIR = () => {
        setIsInfoIRCollapsed(prev => !prev);
    };

    const toggleImpostoRenda = () => {
        setIsImpostoRendaCollapsed(prev => !prev);
    };

    const toggleInfoRRA = () => {
        setIsInfoRRACollapsed(prev => !prev);
    };

    const toggleDespesasProcJud = () => {
        setIsDespesasProcJudCollapsed(prev => !prev);
    };

    const toggleIdeAdvogado = () => {
        setIsIdeAdvogadoCollapsed(prev => !prev);
    };

    const toggleRendimentosIsentos = () => {
        setIsRendimentosIsentosCollapsed(prev => !prev);
    };

    const toggleDedDependentes = () => {
        setIsDedDependentesCollapsed(prev => !prev);
    };

    const togglePensaoAlimenticia = () => {
        setIsPensaoAlimenticiaCollapsed(prev => !prev);
    };

    const toggleProcNaoRetencao = () => {
        setIsProcNaoRetencaoCollapsed(prev => !prev);
    };

    const toggleValores = () => {
        setIsValoresCollapsed(prev => !prev);
    };

    const toggleDeducoesSuspensas = () => {
        setIsDeducoesSuspensasCollapsed(prev => !prev);
    };

    const toggleBeneficiariosPensao = () => {
        setIsBeneficiariosPensaoCollapsed(prev => !prev);
    };

    const toggleMolestiaGrave = () => {
        setIsMolestiaGraveCollapsed(prev => !prev);
    };

    const toggleDependentesNaoCadastrados = () => {
        setIsDependentesNaoCadastradosCollapsed(prev => !prev);
    };

    // Parcelamento colapse removido

    const handleOpenSelectWorkerModal = async () => {
        try {
            setMessage('Buscando lista de trabalhadores...');
            const response = await axios.get('http://localhost:8001/workers/', { headers: getAuthHeaders() });
            if (response.status === 200) {
                // Normalize possible response shapes:
                // - Array of CPF strings: ["123...", ...]
                // - Object with workers property: { workers: [...] }
                // - Object with data/results: { data: [...] } or similar
                let list = [];
                if (Array.isArray(response.data)) {
                    list = response.data;
                } else if (response.data && typeof response.data === 'object') {
                    if (Array.isArray(response.data.workers)) list = response.data.workers;
                    else if (Array.isArray(response.data.data)) list = response.data.data;
                    else if (Array.isArray(response.data.results)) list = response.data.results;
                    else {
                        // attempt to extract array-like values
                        const vals = Object.values(response.data).find(v => Array.isArray(v));
                        if (vals) list = vals;
                    }
                }

                // Ensure we always set a list (may be empty) and open modal so user sees message
                setWorkersList(Array.isArray(list) ? list : []);
                setIsSelectWorkerModalOpen(true);
                setMessage(list.length === 0 ? 'Nenhum trabalhador encontrado.' : '');
            } else {
                setMessage('Erro ao buscar trabalhadores.');
            }
        } catch (error) {
            setMessage('Erro ao buscar trabalhadores.');
        }
    };

    const handleGilratChange = (e) => {
        const { name, value } = e.target;
        // Formatar como decimal com vírgula (ex: 1,50)
        let formattedValue = value;
        
        // Permitir apenas números e vírgula
        const cleaned = value.replace(/[^\d,]/g, '');
        
        // Garantir apenas uma vírgula
        const parts = cleaned.split(',');
        if (parts.length > 2) {
            formattedValue = parts[0] + ',' + parts.slice(1).join('');
        } else {
            formattedValue = cleaned;
        }
        
        setGilratAdjustments(prev => ({ ...prev, [name]: formattedValue }));
    };

    const handleManualEntryChange = async (option) => {
        if (option === 'sim') {
            const cpf = formData.ideTrab.cpfTrab || 'N/A';
            // Registrar log de auditoria especial (não deletável)
            try {
                await axios.post('http://localhost:8001/user-logs/manual-entry', {
                    cpf_trabalhador: cpf,
                    action: 'manual_entry_enabled',
                    description: `Usuário optou por lançamentos manuais para CPF ${cpf}`
                }, { headers: getAuthHeaders() });
            } catch (error) {
                console.error('Erro ao registrar log de lançamento manual:', error);
            }
            // Se selecionou SIM, foco vai para BC CP Mensal
            setTimeout(() => {
                if (bcCpMensalRef.current) {
                    bcCpMensalRef.current.focus();
                }
            }, 100);
        } else if (option === 'nao') {
            // Se selecionou NÃO, foco vai para checkbox de Parcelamento
            setTimeout(() => {
                if (hasInstallmentRef.current) {
                    hasInstallmentRef.current.focus();
                }
            }, 100);
        }
        setManualEntryMode(option);
    };

    // Função auxiliar para verificar se um valor de moeda é preenchido (maior que zero)
    const isCurrencyFilled = (value) => {
        if (!value || value === '') return false;
        const numValue = parseFloat((value || '').replace(/\./g, '').replace(',', '.') || '0');
        return numValue > 0;
    };

    // Função auxiliar para verificar se algum campo de um grupo está preenchido
    const isGroupFilled = (groupData) => {
        if (!groupData) return false;
        if (Array.isArray(groupData)) {
            return groupData.some(item => {
                return Object.values(item || {}).some(val => val && val !== '');
            });
        }
        return Object.values(groupData).some(val => val && val !== '');
    };

    // Função para obter o tpCR do infoCRIRRF (para validações condicionais)
    const getInfoCRIRRFtpCR = () => {
        const infoCRIRRFArray = Array.isArray(formData.infoCRIRRF) ? formData.infoCRIRRF : [formData.infoCRIRRF];
        if (infoCRIRRFArray.length > 0 && infoCRIRRFArray[0]) {
            return infoCRIRRFArray[0].tpCR || '';
        }
        return '';
    };
		
    const validateForm = () => {
        let errors = {};
        let isValid = true;

        // ===== CAMPOS OBRIGATÓRIOS (O) =====
        
        // ide_empregadors.tpinsc - Obrigatório
        if (!formData.ideEmpregador.tplnsc || formData.ideEmpregador.tplnsc === '') {
            errors.tplnsc = 'Tipo de Inscrição é obrigatório.';
            isValid = false;
        }

        // ide_empregadors.nrinsc - Obrigatório
        if (!formData.ideEmpregador.nrinsc || formData.ideEmpregador.nrinsc.replace(/\D/g, '') === '') {
            errors.nrinsc = 'Número de Inscrição é obrigatório.';
            isValid = false;
        }

        // ide_empregadors.codCNAE - Obrigatório (determinante para cálculo)
        if (!formData.ideEmpregador.codCNAE || formData.ideEmpregador.codCNAE.replace(/\D/g, '') === '') {
            errors.codCNAE = 'Código CNAE é obrigatório.';
            isValid = false;
        }

        // ide_empregadors.natJur - Obrigatório (determinante para cálculo)
        if (!formData.ideEmpregador.natJur || formData.ideEmpregador.natJur === '') {
            errors.natJur = 'Natureza Jurídica é obrigatória.';
            isValid = false;
        }

        // ide_empregadors.fae_id - Obrigatório (determinante para cálculo)
        if (!formData.ideEmpregador.fae_id || formData.ideEmpregador.fae_id === '') {
            errors.fae_id = 'Alíquota FAE é obrigatória.';
            isValid = false;
        }

        // ide_procs.nrproc - Obrigatório (nrProcTrab)
        if (!formData.evtContProc.nrProcTrab || formData.evtContProc.nrProcTrab.replace(/\D/g, '') === '') {
            errors.nrProcTrab = 'Número do Processo é obrigatório.';
            isValid = false;
        }

        // evt_cont_procs.perApurPgto - Obrigatório
        if (!formData.evtContProc.perApurPgto || formData.evtContProc.perApurPgto === '') {
            errors.perApurPgto = 'Período de Apuração/Pagamento é obrigatório.';
            isValid = false;
        }

        // evt_cont_procs.ideSeqProc - Obrigatório
        if (!formData.evtContProc.ideSeqProc || formData.evtContProc.ideSeqProc === '') {
            errors.ideSeqProc = 'Sequencial do Processo é obrigatório.';
            isValid = false;
        }

        // evt_cont_procs.perprocini - Obrigatório (determinante para cálculo)
        if (!formData.evtContProc.perprocini || formData.evtContProc.perprocini === '') {
            errors.perprocini = 'Período Inicial do Processo é obrigatório.';
            isValid = false;
        }

        // evt_cont_procs.perprocfim - Obrigatório (determinante para cálculo)
        if (!formData.evtContProc.perprocfim || formData.evtContProc.perprocfim === '') {
            errors.perprocfim = 'Período Final do Processo é obrigatório.';
            isValid = false;
        }

        // ide_trabs.cpfTrab - Obrigatório
        if (!formData.ideTrab.cpfTrab || formData.ideTrab.cpfTrab.replace(/\D/g, '') === '') {
            errors.cpfTrab = 'CPF do Trabalhador é obrigatório.';
            isValid = false;
        }

        // ===== CAMPOS OBRIGATÓRIOS CONDICIONAIS (OC) =====

        // info_cr_contribs.tpCR - Obrigatório se calculoTributos tiver infoCRContrib preenchido
        formData.calculoTributos.forEach((calc, calcIndex) => {
            if (calc.infoCRContrib && calc.infoCRContrib.length > 0) {
                calc.infoCRContrib.forEach((contrib, contribIndex) => {
                    if (isCurrencyFilled(contrib.vrCR) && (!contrib.tpCR || contrib.tpCR === '')) {
                        errors[`infoCRContrib_tpCR_${calcIndex}_${contribIndex}`] = `Código de Receita é obrigatório no período ${calc.perRef}.`;
                        isValid = false;
                    }
                });
            }
        });

        // info_crirfs.tpCR - OC (se o grupo estiver preenchido)
        const infoCRIRRFArray = Array.isArray(formData.infoCRIRRF) ? formData.infoCRIRRF : [formData.infoCRIRRF];
        infoCRIRRFArray.forEach((crirrf, index) => {
            if (crirrf && (isCurrencyFilled(crirrf.vrCR) || isCurrencyFilled(crirrf.vrCR13))) {
                if (!crirrf.tpCR || crirrf.tpCR === '') {
                    errors[`infoCRIRRF_tpCR_${index}`] = 'Código de Receita IRRF é obrigatório quando valores de IRRF estão preenchidos.';
                    isValid = false;
                }
            }
        });

        // Obter o tpCR do infoCRIRRF para validações condicionais
        const tpCRInfoCRIRRF = getInfoCRIRRFtpCR();

        // ===== rendIsen0561 - OC se info_irs.tpCR = [056152], N nos demais casos =====
        const rendIsen = formData.rendIsen0561 || {};
        const anyRendIsenFilled = isCurrencyFilled(rendIsen.vlrDiarias) || 
                                  isCurrencyFilled(rendIsen.vlrAjudaCusto) || 
                                  isCurrencyFilled(rendIsen.vlrIndResContrato) || 
                                  isCurrencyFilled(rendIsen.vlrAbonoPec) || 
                                  isCurrencyFilled(rendIsen.vlrAuxMoradia);
        
        // Se tpCR NÃO for 056152 e algum campo está preenchido, é erro
        if (tpCRInfoCRIRRF !== '056152' && anyRendIsenFilled) {
            errors.rendIsen0561_notAllowed = 'Rendimentos Isentos (vlrDiarias, vlrAjudaCusto, vlrIndResContrato, vlrAbonoPec, vlrAuxMoradia) não são permitidos quando Código de Receita não é 056152.';
            isValid = false;
        }

        // ===== info_rras - descRRA e qtdMesesRRA são O se tpCR = [188951], N nos demais casos =====
        if (tpCRInfoCRIRRF === '188951') {
            if (!formData.infoRRA.descRRA || formData.infoRRA.descRRA === '') {
                errors.descRRA = 'Descrição RRA é obrigatória quando Código de Receita é 188951.';
                isValid = false;
            }
            if (!formData.infoRRA.qtdMesesRRA || formData.infoRRA.qtdMesesRRA === '') {
                errors.qtdMesesRRA = 'Quantidade de Meses RRA é obrigatória quando Código de Receita é 188951.';
                isValid = false;
            }
        }

        // ===== ded_depens - N se tpCR = [188951], OC nos demais casos =====
        const dedDepenArray = Array.isArray(formData.dedDepen) ? formData.dedDepen : [formData.dedDepen];
        if (tpCRInfoCRIRRF === '188951') {
            // Se tpCR é 188951, dedDepen não deve estar preenchido
            dedDepenArray.forEach((ded, index) => {
                if (ded && (ded.cpfDep && ded.cpfDep.replace(/\D/g, '') !== '' || isCurrencyFilled(ded.vlrDeducao))) {
                    errors[`dedDepen_notAllowed_${index}`] = 'Dedução de Dependentes não é permitida quando Código de Receita é 188951.';
                    isValid = false;
                }
            });
        } else {
            // OC: Se cpfDep preenchido, tpRend e vlrDeducao devem estar
            dedDepenArray.forEach((ded, index) => {
                if (ded && ded.cpfDep && ded.cpfDep.replace(/\D/g, '') !== '') {
                    if (!ded.tpRend || ded.tpRend === '') {
                        errors[`dedDepen_tpRend_${index}`] = 'Tipo de Rendimento é obrigatório quando CPF do Dependente está preenchido.';
                        isValid = false;
                    }
                    if (!isCurrencyFilled(ded.vlrDeducao)) {
                        errors[`dedDepen_vlrDeducao_${index}`] = 'Valor da Dedução é obrigatório quando CPF do Dependente está preenchido.';
                        isValid = false;
                    }
                }
            });
        }

        // ===== info_proc_rets - N se tpCR = [188951], OC nos demais casos =====
        if (tpCRInfoCRIRRF === '188951') {
            const procRet = formData.infoProcRet || {};
            if (procRet.nrProcRet && procRet.nrProcRet.replace(/\D/g, '') !== '') {
                errors.infoProcRet_notAllowed = 'Processo de Não Retenção não é permitido quando Código de Receita é 188951.';
                isValid = false;
            }
        } else {
            // OC: Se nrProcRet preenchido, tpProcRet deve estar
            const procRet = formData.infoProcRet || {};
            if (procRet.nrProcRet && procRet.nrProcRet.replace(/\D/g, '') !== '') {
                if (!procRet.tpProcRet || procRet.tpProcRet === '') {
                    errors.tpProcRet = 'Tipo de Processo é obrigatório quando Número do Processo está preenchido.';
                    isValid = false;
                }
            }
        }

        // ===== pen_alims - OC (tpRend, cpfDep, vlrPensao) =====
        const penAlimArray = Array.isArray(formData.penAlim) ? formData.penAlim : [formData.penAlim];
        penAlimArray.forEach((pensao, index) => {
            if (pensao && pensao.cpfDep && pensao.cpfDep.replace(/\D/g, '').length > 0) {
                if (!pensao.tpRend || pensao.tpRend === '') {
                    errors[`penAlim_tpRend_${index}`] = 'Tipo de Rendimento é obrigatório quando CPF do Dependente está preenchido em Pensão Alimentícia.';
                    isValid = false;
                }
                const unformattedVlrPensao = parseFloat((pensao.vlrPensao || '').replace(/\./g, '').replace(',', '.') || '0');
                if (unformattedVlrPensao <= 0) {
                    errors[`penAlim_vlrPensao_${index}`] = 'O Valor da Pensão deve ser maior que zero se o CPF do Dependente estiver preenchido.';
                    isValid = false;
                }
            }
        });

        // ===== ded_susps - OC (indTpDeducao) =====
        if (formData.dedSusp && formData.dedSusp.length > 0) {
            formData.dedSusp.forEach((dedSusp, index) => {
                if (isCurrencyFilled(dedSusp.vlrDedSusp)) {
                    if (!dedSusp.indTpDeducao || dedSusp.indTpDeducao === '') {
                        errors[`dedSusp_indTpDeducao_${index}`] = 'Tipo de Dedução é obrigatório quando Valor está preenchido.';
                        isValid = false;
                    }
                }
            });
        }

        // ===== info_valores - OC (indApuracao) =====
        const infoValores = formData.infoValores || {};
        const anyInfoValoresFilled = isCurrencyFilled(infoValores.vlrNRetido) ||
                                     isCurrencyFilled(infoValores.vlrDepJud) ||
                                     isCurrencyFilled(infoValores.vlrCmpAnoCal) ||
                                     isCurrencyFilled(infoValores.vlrCmpAnoAnt) ||
                                     isCurrencyFilled(infoValores.vlrRendSusp);
        
        if (anyInfoValoresFilled) {
            if (!infoValores.indApuracao || infoValores.indApuracao === '') {
                errors.indApuracao = 'Indicativo de Apuração é obrigatório quando valores estão preenchidos.';
                isValid = false;
            }
        }

        // ===== info_deps - OC (cpfDeps) =====
        if (formData.infoIRComplem && formData.infoIRComplem.infoDep && formData.infoIRComplem.infoDep.length > 0) {
            formData.infoIRComplem.infoDep.forEach((dep, index) => {
                if (dep.nome && dep.nome !== '') {
                    if (!dep.cpfDep || dep.cpfDep.replace(/\D/g, '') === '') {
                        errors[`infoDep_cpfDep_${index}`] = 'CPF do Dependente é obrigatório quando Nome está preenchido.';
                        isValid = false;
                    }
                    if (!dep.dtNascto || dep.dtNascto === '') {
                        errors[`infoDep_dtNascto_${index}`] = 'Data de Nascimento é obrigatória quando Nome está preenchido.';
                        isValid = false;
                    }
                    if (!dep.depIRRF || dep.depIRRF === '') {
                        errors[`infoDep_depIRRF_${index}`] = 'Indicador de Dependente IRRF é obrigatório quando Nome está preenchido.';
                        isValid = false;
                    }
                }
            });
        }
        
        setValidationErrors(errors);
        return isValid;
    };

    const handleBlur = (e) => {
        const { name, value, dataset } = e.target;
        const { section, index } = dataset;

        let errors = { ...validationErrors };
        
        // Validar CPF e CNPJ ao sair do campo - impedir avanço se inválido
        if (name === 'cpfTrab' || name === 'cpfDep') {
            const cleaned = value.replace(/\D/g, '');
            if (cleaned.length === 11) {
                const validation = validateCPF(value);
                if (!validation.valid) {
                    setTimeout(() => e.target.focus(), 0);
                    return;
                }
            }
        }
        
        if (name === 'nrinsc' && section === 'ideEmpregador') {
            if (value) {
                const cleaned = value.replace(/\D/g, '');
                if (formData.ideEmpregador.tplnsc === '1' && cleaned.length === 14) {
                    const validation = validateCNPJ(value);
                    if (!validation.valid) {
                        setTimeout(() => e.target.focus(), 0);
                        return;
                    }
                } else if (formData.ideEmpregador.tplnsc === '2' && cleaned.length === 11) {
                    const validation = validateCPF(value);
                    if (!validation.valid) {
                        setTimeout(() => e.target.focus(), 0);
                        return;
                    }
                }
            }
        }
        
        if (name === 'nrlnsc' && section === 'ideAdv') {
            if (value) {
                const cleaned = value.replace(/\D/g, '');
                if (formData.ideAdv.tplnsc === '1' && cleaned.length === 14) {
                    const validation = validateCNPJ(value);
                    if (!validation.valid) {
                        setTimeout(() => e.target.focus(), 0);
                        return;
                    }
                } else if (formData.ideAdv.tplnsc === '2' && cleaned.length === 11) {
                    const validation = validateCPF(value);
                    if (!validation.valid) {
                        setTimeout(() => e.target.focus(), 0);
                        return;
                    }
                }
            }
        }

        if (name === 'vlrPensao' && section === 'penAlim') {
            const pensaoIndex = parseInt(index);
            if (!isNaN(pensaoIndex) && formData.penAlim[pensaoIndex]) {
                const cpfDep = formData.penAlim[pensaoIndex].cpfDep || '';
                const cpfDepCleaned = cpfDep.replace(/\D/g, '');
                if (cpfDepCleaned.length > 0) {
                    const unformattedVlrPensao = parseFloat((value || '').replace(/\./g, '').replace(',', '.') || '0');
                    if (unformattedVlrPensao <= 0) {
                        errors.vlrPensao = 'O Valor da Pensão deve ser maior que zero se o CPF do Dependente estiver preenchido.';
                    } else {
                        delete errors.vlrPensao;
                    }
                } else {
                    delete errors.vlrPensao;
                }
            }
        }

        setValidationErrors(errors);
    };
    
    // Função para verificar se há erros de CPF/CNPJ antes de salvar
    const hasValidationErrors = () => {
        return Object.values(cpfCnpjErrors).some(error => error !== '');
    };

    useEffect(() => {
        const startStr = formData.evtContProc.perprocini;
        const endStr = formData.evtContProc.perprocfim;

        if (startStr && startStr.length === 7 && endStr && endStr.length === 7) {
            const [startMonth, startYear] = startStr.split('/').map(Number);
            const [endMonth, endYear] = endStr.split('/').map(Number);

            if (!isNaN(startMonth) && !isNaN(startYear) && !isNaN(endMonth) && !isNaN(endYear)) {
                setFormData(prev => {
                    const existingDataMap = new Map(
                        prev.calculoTributos.map(item => [item.perRef, item])
                    );

                    const newCalculoTributos = [];
                    let currentDate = new Date(startYear, startMonth - 1, 1);
                    const endDate = new Date(endYear, endMonth - 1, 1);

                    while (currentDate <= endDate) {
                        const month = String(currentDate.getMonth() + 1).padStart(2, '0');
                        const year = currentDate.getFullYear();
                        const perRef = `${month}/${year}`;

                        const existingPeriodData = existingDataMap.get(perRef);

                        newCalculoTributos.push({
                            perRef: perRef,
                            vrBcCpMensal: existingPeriodData ? existingPeriodData.vrBcCpMensal : '',
                            vrinss: existingPeriodData ? existingPeriodData.vrinss : '',
                            vrBcCp13: existingPeriodData ? existingPeriodData.vrBcCp13 : '',
                            vrinss13: existingPeriodData ? existingPeriodData.vrinss13 : '',
                            infoCRContrib: existingPeriodData ? existingPeriodData.infoCRContrib : []
                        });
                        currentDate.setMonth(currentDate.getMonth() + 1);
                    }
                    return { ...prev, calculoTributos: newCalculoTributos };
                });
                setCurrentPeriodIndex(0);
            }
        } else {
            setFormData(prev => {
                if (prev.calculoTributos.length === 0) return prev;
                setCurrentPeriodIndex(0);
                return { ...prev, calculoTributos: [] };
            });
        }
    }, [formData.evtContProc.perprocini, formData.evtContProc.perprocfim]);

    // Inicializa/atualiza campos de ajuste GILRAT com base no período (por ano)
    useEffect(() => {
        const startStr = formData.evtContProc.perprocini;
        const endStr = formData.evtContProc.perprocfim;

        if (startStr && startStr.length === 7 && endStr && endStr.length === 7) {
            const [startMonth, startYear] = startStr.split('/').map(Number);
            const [endMonth, endYear] = endStr.split('/').map(Number);

            if (!isNaN(startMonth) && !isNaN(startYear) && !isNaN(endMonth) && !isNaN(endYear)) {
                const startY = startYear;
                const endY = endYear;
                if (startY <= endY) {
                    setGilratAdjustments(prev => {
                        const newAdj = {};
                        for (let y = startY; y <= endY; y++) {
                            const key = String(y);
                            if (prev && prev[key] !== undefined && prev[key] !== '') {
                                newAdj[key] = prev[key];
                            } else {
                                newAdj[key] = '1';
                            }
                        }
                        return newAdj;
                    });
                    return;
                }
            }
        }
        setGilratAdjustments({});
    }, [formData.evtContProc.perprocini, formData.evtContProc.perprocfim]);

    const formatCNPJ = (cnpj) => {
        const cleaned = ('' + cnpj).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,2})(\d{0,3})(\d{0,3})(\d{0,4})(\d{0,2})$/);
        if (!match) return cnpj;
        return !match[2] ? match[1] :
            match[1] + '.' + match[2] + '.' + match[3] + '/' + match[4] + (match[5] ? '-' + match[5] : '');
    };

    const formatProcessoJudicial = (processo) => {
        let cleaned = ('' + processo).replace(/\D/g, '');
        let formatted = '';

        if (cleaned.length > 0) {
            formatted += cleaned.substring(0, Math.min(7, cleaned.length));
            cleaned = cleaned.substring(7);
        }

        if (cleaned.length > 0) {
            formatted += '-' + cleaned.substring(0, Math.min(2, cleaned.length));
            cleaned = cleaned.substring(2);
        }

        if (cleaned.length > 0) {
            formatted += '.' + cleaned.substring(0, Math.min(4, cleaned.length));
            cleaned = cleaned.substring(4);
        }
        
        if (cleaned.length > 0) {
            formatted += '.' + cleaned.substring(0, Math.min(1, cleaned.length));
            cleaned = cleaned.substring(1);
        }

        if (cleaned.length > 0) {
            formatted += '.' + cleaned.substring(0, Math.min(2, cleaned.length));
            cleaned = cleaned.substring(2);
        }

        if (cleaned.length > 0) {
            formatted += '.' + cleaned.substring(0, Math.min(4, cleaned.length));
        }

        return formatted;
    };

    const formatCNAE = (cnae) => {
        const cleaned = ('' + cnae).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,4})(\d{0,1})(\d{0,2})$/);
        if (!match) return cnae;
        return !match[2] ? match[1] : match[1] + '-' + match[2] + (match[3] ? '/' + match[3] : '');
    };

    const formatNatJur = (natJur) => {
        const cleaned = ('' + natJur).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,3})(\d{0,1})$/);
        if (!match) return natJur;
        return !match[2] ? match[1] : match[1] + '-' + match[2];
    };

    const formatPeriod = (period) => {
        const cleaned = ('' + period).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,2})(\d{0,4})$/);
        if (!match) return period;
        return !match[2] ? match[1] : match[1] + '/' + match[2];
    };

    const formatCurrency = (value) => {
        const cleaned = ('' + value).replace(/\D/g, '');
        const integerPart = cleaned.slice(0, -2);
        const decimalPart = cleaned.slice(-2);
        const formattedIntegerPart = integerPart.replace(/(\d)(?=(\d{3})+(?!\d))/g, '$1.');
        return formattedIntegerPart + ',' + decimalPart;
    };

    const formatDate = (date) => {
        const cleaned = ('' + date).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,2})(\d{0,2})(\d{0,4})$/);
        if (!match) return date;
        return !match[2] ? match[1] : match[1] + '/' + match[2] + (match[3] ? '/' + match[3] : '');
    };

    const handleInputChange = (e) => {
        const { name, value, dataset } = e.target;
        const { section, index, subindex } = dataset;

        let formattedValue = value;

        switch (name) {
            case 'cpfTrab':
            case 'cpfDep':
                formattedValue = formatCPF(value);
                // Validar CPF se tiver 11 dígitos
                if (formattedValue.replace(/\D/g, '').length === 11) {
                    const validation = validateCPF(formattedValue);
                    setCpfCnpjErrors(prev => ({
                        ...prev,
                        [`${name}_${section || ''}_${index || ''}`]: validation.valid ? '' : validation.message
                    }));
                } else {
                    // Limpar erro se ainda não tem 11 dígitos
                    setCpfCnpjErrors(prev => ({
                        ...prev,
                        [`${name}_${section || ''}_${index || ''}`]: ''
                    }));
                }
                break;
            case 'nrinsc':
                if (formData.ideEmpregador.tplnsc === '1') {
                    formattedValue = formatCNPJ(value);
                    // Validar CNPJ se tiver 14 dígitos
                    if (formattedValue.replace(/\D/g, '').length === 14) {
                        const validation = validateCNPJ(formattedValue);
                        setCpfCnpjErrors(prev => ({
                            ...prev,
                            [`${name}_${section || ''}`]: validation.valid ? '' : validation.message
                        }));
                    } else {
                        setCpfCnpjErrors(prev => ({
                            ...prev,
                            [`${name}_${section || ''}`]: ''
                        }));
                    }
                } else {
                    formattedValue = formatCPF(value);
                    // Validar CPF se tiver 11 dígitos
                    if (formattedValue.replace(/\D/g, '').length === 11) {
                        const validation = validateCPF(formattedValue);
                        setCpfCnpjErrors(prev => ({
                            ...prev,
                            [`${name}_${section || ''}`]: validation.valid ? '' : validation.message
                        }));
                    } else {
                        setCpfCnpjErrors(prev => ({
                            ...prev,
                            [`${name}_${section || ''}`]: ''
                        }));
                    }
                }
                break;
            case 'nrlnsc':
                if (formData.ideAdv.tplnsc === '1') {
                    formattedValue = formatCNPJ(value);
                    // Validar CNPJ se tiver 14 dígitos
                    if (formattedValue.replace(/\D/g, '').length === 14) {
                        const validation = validateCNPJ(formattedValue);
                        setCpfCnpjErrors(prev => ({
                            ...prev,
                            [`${name}_${section || ''}`]: validation.valid ? '' : validation.message
                        }));
                    } else {
                        setCpfCnpjErrors(prev => ({
                            ...prev,
                            [`${name}_${section || ''}`]: ''
                        }));
                    }
                } else {
                    formattedValue = formatCPF(value);
                    // Validar CPF se tiver 11 dígitos
                    if (formattedValue.replace(/\D/g, '').length === 11) {
                        const validation = validateCPF(formattedValue);
                        setCpfCnpjErrors(prev => ({
                            ...prev,
                            [`${name}_${section || ''}`]: validation.valid ? '' : validation.message
                        }));
                    } else {
                        setCpfCnpjErrors(prev => ({
                            ...prev,
                            [`${name}_${section || ''}`]: ''
                        }));
                    }
                }
                break;
            case 'nrProcTrab':
                if (formData.evtContProc.tpProc === '1') {
                    formattedValue = formatProcessoJudicial(value);
                }
                break;
            case 'nrProcRet':
                if (formData.infoProcRet.tpProcRet === '2') {
                    formattedValue = formatProcessoJudicial(value);
                } else {
                    formattedValue = value.replace(/\D/g, '');
                }
                break;
            case 'codSusp':
                formattedValue = value.replace(/\D/g, '');
                break;
            case 'codCNAE':
                formattedValue = formatCNAE(value);
                break;
            case 'natJur':
                formattedValue = formatNatJur(value);
                break;
            case 'perRef':
            case 'perApurPgto':
            case 'perprocini':
            case 'perprocfim':
                formattedValue = formatPeriod(value);
                break;
            case 'dtLaudo':
            case 'dtNascto':
                formattedValue = formatDate(value);
                break;
            case 'vrBcCpMensal':
			case 'vrinss':
            case 'vrBcCp13':
			case 'vrinss13':
            case 'vrCR':
            case 'vrCR13':
            case 'vrRendTrib':
            case 'vrRendTrib13':
            case 'vrRendMoleGrave':
            case 'vrRendMoleGrave13':
            case 'vrRendIsen65':
            case 'vrRendIsen65Dec':
            case 'vrPrevOficial':
            case 'vrPrevOficial13':
            case 'vrJurosMora':
            case 'vrJurosMora13':
            case 'vlrRendIsenNTrib':
            case 'vlrDespCustas':
            case 'vlrDespAdvogados':
            case 'vlrAdv':
            case 'vlrDiarias':
            case 'vlrAjudaCusto':
            case 'vlrindResContrato':
            case 'vlrAbonoPec':
            case 'vlrAuxMoradia':
            case 'vlrDeducao':
            case 'vlrPensao':
            case 'vlrNRetido':
            case 'vlrDepJud':
            case 'vlrCmpAnoCal':
            case 'vlrCmpAnoAnt':
            case 'vlrRendSusp':
            case 'vlrDedSusp':
            case 'vlrDepenSusp':
                // Aplicar formatação de moeda
                if (!value || value === '') {
                    formattedValue = '';
                    break;
                }
                const cleanedValue = value.replace(/\D/g, '');
                if (cleanedValue.length === 0) {
                    formattedValue = '';
                } else {
                    const paddedValue = cleanedValue.padStart(3, '0');
                    const integerPart = paddedValue.slice(0, -2);
                    const decimalPart = paddedValue.slice(-2);
                    const formattedIntegerPart = integerPart.replace(/^0+/, '') || '0';
                    const finalInteger = formattedIntegerPart.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
                    formattedValue = finalInteger + ',' + decimalPart;
                }
                break;
            default:
                break;
        }

        if (section === 'calculoTributos') {
            const newCalculoTributos = [...formData.calculoTributos];
            newCalculoTributos[index][name] = formattedValue;
            setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
        } else if (section === 'infoCRContrib') {
            const newCalculoTributos = [...formData.calculoTributos];
            const currentContributions = newCalculoTributos[index].infoCRContrib;

            currentContributions[subindex][name] = formattedValue;

            if (name === 'tpCR') {
                const isDuplicate = currentContributions.some((contrib, i) => contrib.tpCR === formattedValue && i !== parseInt(subindex));
                if (isDuplicate) {
                    alert("Código de Receita já utilizado neste período.");
                    currentContributions[subindex][name] = '';
                } else {
                    const selectedCR = crData.find(cr => cr.tpCRcod === formattedValue);
                    if (selectedCR) {
                        currentContributions[subindex].descrRec = selectedCR.descricaoCR;
                    } else {
                        currentContributions[subindex].descrRec = '';
                    }
                }
            }

            setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
        } else if (section === 'dedSusp' || section === 'benefPen') {
            const newArray = [...formData[section]];
            newArray[index][name] = formattedValue;
            // Limpar valor ao selecionar "Selecione" em Tipo de Dedução
            if (section === 'dedSusp' && name === 'indTpDeducao' && formattedValue === '') {
                newArray[index].vlrDedSusp = '';
            }
            setFormData(prev => ({ ...prev, [section]: newArray }));
        } else if (section === 'infoDep') {
            setFormData(prevFormData => {
                const newInfoIRComplem = { ...prevFormData.infoIRComplem };
                const newInfoDepArray = [...newInfoIRComplem.infoDep];

                if (newInfoDepArray[index]) {
                    const updatedDep = { ...newInfoDepArray[index], [name]: formattedValue };
                    if (name === 'tpDep') {
                        const selectedDep = tipoDepenData.find(d => d.codigo === formattedValue);
                        updatedDep.descrDep = selectedDep ? selectedDep.descricao : '';
                    }
                    newInfoDepArray[index] = updatedDep;
                } else {
                    return prevFormData;
                }
                
                newInfoIRComplem.infoDep = newInfoDepArray;

                return {
                    ...prevFormData,
                    infoIRComplem: newInfoIRComplem
                };
            });
        } else if (section === 'infoCRIRRF') {
            const newInfoCRIRRF = [...formData.infoCRIRRF];
            
            // Validar duplicação de tpCR
            if (name === 'tpCR' && formattedValue !== '') {
                const isDuplicate = validateUniqueTpCR(formattedValue, parseInt(index));
                if (isDuplicate) {
                    alert("Código de Receita já utilizado. Por favor, selecione um código diferente.");
                    return;
                }
            }
            
            // Limpar campos ao selecionar "Selecione"
            if (name === 'tpCR' && formattedValue === '') {
                newInfoCRIRRF[index].vrCR = '';
                newInfoCRIRRF[index].vrCR13 = '';
            }
            
            newInfoCRIRRF[index][name] = formattedValue;
            setFormData(prev => ({ ...prev, infoCRIRRF: newInfoCRIRRF }));
        } else if (section === 'infoIR') {
            const newInfoIR = [...formData.infoIR];
            newInfoIR[index][name] = formattedValue;
            setFormData(prev => ({ ...prev, infoIR: newInfoIR }));
        } else if (section === 'dedDepen') {
            const newDedDepen = [...formData.dedDepen];
            
            // Limpar campos ao selecionar "Selecione"
            if (name === 'tpRend' && formattedValue === '') {
                newDedDepen[index].cpfDep = '';
                newDedDepen[index].vlrDeducao = '';
            }
            
            // Validar ao alterar CPF
            if (name === 'cpfDep' && formattedValue !== '') {
                const validation = validateDedDepen(newDedDepen[index].tpRend, formattedValue, parseInt(index));
                if (!validation.valid) {
                    alert(validation.message);
                    return;
                }
            }
            
            newDedDepen[index][name] = formattedValue;
            setFormData(prev => ({ ...prev, dedDepen: newDedDepen }));
        } else if (section === 'penAlim') {
            const newPenAlim = [...formData.penAlim];
            
            // Limpar campos ao selecionar "Selecione"
            if (name === 'tpRend' && formattedValue === '') {
                newPenAlim[index].cpfDep = '';
                newPenAlim[index].vlrPensao = '';
            }
            
            // Validar ao alterar CPF
            if (name === 'cpfDep' && formattedValue !== '') {
                const validation = validatePenAlim(newPenAlim[index].tpRend, formattedValue, parseInt(index));
                if (!validation.valid) {
                    alert(validation.message);
                    return;
                }
            }
            
            newPenAlim[index][name] = formattedValue;
            setFormData(prev => ({ ...prev, penAlim: newPenAlim }));
        } else if (section) {
            setFormData(prev => {
                const newSection = {
                    ...prev[section],
                    [name]: formattedValue,
                };
                
                // Limpar campos IRRF ao selecionar "Selecione" no Código da Receita
                if (section === 'infoCRIRRF' && name === 'tpCR' && formattedValue === '') {
                    newSection.vrCR = '';
                    newSection.vrCR13 = '';
                }
                
                return {
                    ...prev,
                    [section]: newSection,
                };
            });
        }
    };

    const handleFieldChange = (e) => {
        const { name, value, dataset } = e.target;
        const { section, index } = dataset;

        let newFormData = { ...formData };

        if (section === 'ideEmpregador' && name === 'tplnsc') {
            newFormData.ideEmpregador.nrinsc = '';
        }

        if (section === 'evtContProc' && name === 'tpProc') {
            newFormData.evtContProc.nrProcTrab = '';
        }

        if (section === 'ideAdv' && name === 'tplnsc') {
            newFormData.ideAdv.nrlnsc = '';
        }

        // Tratamento para arrays
        if (section === 'infoCRIRRF') {
            const newInfoCRIRRF = [...formData.infoCRIRRF];
            
            // Validar duplicação de tpCR
            if (name === 'tpCR' && value !== '') {
                const isDuplicate = validateUniqueTpCR(value, parseInt(index));
                if (isDuplicate) {
                    alert("Código de Receita já utilizado. Por favor, selecione um código diferente.");
                    return;
                }
            }
            
            // Limpar campos ao selecionar "Selecione"
            if (name === 'tpCR' && value === '') {
                newInfoCRIRRF[index].vrCR = '';
                newInfoCRIRRF[index].vrCR13 = '';
            }
            
            newInfoCRIRRF[index][name] = value;
            setFormData(prev => ({ ...prev, infoCRIRRF: newInfoCRIRRF }));
            return;
        }

        if (section === 'dedDepen') {
            const newDedDepen = [...formData.dedDepen];
            
            // Limpar campos ao selecionar "Selecione"
            if (name === 'tpRend' && value === '') {
                newDedDepen[index].cpfDep = '';
                newDedDepen[index].vlrDeducao = '';
            }
            
            newDedDepen[index][name] = value;
            setFormData(prev => ({ ...prev, dedDepen: newDedDepen }));
            return;
        }

        if (section === 'penAlim') {
            const newPenAlim = [...formData.penAlim];
            
            // Limpar campos ao selecionar "Selecione"
            if (name === 'tpRend' && value === '') {
                newPenAlim[index].cpfDep = '';
                newPenAlim[index].vlrPensao = '';
            }
            
            newPenAlim[index][name] = value;
            setFormData(prev => ({ ...prev, penAlim: newPenAlim }));
            return;
        }

        // Tratamento para objetos
        // Limpar campos IRRF ao selecionar "Selecione" no Código da Receita (não usado mais, mantido para compatibilidade)
        if (section === 'infoCRIRRF' && name === 'tpCR' && value === '') {
            newFormData.infoCRIRRF.vrCR = '';
            newFormData.infoCRIRRF.vrCR13 = '';
        }

        // Limpar campos Deduções de Dependentes ao selecionar "Selecione" (não usado mais, mantido para compatibilidade)
        if (section === 'dedDepen' && name === 'tpRend' && value === '') {
            newFormData.dedDepen.cpfDep = '';
            newFormData.dedDepen.vlrDeducao = '';
        }

        // Limpar campos Pensão Alimentícia ao selecionar "Selecione" (não usado mais, mantido para compatibilidade)
        if (section === 'penAlim' && name === 'tpRend' && value === '') {
            newFormData.penAlim.cpfDep = '';
            newFormData.penAlim.vlrPensao = '';
        }

        // Limpar campos Processos de Não Retenção ao selecionar "Selecione"
        if (section === 'infoProcRet' && name === 'tpProcRet' && value === '') {
            newFormData.infoProcRet.nrProcRet = '';
            newFormData.infoProcRet.codSusp = '';
        }

        // Limpar campos Valores ao selecionar "Selecione" em Indicador de Apuração
        if (section === 'infoValores' && name === 'indApuracao' && value === '') {
            newFormData.infoValores.vlrNRetido = '';
            newFormData.infoValores.vlrDepJud = '';
            newFormData.infoValores.vlrCmpAnoCal = '';
            newFormData.infoValores.vlrCmpAnoAnt = '';
            newFormData.infoValores.vlrRendSusp = '';
        }

        if (section) {
            newFormData[section][name] = value;
        }

        setFormData(newFormData);
    };

    const addContribution = (periodIndex) => {
        const newCalculoTributos = [...formData.calculoTributos];
        newCalculoTributos[periodIndex].infoCRContrib.push({ tpCR: '', vrCR: '', descrRec: '' });
        setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
        // Focar no campo Receita vazio após adicionar
        setTimeout(() => {
            const newIndex = newCalculoTributos[periodIndex].infoCRContrib.length - 1;
            if (receitaRefs.current[newIndex]) {
                receitaRefs.current[newIndex].focus();
            }
        }, 100);
    };

    const removeContribution = (periodIndex, contribIndex) => {
        const newCalculoTributos = [...formData.calculoTributos];
        newCalculoTributos[periodIndex].infoCRContrib.splice(contribIndex, 1);
        setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
    };

    const addDedSusp = () => {
        setFormData(prev => ({ ...prev, dedSusp: [...prev.dedSusp, { indTpDeducao: '', vlrDedSusp: '' }] }));
    };

    const removeDedSusp = (index) => {
        const newDedSusp = [...formData.dedSusp];
        newDedSusp.splice(index, 1);
        setFormData(prev => ({ ...prev, dedSusp: newDedSusp }));
    };

    const addBenefPen = () => {
        setFormData(prev => ({ ...prev, benefPen: [...prev.benefPen, { cpfDep: '', vlrDepenSusp: '' }] }));
    };

    const removeBenefPen = (index) => {
        const newBenefPen = [...formData.benefPen];
        newBenefPen.splice(index, 1);
        setFormData(prev => ({ ...prev, benefPen: newBenefPen }));
    };

    const addInfoDep = () => {
        const newInfoIRComplem = { ...formData.infoIRComplem };
        newInfoIRComplem.infoDep = [...newInfoIRComplem.infoDep, { cpfDep: '', dtNascto: '', nome: '', depIRRF: '', tpDep: '', descrDep: '' }];
        setFormData(prev => ({ ...prev, infoIRComplem: newInfoIRComplem }));
    };

    const removeInfoDep = (index) => {
        const newInfoIRComplem = { ...formData.infoIRComplem };
        newInfoIRComplem.infoDep.splice(index, 1);
        setFormData(prev => ({ ...prev, infoIRComplem: newInfoIRComplem }));
    };

    // Funções para gerenciar infoCRIRRF e infoIR (pareados)
    const addInfoCRIRRF = () => {
        setFormData(prev => {
            const newCRIRRF = [...prev.infoCRIRRF];
            const newIR = [...prev.infoIR];
            
            // Adicionar novo código de receita com campos vazios
            newCRIRRF.push({ tpCR: '', vrCR: '', vrCR13: '' });
            
            // Adicionar novo conjunto de campos IR com valores vazios
            newIR.push({ 
                vrRendTrib: '', 
                vrRendTrib13: '', 
                vrRendMoleGrave: '', 
                vrRendMoleGrave13: '', 
                vrRendIsen65: '', 
                vrRendIsen65Dec: '', 
                vrPrevOficial: '', 
                vrPrevOficial13: '', 
                vrJurosMora: '', 
                vrJurosMora13: '', 
                vlrRendIsenNTrib: '', 
                descRedimentolsenNTrib: '' 
            });
            
            return {
                ...prev,
                infoCRIRRF: newCRIRRF,
                infoIR: newIR
            };
        });
    };

    const removeInfoCRIRRF = (index) => {
        const newInfoCRIRRF = [...formData.infoCRIRRF];
        const newInfoIR = [...formData.infoIR];
        newInfoCRIRRF.splice(index, 1);
        newInfoIR.splice(index, 1);
        setFormData(prev => ({ ...prev, infoCRIRRF: newInfoCRIRRF, infoIR: newInfoIR }));
    };

    // Validação de tpCR duplicado
    const validateUniqueTpCR = (tpCR, currentIndex) => {
        return formData.infoCRIRRF.some((item, idx) => item.tpCR === tpCR && idx !== currentIndex);
    };

    // Funções para gerenciar dedDepen
    const addDedDepen = () => {
        setFormData(prev => ({ ...prev, dedDepen: [...prev.dedDepen, { tpRend: '', cpfDep: '', vlrDeducao: '' }] }));
    };

    const removeDedDepen = (index) => {
        const newDedDepen = [...formData.dedDepen];
        newDedDepen.splice(index, 1);
        setFormData(prev => ({ ...prev, dedDepen: newDedDepen }));
    };

    // Validação: mesmo tpRend → CPF diferente; tpRend diferente → pode repetir CPF
    const validateDedDepen = (tpRend, cpfDep, currentIndex) => {
        if (!tpRend || !cpfDep) return { valid: true, message: '' };
        
        const duplicates = formData.dedDepen.filter((item, idx) => 
            idx !== currentIndex && item.cpfDep === cpfDep && item.tpRend === tpRend
        );
        
        if (duplicates.length > 0) {
            return { 
                valid: false, 
                message: 'CPF já utilizado para este tipo de rendimento. Para o mesmo tipo de rendimento, use CPFs diferentes.' 
            };
        }
        
        return { valid: true, message: '' };
    };

    // Funções para gerenciar penAlim
    const addPenAlim = () => {
        setFormData(prev => ({ ...prev, penAlim: [...prev.penAlim, { tpRend: '', cpfDep: '', vlrPensao: '' }] }));
    };

    const removePenAlim = (index) => {
        const newPenAlim = [...formData.penAlim];
        newPenAlim.splice(index, 1);
        setFormData(prev => ({ ...prev, penAlim: newPenAlim }));
    };

    // Validação: mesmo tpRend → CPF diferente; tpRend diferente → pode repetir CPF
    const validatePenAlim = (tpRend, cpfDep, currentIndex) => {
        if (!tpRend || !cpfDep) return { valid: true, message: '' };
        
        const duplicates = formData.penAlim.filter((item, idx) => 
            idx !== currentIndex && item.cpfDep === cpfDep && item.tpRend === tpRend
        );
        
        if (duplicates.length > 0) {
            return { 
                valid: false, 
                message: 'CPF já utilizado para este tipo de rendimento. Para o mesmo tipo de rendimento, use CPFs diferentes.' 
            };
        }
        
        return { valid: true, message: '' };
    };


    const getNrInscMaxLength = () => {
        return formData.ideEmpregador.tplnsc === '1' ? 18 : 14;
    };

    const getNrInscAdvMaxLength = () => {
        return formData.ideAdv.tplnsc === '1' ? 18 : 14;
    };

    const formatDataForBackend = (data) => {
        console.log('🔍 DEBUG formatDataForBackend: Recebendo data.calculoTributos:', JSON.stringify(data.calculoTributos, null, 2));
        
        const unformatCurrency = (val) => {
            if (typeof val !== 'string' || val === '') return '';
            // If a comma is present, assume it's the decimal separator (pt-BR style)
            if (val.includes(',')) {
                return val.replace(/\./g, '').replace(',', '.');
            }
            // Otherwise, assume it's already in the correct format (e.g., "1234.56")
            return val;
        };

        const dataToSend = JSON.parse(JSON.stringify(data));

        const applyUnformat = (obj) => {
            if (!obj) return;
            if (Array.isArray(obj)) {
                obj.forEach(item => applyUnformat(item));
            } else if (typeof obj === 'object') {
                for (const key in obj) {
                    if (obj.hasOwnProperty(key)) {
                        if (key.startsWith('vr') || key.startsWith('vlr')) {
                            obj[key] = unformatCurrency(obj[key]);
                        } else {
                            applyUnformat(obj[key]);
                        }
                    }
                }
            }
        };

        applyUnformat(dataToSend);

        const { infoCRIRRF, infoIR, infoRRA, despProcJud, ideAdv, rendIsen0561, dedDepen, penAlim, infoProcRet, infoValores, dedSusp, benefPen, ...restOfData } = dataToSend;

        // Processar múltiplos códigos de receita
        const processedInfoCRIRRFs = [];
        
        if (Array.isArray(infoCRIRRF) && infoCRIRRF.length > 0) {
            for (let i = 0; i < infoCRIRRF.length; i++) {
                const crirrf = infoCRIRRF[i];
                const ir = Array.isArray(infoIR) && infoIR[i] ? infoIR[i] : {};
                const dd = Array.isArray(dedDepen) && dedDepen[i] ? dedDepen[i] : {};
                const pa = Array.isArray(penAlim) && penAlim[i] ? penAlim[i] : {};
                
                // Pular se tpCR estiver vazio
                if (!crirrf.tpCR || crirrf.tpCR === '') {
                    continue;
                }
                
                let newInfoCRIRRF = { ...crirrf };

                // Processar InfoIR
                let newInfoIR = { ...ir };
                if (Object.values(newInfoIR).some(val => val !== '')) {
                    let newRendIsen0561 = { ...rendIsen0561 };
                    if (Object.values(newRendIsen0561).some(val => val !== '')) {
                        newInfoIR.rendIsen0561 = newRendIsen0561;
                    }
                    newInfoCRIRRF.infoIR = newInfoIR;
                }

                // Processar InfoRRA (apenas no primeiro código)
                if (i === 0) {
                    let newInfoRRA = { ...infoRRA };
                    if (Object.values(newInfoRRA).some(val => val !== '')) {
                        let newDespProcJud = { ...despProcJud };
                        if (Object.values(newDespProcJud).some(val => val !== '')) {
                            newInfoRRA.despProcJud = newDespProcJud;
                        }
                        // Só incluir ideAdv se nrlnsc E vlrAdv estiverem preenchidos
                        if (ideAdv.nrlnsc && ideAdv.nrlnsc !== '' && ideAdv.vlrAdv && ideAdv.vlrAdv !== '') {
                            newInfoRRA.ideAdv = [ideAdv];
                        } else {
                            newInfoRRA.ideAdv = [];
                        }
                        newInfoCRIRRF.infoRRA = newInfoRRA;
                    }
                }

                // Processar DedDepen
                let newDedDepen = { ...dd };
                if (Object.values(newDedDepen).some(val => val !== '')) {
                    newInfoCRIRRF.dedDepen = newDedDepen;
                }

                // Processar PenAlim
                let newPenAlim = { ...pa };
                if (Object.values(newPenAlim).some(val => val !== '')) {
                    newInfoCRIRRF.penAlim = newPenAlim;
                }

                // Processar InfoProcRet (apenas no primeiro código)
                if (i === 0) {
                    let newInfoProcRet = { ...infoProcRet };
                    if (Object.values(newInfoProcRet).some(val => val !== '')) {
                        let newInfoValores = { ...infoValores };
                        if (Object.values(newInfoValores).some(val => val !== '')) {
                            newInfoValores.dedSusp = dedSusp.filter(item => Object.values(item).some(val => val !== ''));
                            newInfoValores.dedSusp.forEach(d => {
                                const relatedBenefPens = benefPen.filter(bp => bp.codSusp === d.codSusp);
                                if (relatedBenefPens.length > 0) {
                                    d.benefPen = relatedBenefPens;
                                } else {
                                    d.benefPen = [];
                                }
                            });
                            newInfoProcRet.infoValores = newInfoValores;
                        }
                        newInfoCRIRRF.infoProcRet = newInfoProcRet;
                    }
                }
                
                processedInfoCRIRRFs.push(newInfoCRIRRF);
            }
        }
        
        return {
            ...restOfData,
            infoCRIRRF: processedInfoCRIRRFs.length > 0 ? processedInfoCRIRRFs : undefined,
        };
    };

    const handleSave = async () => {
        console.log('🔴 BOTÃO SALVAR CLICADO!');
        
        if (!perms.canSave) {
            console.log('⚠️ Usuário sem permissão para salvar');
            setMessage('Ação não permitida para seu perfil.');
            return;
        }
        
        console.log('✅ Permissões OK');
        
        if (isSaving) {
            console.log('⚠️ Já está salvando...');
            return;
        }
        
        console.log('✅ Não está salvando ainda');
        
        // Verificar erros de CPF/CNPJ antes de salvar
        if (hasValidationErrors()) {
            console.log('⚠️ Tem erros de validação CPF/CNPJ');
            const errorMessages = Object.entries(cpfCnpjErrors)
                .filter(([key, value]) => value !== '')
                .map(([key, value]) => value)
                .join('\n');
            
            alert(`⚠️ Existem erros de validação:\n\n${errorMessages}\n\nPor favor, corrija os campos destacados em vermelho antes de salvar.`);
            setMessage('Por favor, corrija os erros de CPF/CNPJ antes de salvar.');
            return;
        }
        
        console.log('✅ Sem erros de CPF/CNPJ');
        
        setIsSaving(true);
        
        const isFormValid = validateForm();
        
        console.log('📋 Validação do formulário:', isFormValid);
        
        if (!isFormValid) {
            // Construir lista de campos com erro para exibir no alert
            const errorFields = [];
            
            // Campos obrigatórios básicos
            if (!formData.ideEmpregador.tplnsc || formData.ideEmpregador.tplnsc === '') {
                errorFields.push('• Tipo de Inscrição do Empregador (aba Empregador)');
            }
            if (!formData.ideEmpregador.nrinsc || formData.ideEmpregador.nrinsc.replace(/\D/g, '') === '') {
                errorFields.push('• Número de Inscrição do Empregador (aba Empregador)');
            }
            if (!formData.ideEmpregador.codCNAE || formData.ideEmpregador.codCNAE.replace(/\D/g, '') === '') {
                errorFields.push('• Código CNAE (aba Empregador)');
            }
            if (!formData.ideEmpregador.natJur || formData.ideEmpregador.natJur === '') {
                errorFields.push('• Natureza Jurídica (aba Empregador)');
            }
            if (!formData.ideEmpregador.fae_id || formData.ideEmpregador.fae_id === '') {
                errorFields.push('• Alíquota FAE (aba Empregador)');
            }
            if (!formData.evtContProc.nrProcTrab || formData.evtContProc.nrProcTrab.replace(/\D/g, '') === '') {
                errorFields.push('• Número do Processo Trabalhista (aba Processo)');
            }
            if (!formData.evtContProc.perApurPgto || formData.evtContProc.perApurPgto === '') {
                errorFields.push('• Período de Apuração/Pagamento (aba Processo)');
            }
            if (!formData.evtContProc.ideSeqProc || formData.evtContProc.ideSeqProc === '') {
                errorFields.push('• Sequencial do Processo (aba Processo)');
            }
            if (!formData.evtContProc.perprocini || formData.evtContProc.perprocini === '') {
                errorFields.push('• Período Inicial do Processo (aba Processo)');
            }
            if (!formData.evtContProc.perprocfim || formData.evtContProc.perprocfim === '') {
                errorFields.push('• Período Final do Processo (aba Processo)');
            }
            if (!formData.ideTrab.cpfTrab || formData.ideTrab.cpfTrab.replace(/\D/g, '') === '') {
                errorFields.push('• CPF do Trabalhador (aba Trabalhador)');
            }
            
            // RRA - tpCR 188951
            const tpCRInfoCRIRRF = getInfoCRIRRFtpCR();
            if (tpCRInfoCRIRRF === '188951') {
                if (!formData.infoRRA.descRRA || formData.infoRRA.descRRA === '') {
                    errorFields.push('• Descrição RRA (aba RRA)');
                }
                if (!formData.infoRRA.qtdMesesRRA || formData.infoRRA.qtdMesesRRA === '') {
                    errorFields.push('• Quantidade de Meses RRA (aba RRA)');
                }
            }
            
            // Validação de Dependentes (se nome preenchido, outros campos são obrigatórios)
            if (formData.infoIRComplem && formData.infoIRComplem.infoDep && formData.infoIRComplem.infoDep.length > 0) {
                formData.infoIRComplem.infoDep.forEach((dep, index) => {
                    if (dep.nome && dep.nome !== '') {
                        if (!dep.cpfDep || dep.cpfDep.replace(/\D/g, '') === '') {
                            errorFields.push(`• CPF do Dependente ${index + 1} (aba Dependentes)`);
                        }
                        if (!dep.dtNascto || dep.dtNascto === '') {
                            errorFields.push(`• Data de Nascimento do Dependente ${index + 1} (aba Dependentes)`);
                        }
                        if (!dep.depIRRF || dep.depIRRF === '') {
                            errorFields.push(`• Indicador Dependente IRRF ${index + 1} (aba Dependentes)`);
                        }
                    }
                });
            }
            
            // Validação: Rendimentos Isentos não permitidos quando tpCR !== 056152
            if (validationErrors.rendIsen0561_notAllowed) {
                errorFields.push('• Rendimentos Isentos não são permitidos quando Código de Receita não é 056152 (aba Rend. Isentos)');
            }
            
            // Exibir alert com detalhes dos erros
            if (errorFields.length > 0) {
                alert(`⚠️ CAMPOS OBRIGATÓRIOS NÃO PREENCHIDOS:\n\n${errorFields.join('\n')}\n\nOs campos com erro estão destacados em vermelho.`);
            } else {
                alert('⚠️ Existem erros de validação. Verifique os campos destacados em vermelho.');
            }
            
            setMessage('Por favor, corrija os campos destacados em vermelho.');
            setIsSaving(false);
            return;
        }

        try {
            console.log('🚀 Iniciando preparação dos dados...');
            
            // Atualizar formData com os valores dos estados de parcelamento e lançamento manual
            const updatedFormData = {
                ...formData,
                ideTrab: {
                    ...formData.ideTrab,
                    has_installment: hasInstallment,
                    installment_type: installmentType || null,
                    num_installments: numInstallments && numInstallments !== '' ? parseInt(numInstallments, 10) : null,
                    manual_entry_mode: manualEntryMode || null
                }
            };
            
            console.log('✅ FormData atualizado');
            console.log('🔍 DEBUG: formData.calculoTributos ANTES de formatar:', JSON.stringify(formData.calculoTributos, null, 2));

            const unformattedFormData = formatDataForBackend(updatedFormData);
            console.log('✅ Dados formatados para backend');
            logger.log('Dados formatados:', unformattedFormData);

            // transforma gilratAdjustments (obj) em array [{ ano, percentual }]
            const adjustmentsArray = Object.entries(gilratAdjustments || {})
                .filter(([ano, val]) => val !== '' && val !== undefined && val !== null)
                .map(([ano, val]) => ({
                    ano: parseInt(ano, 10),
                    percentual: parseFloat(String(val).replace(/\./g, '').replace(',', '.')) || 0
                }));

            const dataToSend = {
                ...unformattedFormData,
                gilrat_adjustments: adjustmentsArray.length > 0 ? adjustmentsArray : undefined,
                result_calcs: calculationResults,
                // NÃO enviar result_calcs ao salvar
            };
            
            logger.log('Dados a enviar:', dataToSend);
            logger.log('infoCRIRRF detalhes:', JSON.stringify(dataToSend.infoCRIRRF, null, 2));
            logger.log('Tipo de tpCR:', typeof dataToSend.infoCRIRRF?.tpCR, '- Valor:', dataToSend.infoCRIRRF?.tpCR, '(deve ser string)');
            logger.log('Headers:', getAuthHeaders());
            logger.log('Enviando requisição para: http://localhost:8001/evtcontproc/');
            
            console.log('🚀 PRESTES A FAZER axios.post...');
            console.log('🔍 DEBUG: calculoTributos sendo enviados:', JSON.stringify(dataToSend.calculoTributos, null, 2));
            console.log('🔍 DEBUG: Primeiro período infoCRContrib:', dataToSend.calculoTributos?.[0]?.infoCRContrib);

            const response = await axios.post('http://localhost:8001/evtcontproc/', dataToSend, { 
                headers: getAuthHeaders(),
                timeout: 120000 // 120 segundos (2 minutos)
            });
            logger.log('Resposta do servidor:', response);
            
            if (response.status === 200 && response.data) {
                setMessage('Dados salvos com sucesso!');
                logger.log('Dados salvos com sucesso!');
                logger.log('Dados retornados pelo backend:', JSON.stringify(response.data, null, 2));
                
                try {
                    // Use the data returned from the save operation as the new source of truth
                    const formattedData = formatBackendData(response.data);
                    setFormData(formattedData);

                    // Carregar estados de parcelamento e lançamento manual
                    setHasInstallment(response.data.has_installment || false);
                    setInstallmentType(response.data.installment_type || 'mensal');
                    setNumInstallments(response.data.num_installments || 1);
                    setManualEntryMode(response.data.manual_entry_mode || null);

                    // Salvar CPF do trabalhador no localStorage para ser usado em Configurações
                    if (formattedData.ideTrab.cpfTrab) {
                        localStorage.setItem('last_worker_cpf', formattedData.ideTrab.cpfTrab);
                    }

                    if (response.data.ajuste_gilrat) {
                        const adjustments = response.data.ajuste_gilrat.reduce((acc, item) => {
                            acc[item.ano] = String(item.percentual).replace('.', ',');
                            return acc;
                        }, {});
                        setGilratAdjustments(adjustments);
                    } else {
                        setGilratAdjustments({});
                    }

                    if (response.data.result_calcs) {
                        setCalculationResults(response.data.result_calcs);
                    } else {
                        setCalculationResults([]);
                    }

                    // exit edit mode after successful save
                    setIsEditing(false);
                    setOriginalFormData(null);
                    
                    // Limpar formulário após salvamento bem-sucedido
                    setTimeout(() => {
                        clearForm();
                    }, 2000); // Aguarda 2 segundos para o usuário ver a mensagem de sucesso
                } catch (formatError) {
                    console.error('Erro ao formatar dados retornados:', formatError);
                    // Mesmo com erro de formatação, considere salvo
                    setMessage('Dados salvos com sucesso! (Recarregue a página para ver os dados atualizados)');
                    
                    // Limpar formulário mesmo com erro de formatação
                    setTimeout(() => {
                        clearForm();
                    }, 2000);
                } finally {
                    setIsSaving(false);
                }
            }
        } catch (error) {
            console.error('Erro ao salvar:', error);
            console.error('Detalhes do erro:', error.response);
            console.error('Dados do erro:', error.response?.data);
            
            // Se for array de erros de validação, mostrar cada um
            if (Array.isArray(error.response?.data?.detail)) {
                console.error('Erros de validação:');
                error.response.data.detail.forEach((err, idx) => {
                    console.error(`  ${idx + 1}.`, err);
                });
            }
            
            let errorMessage = 'Erro desconhecido';
            if (error.code === 'ECONNABORTED') {
                errorMessage = 'Timeout: O servidor demorou muito para responder';
            } else if (error.response?.data?.detail) {
                // Se for array, formatar como lista
                if (Array.isArray(error.response.data.detail)) {
                    errorMessage = 'Erros de validação:\n' + error.response.data.detail.map((err, idx) => 
                        `${idx + 1}. ${err.loc ? err.loc.join(' → ') : 'Campo desconhecido'}: ${err.msg}`
                    ).join('\n');
                } else {
                    // Extrair a mensagem de detalhe do backend
                    errorMessage = error.response.data.detail;
                }
            } else if (error.response?.data) {
                errorMessage = JSON.stringify(error.response.data);
            } else if (error.message) {
                errorMessage = error.message;
            }
            
            setMessage(`Erro ao salvar os dados: ${errorMessage}`);
        } finally {
            setIsSaving(false);
        }
    };

    const clearForm = () => {
        setFormData(formatBackendData(null));
        setGilratAdjustments({});
        setCalculationResults([]);
        setIsEditing(true);
        setOriginalFormData(null);
        // Limpar estados de lançamentos manuais e parcelamento
        setManualEntryMode(null);
        setHasInstallment(false);
        setInstallmentType('');
        setNumInstallments('');
        setVisitedTabs(new Set(['empregador'])); // Reset visited tabs
        setMessage('Formulário limpo para novo lançamento.');
    };

    const handleClearForm = () => {
        if (!window.confirm('Deseja limpar o formulário para um novo lançamento? Os dados salvos no sistema permanecem intactos.')) return;
        clearForm();
        // Ir para aba Empregador e focar no campo Tipo de Inscrição
        handleTabChange('empregador');
    };

    const handleEditToggle = () => {
        if (!perms.canEdit) {
            setMessage('Ação não permitida para seu perfil.');
            return;
        }
        // enter edit mode and snapshot current data
        setOriginalFormData(JSON.parse(JSON.stringify(formData)));
        setIsEditing(true);
        setMessage('Modo edição ativado. Faça as alterações e clique em Salvar.');
    };

    // Cancelar edição não utilizado

    const handleDeleteAll = async () => {
        if (!perms.canDelete) {
            setMessage('Ação não permitida para seu perfil.');
            return;
        }
        const cpfToDelete = formData.ideTrab.cpfTrab;
        if (!cpfToDelete) {
            setMessage('Por favor, informe o CPF do Trabalhador para excluir os dados.');
            return;
        }

        // Verificar se existe envio com sucesso no Repositório WebService (PS ou RS)
        try {
            const cleanCpf = cpfToDelete.replace(/\D/g, '');
            const reposResponse = await axios.get(
                `http://localhost:8001/repos-webservice/${cleanCpf}`,
                { headers: getAuthHeaders() }
            );
            
            if (reposResponse.data && reposResponse.data.length > 0) {
                // Verificar se algum registro tem status PS (Processado com Sucesso) ou RS (Retificado com Sucesso)
                const hasSuccessfulSubmission = reposResponse.data.some(item => 
                    item.status === 'PS' || item.status === 'RS'
                );
                
                if (hasSuccessfulSubmission) {
                    setMessage('⚠️ O registro não pode ser excluído!!! Há um envio e retorno do e-Social com SUCESSO!!!');
                    alert('⚠️ O registro não pode ser excluído!!!\n\nHá um envio e retorno do e-Social com SUCESSO!!!\n\nPara excluir, primeiro é necessário enviar um evento de exclusão (S-3500) ao eSocial.');
                    return;
                }
            }
        } catch (error) {
            // Se der erro na consulta (404 = não existe registro), continuar com a exclusão
            if (error.response?.status !== 404) {
                console.error('Erro ao verificar Repositório WebService:', error);
            }
        }

        if (!window.confirm(`Tem certeza que deseja EXCLUIR TODOS os dados cadastrados para o CPF ${cpfToDelete}? Esta ação não pode ser desfeita.`)) return;
        try {
            setMessage('Excluindo todos os dados do trabalhador...');
            const response = await axios.delete(`http://localhost:8001/calculation/${cpfToDelete.replace(/\D/g, '')}`, { headers: getAuthHeaders() });
            if (response.status === 200) {
                // Clear form after deletion with success message
                setMessage('Todos os dados foram excluídos com sucesso! Formulário será limpo...');
                setTimeout(() => clearForm(), 1500);
            } else {
                setMessage('Erro ao excluir os dados.');
            }
        } catch (err) {
            setMessage('Erro ao excluir os dados. Veja o log do servidor.');
        }
    };

    const handleQuery = async (cpf) => {
        const cpfToQuery = cpf || formData.ideTrab.cpfTrab;
        if (!cpfToQuery) {
            setMessage('Por favor, informe o CPF do Trabalhador para realizar a consulta.');
            return;
        }

        try {
            setMessage('Consultando dados...');
            // Query the detailed worker record from the evtcontproc endpoint
            const response = await axios.get(`http://localhost:8001/evtcontproc/${cpfToQuery.replace(/\D/g, '')}`, { headers: getAuthHeaders() });
            if (response.status === 200) {
                const formattedData = formatBackendData(response.data);
                setFormData(formattedData);

                // Carregar estados de parcelamento e lançamento manual
                setHasInstallment(response.data.has_installment || false);
                setInstallmentType(response.data.installment_type || 'mensal');
                setNumInstallments(response.data.num_installments || 1);
                setManualEntryMode(response.data.manual_entry_mode || null);

                if (response.data.ajuste_gilrat) {
                    const adjustments = response.data.ajuste_gilrat.reduce((acc, item) => {
                        acc[item.ano] = String(item.percentual).replace('.', ',');
                        return acc;
                    }, {});
                    setGilratAdjustments(adjustments);
                } else {
                    setGilratAdjustments({});
                }

                if (response.data.result_calcs) {
                    setCalculationResults(response.data.result_calcs);
                } else {
                    setCalculationResults([]);
                }

                // Se tem parcelamento IRRF, carregar automaticamente os dados
                if (response.data.has_installment) {
                    try {
                        const parcelamentoResponse = await axios.get(
                            `http://localhost:8001/api/parcelamento/${cpfToQuery.replace(/\D/g, '')}/detalhes`,
                            { headers: getAuthHeaders() }
                        );
                        if (parcelamentoResponse.status === 200 && parcelamentoResponse.data) {
                            setParcelamentoIRRFData(parcelamentoResponse.data);
                        }
                    } catch (parcelamentoError) {
                        // Não exibir erro se não encontrar parcelamento
                        logger.log('Parcelamento IRRF não encontrado:', parcelamentoError.message);
                        setParcelamentoIRRFData(null);
                    }
                } else {
                    setParcelamentoIRRFData(null);
                }

                setMessage('Dados consultados e carregados com sucesso!');
                setIsEditing(false); // Lock form after successful query
            } else {
                setMessage(`Registro não encontrado: ${response.status} - ${response.statusText}`);
                setGilratAdjustments({});
                setCalculationResults([]);
            }
        } catch (error) {
            const errorMessage = error.response ? JSON.stringify(error.response.data) : error.message;
            setMessage(`Erro ao consultar os dados: ${errorMessage}`);
            setGilratAdjustments({});
            setCalculationResults([]);
        }
    };

    const handleDeleteCalculation = async () => {
        const cpfToDelete = formData.ideTrab.cpfTrab;
        if (!cpfToDelete) {
            setMessage('Por favor, informe o CPF do Trabalhador para excluir o cálculo.');
            return;
        }
        
        // Verificar se existe envio com sucesso no Repositório WebService
        try {
            const cleanCpf = cpfToDelete.replace(/\D/g, '');
            const reposResponse = await axios.get(
                `http://localhost:8001/repos-webservice/${cleanCpf}`,
                { headers: getAuthHeaders() }
            );
            
            if (reposResponse.data && reposResponse.data.length > 0) {
                // Verificar se algum registro tem status PS (Processado com Sucesso) ou RS (Retificado com Sucesso)
                const hasSuccessfulSubmission = reposResponse.data.some(item => 
                    item.status === 'PS' || item.status === 'RS'
                );
                
                if (hasSuccessfulSubmission) {
                    setMessage('⚠️ O registro não pode ser excluído!!! Há um envio e retorno do e-Social com SUCESSO!!!');
                    alert('⚠️ O registro não pode ser excluído!!!\n\nHá um envio e retorno do e-Social com SUCESSO!!!\n\nPara excluir, primeiro é necessário enviar um evento de exclusão (S-3500) ao eSocial.');
                    return;
                }
            }
        } catch (error) {
            // Se der erro na consulta (404 = não existe registro), continuar com a exclusão
            if (error.response?.status !== 404) {
                console.error('Erro ao verificar Repositório WebService:', error);
            }
        }
        
        if (window.confirm(`Tem certeza que deseja excluir todos os resultados de cálculo para o CPF ${cpfToDelete}?`)) {
            try {
                setMessage('Excluindo cálculo...');
                const response = await axios.delete(
                    `http://localhost:8001/calculation/${cpfToDelete.replace(/\D/g, '')}`,
                    { headers: getAuthHeaders() }
                );
                if (response.status === 200) {
                    setMessage('Cálculo excluído com sucesso! Atualizando dados...');
                    await handleQuery(cpfToDelete);
                } else {
                    setMessage(`Erro ao excluir o cálculo: ${response.status} - ${response.statusText}`);
                }
            } catch (error) {
                setMessage(`Erro ao excluir o cálculo. Detalhes: ${error.response ? error.response.data.detail : error.message}`);
            }
        }
    };

    // Função para calcular parcelamento IRRF
    const handleCalculateParcelamentoIRRF = async () => {
        // Validar se há dados de InfoCRIRRF
        const infoCRIRRFArray = Array.isArray(formData.infoCRIRRF) ? formData.infoCRIRRF : [formData.infoCRIRRF];
        const hasValidCRIRRF = infoCRIRRFArray.some(cr => cr && (cr.vrCR || cr.vrCR13));
        
        if (!hasValidCRIRRF) {
            setMessage('Por favor, preencha os valores de Imposto de Renda (Valor do IR ou Valor do IR 13°) antes de calcular o parcelamento.');
            return;
        }

        // Determinar tipo de parcelamento baseado na seleção
        let tipoParcelamento = 'art916';
        let qtdParcelas = 7;

        // cpc916 = Art. 916 do CPC, judicial = Parcelamento Judicial
        if (installmentType === 'judicial') {
            tipoParcelamento = 'judicial';
            qtdParcelas = parseInt(numInstallments) || 12;
        } else if (installmentType === 'cpc916' || installmentType === '' || installmentType === 'none') {
            tipoParcelamento = 'art916';
            qtdParcelas = 7;
        }

        setIsCalculatingIRRF(true);
        setMessage('Calculando parcelamento IRRF...');

        try {
            // Montar os grupos a partir dos dados do formulário
            const infoIRArray = Array.isArray(formData.infoIR) ? formData.infoIR : [formData.infoIR];
            
            const grupos = infoCRIRRFArray.map((crirrf, idx) => {
                const infoIR = infoIRArray[idx] || {};
                
                // Função helper para converter valor monetário para número
                const parseValue = (val) => {
                    if (!val || val === '') return 0;
                    if (typeof val === 'number') return val;
                    return parseFloat(val.replace(/\./g, '').replace(',', '.')) || 0;
                };
                
                return {
                    infoCRIRRF: {
                        tpCR: parseInt(crirrf.tpCR) || null,
                        vrCR: parseValue(crirrf.vrCR),
                        vrCR13: parseValue(crirrf.vrCR13)
                    },
                    infoIR: {
                        vrRendTrib: parseValue(infoIR.vrRendTrib),
                        vrRendTrib13: parseValue(infoIR.vrRendTrib13),
                        vrRendMoleGrave: parseValue(infoIR.vrRendMoleGrave),
                        vrRendMoleGrave13: parseValue(infoIR.vrRendMoleGrave13),
                        vrRendIsen65: parseValue(infoIR.vrRendIsen65),
                        vrRendIsen65Dec: parseValue(infoIR.vrRendIsen65Dec),
                        vrJurosMora: parseValue(infoIR.vrJurosMora),
                        vrJurosMora13: parseValue(infoIR.vrJurosMora13),
                        vlrRendIsenNTrib: parseValue(infoIR.vlrRendIsenNTrib),
                        descRedimentolsenNTrib: infoIR.descRedimentolsenNTrib || null,
                        vrPrevOficial: parseValue(infoIR.vrPrevOficial),
                        vrPrevOficial13: parseValue(infoIR.vrPrevOficial13)
                    }
                };
            }).filter(g => g.infoCRIRRF.vrCR > 0 || g.infoCRIRRF.vrCR13 > 0);

            if (grupos.length === 0) {
                setMessage('Nenhum valor de Imposto de Renda preenchido para calcular o parcelamento.');
                setIsCalculatingIRRF(false);
                return;
            }

            // Obter período base (perApurPgto)
            const perApurPgto = formData.evtContProc.perApurPgto || new Date().toISOString().slice(0, 7).replace('-', '/');

            const response = await axios.post(
                'http://localhost:8001/api/parcelamento/calcular-preview',
                {
                    tipo_parcelamento: tipoParcelamento,
                    num_parcelas: qtdParcelas,
                    per_apur_pgto: perApurPgto,
                    grupos: grupos
                },
                { headers: getAuthHeaders() }
            );

            if (response.status === 200 && response.data) {
                setParcelamentoIRRFData(response.data);
                setIsParcelamentoIRRFModalOpen(true);
                setMessage('Parcelamento IRRF calculado com sucesso!');
            }
        } catch (error) {
            console.error('Erro ao calcular parcelamento IRRF:', error);
            const errorMessage = error.response?.data?.detail || error.message || 'Erro desconhecido';
            setMessage(`Erro ao calcular parcelamento IRRF: ${errorMessage}`);
        } finally {
            setIsCalculatingIRRF(false);
        }
    };

    // Função para consultar parcelamento IRRF existente
    const handleConsultarParcelamentoIRRF = async () => {
        if (!formData.ideTrab.cpfTrab) {
            setMessage('Por favor, informe o CPF do Trabalhador.');
            return;
        }

        try {
            const response = await axios.get(
                `http://localhost:8001/api/parcelamento/${formData.ideTrab.cpfTrab.replace(/\D/g, '')}`,
                { headers: getAuthHeaders() }
            );

            if (response.status === 200 && response.data) {
                setParcelamentoIRRFData(response.data);
                setIsParcelamentoIRRFModalOpen(true);
            }
        } catch (error) {
            if (error.response?.status === 404) {
                setMessage('Nenhum parcelamento IRRF encontrado para este trabalhador.');
            } else {
                setMessage(`Erro ao consultar parcelamento IRRF: ${error.message}`);
            }
        }
    };

    // Função para salvar parcelamento IRRF no banco de dados
    const handleSalvarParcelamento = async () => {
        if (!parcelamentoIRRFData || !parcelamentoIRRFData.grupos || parcelamentoIRRFData.grupos.length === 0) {
            setMessage('Nenhum dado de parcelamento para salvar.');
            return;
        }

        setIsSavingParcelamento(true);
        setMessage('Salvando parcelamento IRRF...');

        try {
            const response = await axios.post(
                'http://localhost:8001/api/parcelamento/salvar',
                {
                    cpfTrab: parcelamentoIRRFData.cpfTrab,
                    tipo_parcelamento: parcelamentoIRRFData.tipo_parcelamento,
                    grupos: parcelamentoIRRFData.grupos
                },
                { headers: getAuthHeaders() }
            );

            if (response.status === 200 && response.data.success) {
                setMessage(`✅ Parcelamento salvo com sucesso! ${response.data.total_grupos} grupo(s), ${response.data.total_parcelas_cr} parcela(s).`);
                // Fechar modal após salvar
                setIsParcelamentoIRRFModalOpen(false);
            }
        } catch (error) {
            console.error('Erro ao salvar parcelamento IRRF:', error);
            const errorMessage = error.response?.data?.detail || error.message || 'Erro desconhecido';
            setMessage(`Erro ao salvar parcelamento IRRF: ${errorMessage}`);
        } finally {
            setIsSavingParcelamento(false);
        }
    };

    // Abre o modal de opções FPAS antes de calcular
    const handleCalculate = async () => {
        if (!perms.canCalculate) {
            setMessage('Ação não permitida para seu perfil.');
            return;
        }
        const cpfToCalculate = formData.ideTrab.cpfTrab;
        if (!cpfToCalculate) {
            setMessage('Por favor, informe o CPF do Trabalhador para realizar o cálculo.');
            return;
        }
        
        // Carregar opções do CNAE selecionado
        const codCNAE = formData.ideEmpregador.codCNAE;
        if (codCNAE) {
            setIsLoadingCnaeOpcoes(true);
            setCnaeOrgFormatado(codCNAE); // valor padrão caso não encontre
            try {
                const cleanedCnae = codCNAE.replace(/\D/g, '');
                const response = await axios.get(
                    `http://localhost:8001/tabelas/cnae/opcoes/${cleanedCnae}`,
                    { headers: getAuthHeaders() }
                );
                setCnaeOpcoes(response.data.opcoes || []);
                // Usar o cnae_org formatado da resposta, se disponível
                setCnaeOrgFormatado(response.data.cnae_org || codCNAE);
            } catch (error) {
                console.error('Erro ao carregar opções do CNAE:', error);
                setCnaeOpcoes([]);
            } finally {
                setIsLoadingCnaeOpcoes(false);
            }
        } else {
            setCnaeOpcoes([]);
            setCnaeOrgFormatado('');
        }
        
        // Consultar Simples Nacional se for CNPJ (tplnsc == 1)
        const tplnsc = formData.ideEmpregador.tplnsc;
        const cnpj = formData.ideEmpregador.nrinsc;
        if (String(tplnsc) === '1' && cnpj) {
            setIsLoadingSimplesNacional(true);
            setSimplesNacionalData(null);
            try {
                const cleanedCnpj = cnpj.replace(/\D/g, '');
                const response = await axios.get(
                    `http://localhost:8001/api/serpro/simples/${cleanedCnpj}?salvar_empresa=false`,
                    { headers: getAuthHeaders() }
                );
                setSimplesNacionalData(response.data);
                logger.log('Simples Nacional consultado:', response.data);
            } catch (error) {
                console.error('Erro ao consultar Simples Nacional:', error);
                setSimplesNacionalData({ erro: true, mensagem: error.response?.data?.detail || 'Erro ao consultar' });
            } finally {
                setIsLoadingSimplesNacional(false);
            }
        } else {
            setSimplesNacionalData(null);
        }
        
        // Abrir modal de opções FPAS
        setIsFpasOptionsModalOpen(true);
    };

    // Executa o cálculo após confirmar as opções FPAS
    const executeCalculate = async () => {
        setIsFpasOptionsModalOpen(false);
        
        const cpfToCalculate = formData.ideTrab.cpfTrab;

        try {
            setMessage('Iniciando cálculo-prévio...');
            
            const dataForBackend = formatDataForBackend(formData);
            
            // Adicionar as opções FPAS ao ideEmpregador
            dataForBackend.ideEmpregador = {
                ...dataForBackend.ideEmpregador,
                coop: fpasOptions.coop,
                ccp: fpasOptions.ccp,
                agro: fpasOptions.agro,
                setor: fpasOptions.setor,
                // Adicionar dados do Simples Nacional/MEI consultados via SERPRO
                optante_simples: simplesNacionalData?.optante_simples || false,
                optante_mei: simplesNacionalData?.optante_mei || false,
                nmRazao: simplesNacionalData?.razao_social || null,
                nmEmpresa: simplesNacionalData?.razao_social || null
            };
            
            const payload = {
                form_data: dataForBackend,
                calc_params: {
                    has_installment: hasInstallment,
                    installment_type: installmentType,
                    num_installments: parseInt(numInstallments) || null,
                    per_apur_pgto: formData.evtContProc.perApurPgto
                }
            };
            // IMPORTANTE: não enviar gilrat_adjustments aqui — o cálculo deverá ler do banco

            const response = await axios.post(
                `http://localhost:8001/calculate-preview/${cpfToCalculate.replace(/\D/g, '')}`,
                payload,
                { headers: getAuthHeaders() }
            );

            if (response.status === 200) {
                setMessage('Cálculo-prévio concluído com sucesso!');
                
                setCalculationResults(response.data.result_calcs || []);
                setCalculationLogs(response.data.calculation_logs || []);

                const formattedData = formatBackendData({ parcelamentos: response.data.parcelamentos });
                
                console.log('🔍 DEBUG Preview: response.data.result_calcs:', JSON.stringify(response.data.result_calcs, null, 2));
                
                // 🔥 TRANSFORM backend result_calcs to CalcTribCreate schema
                const calculosWithContrib = (response.data.result_calcs || []).map(calc => {
                    // Convert periodo (YYYY-MM-DD) to perRef (MM/YYYY)
                    const periodoDate = new Date(calc.periodo + 'T00:00:00');
                    const month = String(periodoDate.getMonth() + 1).padStart(2, '0');
                    const year = periodoDate.getFullYear();
                    const perRef = `${month}/${year}`;
                    
                    // Build infoCRContrib array from individual contribution fields
                    const infoCRContrib = [];
                    
                    // Helper to add contribution (ensures vrCR is string, adds required descrRec)
                    const addContrib = (tpCRField, vrCRField) => {
                        if (tpCRField && vrCRField) {
                            infoCRContrib.push({
                                tpCR: String(tpCRField),
                                vrCR: String(vrCRField),
                                descrRec: ""  // Campo obrigatório no backend (string vazia é aceita)
                            });
                        }
                    };
                    
                    // INSS (usar TOTAL: mensal + 13º + décimo)
                    addContrib(calc.codreceitainss, calc.insstotal);
                    // GILRAT
                    addContrib(calc.codreceitagilrat, calc.gilrat);
                    // Contribuição Patronal
                    addContrib(calc.contribpatrondecreceita, calc.contribpatronal);
                    // Salário Educação
                    addContrib(calc.saleducreceita, calc.saleduc);
                    // INCRA
                    addContrib(calc.incrareceita, calc.incra);
                    // SEBRAE
                    addContrib(calc.sebraireceita, calc.sebrae);
                    // SEST
                    addContrib(calc.sestreceita, calc.sest);
                    // SENAT
                    addContrib(calc.senatreceita, calc.senat);
                    // SENAI (se existir)
                    addContrib(calc.senaireceita, calc.senai);
                    // SESI (se existir)
                    addContrib(calc.sesireceita, calc.sesi);
                    // SENAC (se existir)
                    addContrib(calc.senacreceita, calc.senac);
                    // SESC (se existir)
                    addContrib(calc.sescreceita, calc.sesc);
                    
                    return {
                        perRef: perRef,
                        vrBcCpMensal: String(calc.basecal || '0.00'),
                        vrinss: String(calc.insscal || '0.00'),
                        vrBcCp13: String(calc.basecaldec || '0.00'),
                        vrinss13: String(calc.inssdec || '0.00'),
                        infoCRContrib: infoCRContrib
                    };
                });
                
                console.log('🔍 DEBUG Preview: calculosWithContrib criado:', JSON.stringify(calculosWithContrib, null, 2));
                console.log('🔍 DEBUG Preview: ANTES setFormData - formData.calculoTributos:', formData.calculoTributos);
                
                setFormData(prev => {
                    const updated = { 
                        ...prev, 
                        parcelamentos: formattedData.parcelamentos,
                        calculoTributos: calculosWithContrib
                    };
                    console.log('🔍 DEBUG Preview: DEPOIS setFormData - calculoTributos:', updated.calculoTributos);
                    return updated;
                });

                // Após o cálculo, foco vai para o botão "Próximo"
                setTimeout(() => {
                    if (proximoBtnRef.current) {
                        proximoBtnRef.current.focus();
                    }
                }, 100);

            } else {
                setMessage(`Erro no cálculo: ${response.status} - ${response.statusText}`);
            }
        } catch (error) {
            let errorMessage = 'Erro ao realizar o cálculo.';
            
            if (error.response && error.response.data) {
                const detail = error.response.data.detail;
                
                if (Array.isArray(detail)) {
                    // Se for um array de erros de validação
                    errorMessage += '\n\nDetalhes:\n' + detail.map(err => {
                        if (typeof err === 'object') {
                            return `• ${err.msg || err.message || JSON.stringify(err)}`;
                        }
                        return `• ${err}`;
                    }).join('\n');
                } else if (typeof detail === 'object') {
                    errorMessage += '\n\nDetalhes: ' + JSON.stringify(detail, null, 2);
                } else {
                    errorMessage += '\n\nDetalhes: ' + detail;
                }
            } else if (error.message) {
                errorMessage += '\n\nDetalhes: ' + error.message;
            }
            
            setMessage(errorMessage);
        }
    };

    const currentPeriod = formData.calculoTributos[currentPeriodIndex];

    return (
        <FormEditContext.Provider value={isEditing}>
        <div className="form-container">
            <h2 className="form-title">
                <img src={eSocialLogo} alt="eSocial Logo" />
                <span>PREVIDENCIÁRIOS E IMPOSTO DE RENDA - S2501</span>
            </h2>

            <div className="button-group top-actions">
                {perms.canSave && (
                    <button 
                        type="button" 
                        className="gradient-button icon-btn" 
                        onClick={handleSave} 
                        disabled={isSaving}
                        title={isSaving ? "Salvando..." : "Salvar"}
                    >
                        {isSaving ? "⏳" : "💾"}
                    </button>
                )}
                {perms.canEdit && (
                    <button type="button" className="gradient-button icon-btn" onClick={handleEditToggle} disabled={isEditing} title="Editar">
                        ✏️
                    </button>
                )}
                {perms.canConsult && (
                    <button type="button" className="gradient-button icon-btn" onClick={handleOpenSelectWorkerModal} title="Consultar">
                        🔍
                    </button>
                )}
                {perms.canDelete && (
                    <button type="button" onClick={handleDeleteAll} className="gradient-button delete-button icon-btn" title="Excluir Cadastro">
                        🗑️
                    </button>
                )}
                {formData.ideTrab.cpfTrab && (
                    <button type="button" onClick={handleClearForm} className="gradient-button icon-btn" title="Limpar formulário para novo lançamento" style={{ background: 'linear-gradient(135deg, #17a2b8 0%, #138496 100%)' }}>
                        ✨
                    </button>
                )}
            </div>

            <div className="tabs">
                {tabs.map((t) => (
                    <button
                        key={t.key}
                        type="button"
                        className={`tab-btn ${activeTab === t.key ? 'active' : ''}`}
                        onClick={() => handleTabChange(t.key)}
                    >
                        {t.label}
                        {getTabBadge(t.key)}
                    </button>
                ))}
            </div>

            {activeTab === 'empregador' && (
            <fieldset>
                <legend>
                    Identificação do Empregador
                    <button type="button" onClick={toggleIdeEmpregador} className="gradient-button collapse-btn">
                        {isIdeEmpregadorCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isIdeEmpregadorCollapsed && (								
                    <div className="form-row">
                        <SelectField 
                            label="Tipo de Inscrição" 
                            name="tplnsc" 
                            section="ideEmpregador" 
                            value={formData.ideEmpregador.tplnsc} 
                            onChange={handleFieldChange}
                            required={true}
                            error={validationErrors.tplnsc}
                        >
						    <option value="">Selecione</option>
                            <option value="1">CNPJ</option>
                            <option value="2">CPF</option>
                        </SelectField>
                        <InputField 
                            label="Número de Inscrição" 
                            name="nrinsc" 
                            section="ideEmpregador" 
                            value={formData.ideEmpregador.nrinsc} 
                            onChange={handleInputChange} 
                            onBlur={handleBlur}
                            maxLength={getNrInscMaxLength()} 
                            error={cpfCnpjErrors['nrinsc_ideEmpregador'] || validationErrors.nrinsc}
                            required={true}
                        />
                        <InputField label="Código CNAE" name="codCNAE" section="ideEmpregador" value={formData.ideEmpregador.codCNAE} onChange={handleInputChange} maxLength="9" error={validationErrors.codCNAE} required={true} />
                        <InputField label="Natureza Jurídica" name="natJur" section="ideEmpregador" value={formData.ideEmpregador.natJur} onChange={handleInputChange} maxLength="5" error={validationErrors.natJur} required={true} />
						<SelectField label="Alíquota FAE" name="fae_id" section="ideEmpregador" value={formData.ideEmpregador.fae_id} onChange={handleFieldChange} error={validationErrors.fae_id} required={true}>
							<option value="">Selecione uma Alíquota FAE</option>
							{faeList.map((fae) => (
								<option key={fae.id} value={fae.id}>
									{fae.descricao} - {fae.aliquota}%
								</option>
							))}
						</SelectField>
						{Object.keys(gilratAdjustments).map(year => (
							<InputField
								key={year}
								label={`Ajuste GILRAT ${year}`}
								name={year}
								value={gilratAdjustments[year]}
								onChange={handleGilratChange}
								containerClassName="form-group-gilrat-adjustment"
								/>
						))}
                    </div>
                )}
            </fieldset>
            )}
			
            {activeTab === 'processo' && (
            <fieldset>
				<legend>
                    Informações do Processo
                    <button type="button" onClick={toggleProcessoInfo} className="gradient-button collapse-btn">
                        {isProcessoInfoCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isProcessoInfoCollapsed && (
                    <>
                        <div className="form-row">
                            <div className="form-item form-item-tpProc">
                                <SelectField label="Tipo de Processo" name="tpProc" section="evtContProc" value={formData.evtContProc.tpProc} onChange={handleFieldChange}>						
								    <option value="">Selecione</option>
                                    <option value="1">Processo Judicial</option>
                                    <option value="2">Demanda submetida a CCP ou NINTER</option>
                                </SelectField>
                            </div>
                            <div className="form-item form-item-nrProcTrab">
                                <InputField 
                                    label="Número do Processo" 
                                    name="nrProcTrab" 
                                    section="evtContProc" 
                                    value={formData.evtContProc.nrProcTrab} 
                                    onChange={handleInputChange} 
                                    maxLength="25" 
                                    required={true}
                                    error={validationErrors.nrProcTrab}
                                />
                            </div>
                            <div className="form-item form-item-perApurPgto">
                                <InputField 
                                    label="Mês e Ano de Pagamento" 
                                    name="perApurPgto" 
                                    section="evtContProc" 
                                    value={formData.evtContProc.perApurPgto} 
                                    onChange={handleInputChange} 
                                    maxLength="22" 
                                    required={true}
                                    error={validationErrors.perApurPgto}
                                />					
                            </div>
                            <div className="form-item form-item-perprocini">
                                <InputField 
                                    label="Início" 
                                    name="perprocini" 
                                    section="evtContProc" 
                                    value={formData.evtContProc.perprocini} 
                                    onChange={handleInputChange} 									
                                    maxLength="7" 
									required={true}
                                    error={validationErrors.perprocini}
                                />
                            </div>
                            <div className="form-item form-item-perprocfim">
                                <InputField 
                                    label="Fim" 
                                    name="perprocfim" 
                                    section="evtContProc" 
                                    value={formData.evtContProc.perprocfim} 
                                    onChange={handleInputChange} 
                                    maxLength="7" 
                                    error={validationErrors.perprocfim}
                                    required={true}
                                />
                            </div>
                            <div className="form-item form-item-ideSeqProc">
                                <InputField 
                                    label="Sequencial" 
                                    name="ideSeqProc" 
                                    section="evtContProc" 
                                    value={formData.evtContProc.ideSeqProc} 
                                    onChange={handleInputChange} 
                                    maxLength="3" 
                                    required={true}
                                    error={validationErrors.ideSeqProc}
                                />
                            </div>					
                        </div>
                            <div className="form-row form-row-obs">
                                <div className="form-item form-item-full">
                                <TextAreaField label="Observação" name="obs" section="evtContProc" value={formData.evtContProc.obs} onChange={handleInputChange} maxLength="999" />
                            </div>
                        </div>
                    </>
                )}
			</fieldset>
            )}
			
            {activeTab === 'trabalhador' && (
            <fieldset>
                <legend>
                    Identificação do Trabalhador
                    <button type="button" onClick={toggleIdeTrabalhador} className="gradient-button collapse-btn">
                        {isIdeTrabalhadorCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isIdeTrabalhadorCollapsed && (
                    <>
                        <div className="form-row">
                            <InputField 
                                label="CPF do Trabalhador" 
                                name="cpfTrab" 
                                section="ideTrab" 
                                value={formData.ideTrab.cpfTrab} 
                                onChange={handleInputChange} 
                                onBlur={handleBlur}
                                maxLength="14" 
                                error={cpfCnpjErrors['cpfTrab_ideTrab_'] || validationErrors.cpfTrab}
                                required={true}
                            />
                        </div>
                        
                        {(formData.ideTrab.nmTrab || formData.ideTrab.dtNascto) && (
                            <div className="form-row" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                                {formData.ideTrab.nmTrab && (
                                    <InputField 
                                        label="🔒 Nome Completo do Trabalhador" 
                                        name="nmTrab" 
                                        section="ideTrab" 
                                        value={formData.ideTrab.nmTrab} 
                                        onChange={handleInputChange}
                                        disabled={true}
                                        style={{ backgroundColor: '#f5f5f5', cursor: 'not-allowed' }}
                                    />
                                )}
                                {formData.ideTrab.dtNascto && (
                                    <InputField 
                                        label="🔒 Data de Nascimento" 
                                        name="dtNascto" 
                                        section="ideTrab" 
                                        value={formData.ideTrab.dtNascto} 
                                        onChange={handleInputChange}
                                        disabled={true}
                                        style={{ backgroundColor: '#f5f5f5', cursor: 'not-allowed' }}
                                    />
                                )}
                            </div>
                        )}
                        
                        {s2500ProcessNumber && (
                            <div style={{ 
                                marginTop: '16px', 
                                padding: '12px', 
                                backgroundColor: '#e3f2fd', 
                                borderRadius: '8px',
                                borderLeft: '4px solid #1976D2',
                                fontSize: '13px',
                                color: '#1565C0'
                            }}>
                                🔗 <strong>Integração S-2500 → S-2501</strong> | Dados importados do processo <strong>{s2500ProcessNumber}</strong>
                            </div>
                        )}
                    </>
                )}
            </fieldset>
            )}

            {activeTab === 'calculos' && (
            <fieldset>
                <legend>
                    Opção por Lançamentos Manuais
                </legend>
                <div className="form-row" style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                    <label style={{ marginRight: '10px' }}>Deseja a opção por lançamentos manuais?</label>
                    <button
                        ref={manualEntrySimRef}
                        type="button"
                        onClick={() => handleManualEntryChange('sim')}
                        disabled={!isEditing}
                        style={{
                            padding: '8px 20px',
                            border: manualEntryMode === 'sim' ? '2px solid #1976D2' : '2px solid #ccc',
                            borderRadius: '20px',
                            backgroundColor: manualEntryMode === 'sim' ? '#e3f2fd' : 'white',
                            color: manualEntryMode === 'sim' ? '#1976D2' : '#666',
                            fontWeight: manualEntryMode === 'sim' ? 'bold' : 'normal',
                            cursor: isEditing ? 'pointer' : 'not-allowed',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px',
                            transition: 'all 0.2s ease'
                        }}
                    >
                        <span style={{
                            width: '16px',
                            height: '16px',
                            borderRadius: '50%',
                            border: manualEntryMode === 'sim' ? '5px solid #1976D2' : '2px solid #999',
                            backgroundColor: 'white',
                            display: 'inline-block'
                        }}></span>
                        SIM
                    </button>
                    <button
                        ref={manualEntryNaoRef}
                        type="button"
                        onClick={() => handleManualEntryChange('nao')}
                        onKeyDown={(e) => {
                            // Bloquear Tab se nenhuma opção estiver selecionada
                            if (e.key === 'Tab' && !manualEntryMode) {
                                e.preventDefault();
                                alert('⚠️ Por favor, selecione SIM ou NÃO antes de continuar.');
                            }
                        }}
                        disabled={!isEditing}
                        style={{
                            padding: '8px 20px',
                            border: manualEntryMode === 'nao' ? '2px solid #4CAF50' : '2px solid #ccc',
                            borderRadius: '20px',
                            backgroundColor: manualEntryMode === 'nao' ? '#e8f5e9' : 'white',
                            color: manualEntryMode === 'nao' ? '#2e7d32' : '#666',
                            fontWeight: manualEntryMode === 'nao' ? 'bold' : 'normal',
                            cursor: isEditing ? 'pointer' : 'not-allowed',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px',
                            transition: 'all 0.2s ease'
                        }}
                    >
                        <span style={{
                            width: '16px',
                            height: '16px',
                            borderRadius: '50%',
                            border: manualEntryMode === 'nao' ? '5px solid #4CAF50' : '2px solid #999',
                            backgroundColor: 'white',
                            display: 'inline-block'
                        }}></span>
                        NÃO
                    </button>
                    {!manualEntryMode && (
                        <span style={{ 
                            color: '#f44336', 
                            fontSize: '12px', 
                            marginLeft: '10px',
                            fontStyle: 'italic'
                        }}>
                            ⚠️ Selecione uma opção
                        </span>
                    )}
                </div>

                {manualEntryMode === 'sim' && (
                    <div style={{ 
                        marginTop: '15px', 
                        padding: '15px', 
                        backgroundColor: '#ffebee', 
                        border: '2px solid #c62828',
                        borderRadius: '8px'
                    }}>
                        <p style={{ 
                            color: '#c62828', 
                            fontWeight: 'bold', 
                            fontFamily: 'Segoe UI, sans-serif', 
                            fontSize: '12pt',
                            margin: 0
                        }}>
                            ⚠️ Usuário ciente da responsabilidade e que assume os riscos da opção SIM
                        </p>
                    </div>
                )}
            </fieldset>
            )}

            {/* Opções de Parcelamento - só exibe se NÃO for lançamento manual */}
            {activeTab === 'calculos' && manualEntryMode === 'nao' && (
            <fieldset>
                <legend>
                    Opções de Parcelamento
                </legend>
                <div className="form-row">
                    <label>
                        <input
                            ref={hasInstallmentRef}
                            type="checkbox"
                            checked={hasInstallment}
                            onChange={(e) => {
                                const checked = e.target.checked;
                                setHasInstallment(checked);
                                // Se marcou, focar no Tipo de Parcelamento
                                if (checked) {
                                    setTimeout(() => {
                                        if (installmentTypeRef.current) {
                                            installmentTypeRef.current.focus();
                                        }
                                    }, 100);
                                }
                            }}
                            onKeyDown={(e) => {
                                // Tab vai para Tipo de Parcelamento se marcado, ou GILRAT/BC CP Mensal se não
                                if (e.key === 'Tab' && !e.shiftKey) {
                                    if (!hasInstallment) {
                                        e.preventDefault();
                                        if (gilratFirstRef.current) {
                                            gilratFirstRef.current.focus();
                                        } else if (bcCpMensalRef.current) {
                                            bcCpMensalRef.current.focus();
                                        }
                                    }
                                    // Se hasInstallment=true, deixa o Tab natural ir para Tipo de Parcelamento
                                }
                            }}
                            disabled={!isEditing}
                        />
                        Habilitar Parcelamento
                    </label>
                </div>

                {hasInstallment && (
                    <div className="form-row">
                        <div className="form-group">
                            <label>Tipo de Parcelamento</label>
                            <select
                                ref={installmentTypeRef}
                                name="installmentType"
                                value={installmentType}
                                onChange={(e) => {
                                    const newType = e.target.value;
                                    setInstallmentType(newType);
                                    // Para CPC916 (Art. 916), usar 6 parcelas automaticamente (30% + 6x = 7 total)
                                    if (newType === 'cpc916') {
                                        setNumInstallments(6);
                                    }
                                }}
                                onKeyDown={(e) => {
                                    // Tab vai para GILRAT ou BC CP Mensal
                                    if (e.key === 'Tab' && !e.shiftKey && installmentType !== 'judicial') {
                                        e.preventDefault();
                                        if (gilratFirstRef.current) {
                                            gilratFirstRef.current.focus();
                                        } else if (bcCpMensalRef.current) {
                                            bcCpMensalRef.current.focus();
                                        }
                                    }
                                }}
                                disabled={!isEditing}
                            >
                                <option value="none">Selecione</option>
                                <option value="cpc916">Artigo 916 do CPC</option>
                                <option value="judicial">Parcelamento Judicial</option>
                            </select>
                        </div>

                        {installmentType === 'judicial' && (
                            <InputField
                                label="Número de Parcelas"
                                name="numInstallments"
                                section="parcelamento"
                                value={numInstallments}
                                onChange={(e) => setNumInstallments(e.target.value)}
                                onKeyDown={(e) => {
                                    // Tab vai para GILRAT ou BC CP Mensal
                                    if (e.key === 'Tab' && !e.shiftKey) {
                                        e.preventDefault();
                                        if (gilratFirstRef.current) {
                                            gilratFirstRef.current.focus();
                                        } else if (bcCpMensalRef.current) {
                                            bcCpMensalRef.current.focus();
                                        }
                                    }
                                }}
                                type="number"
                                min="1"
                                disabled={!isEditing}
                            />
                        )}
                    </div>
                )}
            </fieldset>
            )}

            {activeTab === 'calculos' && Object.keys(gilratAdjustments).length > 0 && (
            <fieldset>
                <legend>Ajustes GILRAT por Ano</legend>
                <div className="form-row">
                    {Object.keys(gilratAdjustments).map((year, idx) => (
                        <InputField
                            key={year}
                            ref={idx === 0 ? gilratFirstRef : null}
                            label={`Ajuste GILRAT ${year}`}
                            name={year}
                            value={gilratAdjustments[year]}
                            onChange={handleGilratChange}
                            containerClassName="form-group-gilrat-adjustment"
                            onKeyDown={(e) => {
                                // Se for o último campo GILRAT e Tab, vai para BC CP Mensal
                                if (e.key === 'Tab' && !e.shiftKey && idx === Object.keys(gilratAdjustments).length - 1) {
                                    e.preventDefault();
                                    if (bcCpMensalRef.current) {
                                        bcCpMensalRef.current.focus();
                                    }
                                }
                            }}
                        />
                    ))}
                </div>
            </fieldset>
            )}

            {activeTab === 'calculos' && (
            <fieldset>
                <legend>
                    Cálculo de Tributos
                    <button type="button" onClick={toggleCalculoTributos} className="gradient-button collapse-btn">
                        {isCalculoTributosCollapsed ? '+' : '−'}
                    </button>
                </legend>
                <div className="button-group" style={{ marginBottom: '15px', display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                    {perms.canCalculate && (
                        <button 
                            ref={calcularBtnRef}
                            type="button" 
                            onClick={handleCalculate} 
                            className="gradient-button"
                            disabled={manualEntryMode === 'sim'}
                            onKeyDown={(e) => {
                                // Tab vai para Visualizar Parcelamento (se houver) ou Consultar Tributos
                                if (e.key === 'Tab' && !e.shiftKey) {
                                    e.preventDefault();
                                    if (formData.parcelamentos && formData.parcelamentos.length > 0 && visualizarParcelamentoBtnRef.current) {
                                        visualizarParcelamentoBtnRef.current.focus();
                                    } else if (consultarTributosBtnRef.current) {
                                        consultarTributosBtnRef.current.focus();
                                    }
                                }
                            }}
                        >
                            Calcular
                        </button>
                    )}
                    {/* Botão Visualizar Parcelamento - disponível sempre que há parcelamentos existentes */}
                    {formData.parcelamentos && formData.parcelamentos.length > 0 && (
                        <button 
                            ref={visualizarParcelamentoBtnRef}
                            type="button" 
                            onClick={toggleParcelamentoModal} 
                            className="gradient-button"
                            onKeyDown={(e) => {
                                // Tab vai para Consultar Tributos
                                if (e.key === 'Tab' && !e.shiftKey) {
                                    e.preventDefault();
                                    if (consultarTributosBtnRef.current) {
                                        consultarTributosBtnRef.current.focus();
                                    }
                                }
                            }}
                        >
                            Visualizar Parcelamento
                        </button>
                    )}
                    <button 
                        ref={consultarTributosBtnRef}
                        type="button" 
                        onClick={toggleResultadosModal} 
                        className="gradient-button"
                        disabled={manualEntryMode === 'sim'}
                        onKeyDown={(e) => {
                            // Tab vai para Excluir Cálculo (se disponível) ou Próximo ►
                            if (e.key === 'Tab' && !e.shiftKey) {
                                e.preventDefault();
                                setTimeout(() => {
                                    if (perms.canDelete && excluirCalculoBtnRef.current) {
                                        excluirCalculoBtnRef.current.focus();
                                    } else {
                                        const proximoBtn = document.querySelector('button[title="Próxima Aba"]');
                                        if (proximoBtn) proximoBtn.focus();
                                    }
                                }, 0);
                            }
                        }}
                    >
                        Consultar Tributos
                    </button>
                    {perms.canDelete && (
                        <button 
                            ref={excluirCalculoBtnRef}
                            type="button" 
                            onClick={handleDeleteCalculation} 
                            className="gradient-button delete-button"
                            disabled={manualEntryMode === 'sim'}
                            onKeyDown={(e) => {
                                // Tab vai para o botão Próximo ►
                                if (e.key === 'Tab' && !e.shiftKey) {
                                    e.preventDefault();
                                    // Usar setTimeout para garantir que o DOM está atualizado
                                    setTimeout(() => {
                                        if (proximoBtnRef.current) {
                                            proximoBtnRef.current.focus();
                                        } else {
                                            // Fallback: buscar o botão pelo texto
                                            const proximoBtn = document.querySelector('button[title="Próxima Aba"]');
                                            if (proximoBtn) proximoBtn.focus();
                                        }
                                    }, 0);
                                }
                            }}
                        >
                            Excluir Cálculo
                        </button>
                    )}
                </div>
                {!isCalculoTributosCollapsed && (
                    <>
                        {formData.calculoTributos.length === 0 && <p>Preencha os campos "Início" e "Fim" no formato mm/aaaa para gerar os períodos.</p>}
                        {currentPeriod && (
                            <>
                                <div className="form-row calculo-tributos-row">									
                                    <InputField label="Período" name="perRef" section="calculoTributos" index={currentPeriodIndex} readOnly value={currentPeriod.perRef} containerClassName="form-group-perRef-small" />
                                    <InputField ref={bcCpMensalRef} label="BC CP Mensal" name="vrBcCpMensal" section="calculoTributos" index={currentPeriodIndex} value={currentPeriod.vrBcCpMensal} onChange={handleInputChange} maxLength="14" />
                                    <InputField label="INSS SAL" name="vrinss" section="calculoTributos" index={currentPeriodIndex} value={currentPeriod.vrinss} onChange={handleInputChange} maxLength="14" disabled={manualEntryMode === 'sim'} />
                                    <InputField label="BC CP 13°" name="vrBcCp13" section="calculoTributos" index={currentPeriodIndex} value={currentPeriod.vrBcCp13} onChange={handleInputChange} maxLength="14" />
                                    <InputField 
                                        label="INSS 13°" 
                                        name="vrinss13" 
                                        section="calculoTributos" 
                                        index={currentPeriodIndex} 
                                        value={currentPeriod.vrinss13} 
                                        onChange={handleInputChange} 
                                        maxLength="14" 
                                        disabled={manualEntryMode === 'sim'}
                                        onKeyDown={(e) => {
                                            // Quando NÃO for lançamento manual, Tab vai para o botão Calcular
                                            if (e.key === 'Tab' && !e.shiftKey && manualEntryMode === 'nao') {
                                                e.preventDefault();
                                                if (calcularBtnRef.current) {
                                                    calcularBtnRef.current.focus();
                                                }
                                            }
                                        }}
                                    />									
                                </div>
                                {manualEntryMode === 'sim' && (
                                <fieldset>
                                    <legend>Informações das Contribuições Sociais</legend>
                                    <datalist id="cr-list">
                                    { (crData || []).map(cr => (
                                            <option key={cr.id} value={cr.tpCRcod}>{cr.descricaoCR}</option>
                                        ))}
                                    </datalist>
                                    {
                                    (() => {
                                        receitaRefs.current = [];
                                        return currentPeriod.infoCRContrib.map((contrib, contribIndex) => (
                                            <div key={contribIndex} className="form-row">
                                                <InputField
                                                    ref={el => receitaRefs.current[contribIndex] = el}
                                                    label="Receita" name="tpCR" section="infoCRContrib" index={currentPeriodIndex} subindex={contribIndex} value={contrib.tpCR} onChange={handleInputChange} maxLength="6" list="cr-list" style={{ flex: 2 }} />
                                                <TextAreaField label="Descrição da Receita" name="descrRec" section="infoCRContrib" index={currentPeriodIndex} subindex={contribIndex} value={contrib.descrRec} onChange={handleInputChange} maxLength="150" readOnly containerStyle={{ flex: 7 }} />
                                                <InputField label="Valor" name="vrCR" section="infoCRContrib" index={currentPeriodIndex} subindex={contribIndex} value={contrib.vrCR} onChange={handleInputChange} maxLength="17" style={{ flex: 2 }} />
                                                <button type="button" onClick={() => removeContribution(currentPeriodIndex, contribIndex)}>Remover</button>
                                            </div>
                                        ));
                                    })()
                                    }
                                    <button type="button" className="gradient-button" onClick={() => addContribution(currentPeriodIndex)}>Adicionar Contribuição</button>
                                </fieldset>
                                )}
                            </>
                        )}
                    </>
                )}
            </fieldset>
            )}
            {activeTab === 'calculos' && (
            <div className="button-group">
                <button type="button" className="gradient-button" onClick={() => setCurrentPeriodIndex(prev => Math.max(0, prev - 1))} disabled={!formData.calculoTributos || formData.calculoTributos.length === 0 || currentPeriodIndex === 0}>Anterior</button>
                <button type="button" className="gradient-button" onClick={() => { setCurrentPeriodIndex(prev => Math.min(formData.calculoTributos.length - 1, prev + 1)); setTimeout(() => bcCpMensalRef.current?.focus(), 100); }} disabled={!formData.calculoTributos || formData.calculoTributos.length === 0 || currentPeriodIndex >= formData.calculoTributos.length - 1}>Próximo</button>
            </div>
            )}

            {activeTab === 'ir' && (
            <>
            {/* Orientação e Botão de Parcelamento IRRF */}
            {hasInstallment && (
                <div style={{ 
                    marginBottom: '20px', 
                    padding: '15px', 
                    backgroundColor: '#fff3e0', 
                    border: '2px solid #ff9800',
                    borderRadius: '8px'
                }}>
                    <p style={{ 
                        color: 'red', 
                        fontWeight: 'bold', 
                        marginBottom: '15px',
                        fontSize: '14px'
                    }}>
                        ⚠️ Orientação: Lançamentos dos valores totais (100%)
                    </p>
                    
                    <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                        <button
                            type="button"
                            className="gradient-button"
                            onClick={handleCalculateParcelamentoIRRF}
                            disabled={isCalculatingIRRF || !isEditing}
                            style={{ 
                                background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '5px'
                            }}
                        >
                            {isCalculatingIRRF ? '⏳ Calculando...' : '🧮 Calcular Parcelamento IRRF'}
                        </button>
                        
                        <button
                            type="button"
                            className="gradient-button"
                            onClick={() => setIsParcelamentoIRRFModalOpen(true)}
                            disabled={!parcelamentoIRRFData}
                            style={{ 
                                background: parcelamentoIRRFData 
                                    ? 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)'
                                    : 'linear-gradient(135deg, #9e9e9e 0%, #757575 100%)',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '5px'
                            }}
                        >
                            👁️ Visualizar Parcelamento
                        </button>
                    </div>
                </div>
            )}

            <fieldset>
                <legend>
                    Informações de Imposto de Renda
                    <button type="button" onClick={toggleInfoIR} className="gradient-button collapse-btn">
                        {isInfoIRCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isInfoIRCollapsed && (
                    <>
                    {formData.infoCRIRRF.map((crItem, crIndex) => (
                        <div key={crIndex} style={{ marginBottom: '20px', padding: '15px', border: '1px solid #ddd', borderRadius: '5px', backgroundColor: '#f9f9f9', position: 'relative' }}>
                            {formData.infoCRIRRF.length > 1 && (
                                <button 
                                    type="button" 
                                    onClick={() => removeInfoCRIRRF(crIndex)} 
                                    className="remove-button"
                                    style={{ position: 'absolute', top: '10px', right: '10px', backgroundColor: '#f44336', color: 'white', padding: '4px 8px', border: 'none', borderRadius: '3px', cursor: 'pointer', fontSize: '12px' }}
                                >
                                    Remover
                                </button>
                            )}
                            
                            <div className="form-row">
                                <SelectField 
                                    label="Código da Receita" 
                                    name="tpCR" 
                                    section="infoCRIRRF" 
                                    index={crIndex}
                                    value={crItem.tpCR} 
                                    onChange={handleFieldChange}
                                >
                                    <option value="">Selecione</option>
                                    <option value="593656">593656 - IRRF - Decisão da Justiça do Trabalho</option>
                                    <option value="056152">056152 - IRRF - CCP/NINTER</option>
                                    <option value="188951">188951 - IRRF - RRA</option>
                                </SelectField>
                                <InputField 
                                    label="Valor do Imposto de Renda" 
                                    name="vrCR" 
                                    section="infoCRIRRF" 
                                    index={crIndex}
                                    value={crItem.vrCR} 
                                    onChange={handleInputChange} 
                                    maxLength="17"
                                />
                                <InputField 
                                    label="Valor do IR 13º" 
                                    name="vrCR13" 
                                    section="infoCRIRRF" 
                                    index={crIndex}
                                    value={crItem.vrCR13} 
                                    onChange={handleInputChange} 
                                    maxLength="17"
                                />
                            </div>
                        </div>
                    ))}
                    
                    <button 
                        type="button" 
                        onClick={addInfoCRIRRF} 
                        className="gradient-button"
                        style={{ marginTop: '10px', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
                    >
                        + Adicionar Código de Receita
                    </button>
                    </>
                )}
            </fieldset>

            <fieldset>
                <legend>
                    Imposto de Renda
                    <button type="button" onClick={toggleImpostoRenda} className="gradient-button collapse-btn">
                        {isImpostoRendaCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isImpostoRendaCollapsed && (
                    <>
                    {formData.infoIR.map((irItem, irIndex) => (
                        <div key={irIndex} style={{ marginBottom: '20px', padding: '15px', border: '1px solid #e0e0e0', borderRadius: '5px', backgroundColor: '#fafafa' }}>
                            <div className="form-row">
                                <InputField 
                                    label="Rendimento Tributável" 
                                    name="vrRendTrib" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrRendTrib} 
                                    onChange={handleInputChange} 
                                />
                                <InputField 
                                    label="Rendimento Tributável 13°" 
                                    name="vrRendTrib13" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrRendTrib13} 
                                    onChange={handleInputChange} 
                                    disabled={formData.infoCRIRRF[irIndex]?.tpCR === '188951'}
                                />
                                <InputField 
                                    label="Moléstia Grave" 
                                    name="vrRendMoleGrave" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrRendMoleGrave} 
                                    onChange={handleInputChange} 
                                />
                                <InputField 
                                    label="Moléstia Grave 13°" 
                                    name="vrRendMoleGrave13" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrRendMoleGrave13} 
                                    onChange={handleInputChange} 
                                />
                            </div>
                            <div className="form-row">
                                <InputField 
                                    label="Isenção 65 anos" 
                                    name="vrRendIsen65" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrRendIsen65} 
                                    onChange={handleInputChange} 
                                />
                                <InputField 
                                    label="Isenção 65 anos 13°" 
                                    name="vrRendIsen65Dec" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrRendIsen65Dec} 
                                    onChange={handleInputChange} 
                                />
                                <InputField 
                                    label="Juros de Mora" 
                                    name="vrJurosMora" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrJurosMora} 
                                    onChange={handleInputChange} 
                                />
                                <InputField 
                                    label="Juros de Mora 13°" 
                                    name="vrJurosMora13" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrJurosMora13} 
                                    onChange={handleInputChange} 
                                />
                            </div>
                            <div className="form-row">
                                <InputField 
                                    label="Previdência Oficial" 
                                    name="vrPrevOficial" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrPrevOficial} 
                                    onChange={handleInputChange} 
                                />
                                <InputField 
                                    label="Previdência Oficial 13°" 
                                    name="vrPrevOficial13" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vrPrevOficial13} 
                                    onChange={handleInputChange} 
                                />                                                
                                <InputField 
                                    label="Outros Rendimentos Isentos" 
                                    name="vlrRendIsenNTrib" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.vlrRendIsenNTrib} 
                                    onChange={handleInputChange} 
                                    disabled={formData.infoCRIRRF[irIndex]?.tpCR === '188951'}
                                />
                                <TextAreaField 
                                    label="Descrição Outros Rendimentos" 
                                    name="descRedimentolsenNTrib" 
                                    section="infoIR" 
                                    index={irIndex}
                                    value={irItem.descRedimentolsenNTrib} 
                                    onChange={handleInputChange} 
                                    disabled={formData.infoCRIRRF[irIndex]?.tpCR === '188951'}
                                />
                            </div>
                        </div>
                    ))}
                    </>
                )}
            </fieldset>

            <fieldset>
                <legend>
                    Moléstia Grave
                    <button type="button" onClick={toggleMolestiaGrave} className="gradient-button collapse-btn">
                        {isMolestiaGraveCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isMolestiaGraveCollapsed && (
                    <>
                    {/* Mostrar dtLaudo apenas se houver valores em Moléstia Grave em qualquer entrada */}
                    {formData.infoIR.some(irItem => 
                        (irItem.vrRendMoleGrave && irItem.vrRendMoleGrave !== '' && irItem.vrRendMoleGrave !== '0' && irItem.vrRendMoleGrave !== '0,00') ||
                        (irItem.vrRendMoleGrave13 && irItem.vrRendMoleGrave13 !== '' && irItem.vrRendMoleGrave13 !== '0' && irItem.vrRendMoleGrave13 !== '0,00')
                    ) ? (
                        <div className="form-row">
                            <InputField 
                                label="Data do Laudo" 
                                name="dtLaudo" 
                                section="infoIRComplem" 
                                value={formData.infoIRComplem.dtLaudo} 
                                onChange={handleInputChange} 
                                maxLength="10" 
                            />
                        </div>
                    ) : (
                        <p style={{ fontStyle: 'italic', color: '#666' }}>
                            O campo "Data do Laudo" será exibido quando houver valores em Moléstia Grave.
                        </p>
                    )}
                    </>
                )}
            </fieldset>
            </>
            )}

            {activeTab === 'rra' && (
            <fieldset>
                <legend>
                    Informação Rendimentos Recebidos Acumuladamente - RRA
                    <button type="button" onClick={toggleInfoRRA} className="gradient-button collapse-btn">
                        {isInfoRRACollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isInfoRRACollapsed && (
                    <>
                        <div className="form-row">
                            <InputField label="Descrição" name="descRRA" section="infoRRA" value={formData.infoRRA.descRRA} onChange={handleInputChange} />
                            <InputField label="Número de Meses" name="qtdMesesRRA" section="infoRRA" value={formData.infoRRA.qtdMesesRRA} onChange={handleInputChange} />
                        </div>
                        <fieldset>
                            <legend>
                                Despesas com Processo Judicial
                                <button type="button" onClick={toggleDespesasProcJud} className="gradient-button collapse-btn">
                                    {isDespesasProcJudCollapsed ? '+' : '−'}
                                </button>
                            </legend>
                            {!isDespesasProcJudCollapsed && (
                                <div className="form-row">
                                    <InputField label="Custas Judiciais" name="vlrDespCustas" section="despProcJud" value={formData.despProcJud.vlrDespCustas} onChange={handleInputChange} />
                                    <InputField label="Honorários Advocatícios" name="vlrDespAdvogados" section="despProcJud" value={formData.despProcJud.vlrDespAdvogados} onChange={handleInputChange} />
                                </div>
                            )}
                        </fieldset>
                        {!shouldDisableAdvogadoFields && (
                            <fieldset>
                                <legend>
                                    Identificação do Advogado
                                    <button type="button" onClick={toggleIdeAdvogado} className="gradient-button collapse-btn">
                                        {isIdeAdvogadoCollapsed ? '+' : '−'}
                                    </button>
                                </legend>
                                {!isIdeAdvogadoCollapsed && (
                                    <div className="form-row">
                                        <SelectField label="Tipo de Inscrição" name="tplnsc" section="ideAdv" value={formData.ideAdv.tplnsc} onChange={handleFieldChange}>
                                            <option value="">Selecione</option>
                                            <option value="1">CNPJ</option>
                                            <option value="2">CPF</option>
                                        </SelectField>
                                        <InputField 
                                            label="Número de Inscrição" 
                                            name="nrlnsc" 
                                            section="ideAdv" 
                                            value={formData.ideAdv.nrlnsc} 
                                            onChange={handleInputChange} 
                                            onBlur={handleBlur}
                                            maxLength={getNrInscAdvMaxLength()} 
                                            error={cpfCnpjErrors['nrlnsc_ideAdv']}
                                        />
                                        <InputField label="Valor" name="vlrAdv" section="ideAdv" value={formData.ideAdv.vlrAdv} onChange={handleInputChange} />
                                    </div>
                                )}
                            </fieldset>
                        )}
                    </>
                )}
            </fieldset>
            )}

            {activeTab === 'isentos' && (
            <fieldset>
                <legend>
                    Rendimentos Isentos (0561)
                    <button type="button" onClick={toggleRendimentosIsentos} className="gradient-button collapse-btn">
                        {isRendimentosIsentosCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isRendimentosIsentosCollapsed && (
                    <div className="form-row">
                        <InputField label="Diárias" name="vlrDiarias" section="rendIsen0561" value={formData.rendIsen0561.vlrDiarias} onChange={handleInputChange} error={validationErrors.rendIsen0561_notAllowed} />
                        <InputField label="Ajuda de Custo" name="vlrAjudaCusto" section="rendIsen0561" value={formData.rendIsen0561.vlrAjudaCusto} onChange={handleInputChange} error={validationErrors.rendIsen0561_notAllowed} />
                        <InputField label="Ind. Rescisão Contrato" name="vlrindResContrato" section="rendIsen0561" value={formData.rendIsen0561.vlrindResContrato} onChange={handleInputChange} error={validationErrors.rendIsen0561_notAllowed} />
                        <InputField label="Abono Pecuniário" name="vlrAbonoPec" section="rendIsen0561" value={formData.rendIsen0561.vlrAbonoPec} onChange={handleInputChange} error={validationErrors.rendIsen0561_notAllowed} />
                        <InputField label="Auxílio Moradia" name="vlrAuxMoradia" section="rendIsen0561" value={formData.rendIsen0561.vlrAuxMoradia} onChange={handleInputChange} error={validationErrors.rendIsen0561_notAllowed} />
                    </div>
                )}
            </fieldset>
            )}

            {activeTab === 'deducoes' && (
            <fieldset>
                <legend>
                    Deduções de Dependentes
                    <button type="button" onClick={toggleDedDependentes} className="gradient-button collapse-btn">
                        {isDedDependentesCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isDedDependentesCollapsed && (
                    <>
                    {formData.dedDepen.map((dedItem, dedIndex) => (
                        <div key={dedIndex} style={{ marginBottom: '15px', padding: '12px', border: '1px solid #d0d0d0', borderRadius: '4px', backgroundColor: '#fefefe', position: 'relative' }}>
                            {formData.dedDepen.length > 1 && (
                                <button 
                                    type="button" 
                                    onClick={() => removeDedDepen(dedIndex)} 
                                    className="remove-button"
                                    style={{ position: 'absolute', top: '8px', right: '8px', backgroundColor: '#f44336', color: 'white', padding: '4px 8px', border: 'none', borderRadius: '3px', cursor: 'pointer', fontSize: '12px' }}
                                >
                                    Remover
                                </button>
                            )}
                            
                            <div className="form-row">
                                <SelectField 
                                    label="Tipo de Rendimento" 
                                    name="tpRend" 
                                    section="dedDepen" 
                                    index={dedIndex}
                                    value={dedItem.tpRend} 
                                    onChange={handleFieldChange}
                                    error={validationErrors[`dedDepen_tpRend_${dedIndex}`] || validationErrors[`dedDepen_notAllowed_${dedIndex}`]}
                                >
                                    <option value="">Selecione</option>
                                    <option value="11">Remuneração Mensal</option>
                                    <option value="12">13º Salário</option>
                                </SelectField>
                                <InputField 
                                    label="CPF do Dependente" 
                                    name="cpfDep" 
                                    section="dedDepen" 
                                    index={dedIndex}
                                    value={dedItem.cpfDep} 
                                    onChange={handleInputChange} 
                                    onBlur={handleBlur}
                                    maxLength="14" 
                                    error={cpfCnpjErrors[`cpfDep_dedDepen_${dedIndex}`] || validationErrors[`dedDepen_notAllowed_${dedIndex}`]}
                                />
                                <InputField 
                                    label="Valor da Dedução" 
                                    name="vlrDeducao" 
                                    section="dedDepen" 
                                    index={dedIndex}
                                    value={dedItem.vlrDeducao} 
                                    onChange={handleInputChange}
                                    error={validationErrors[`dedDepen_vlrDeducao_${dedIndex}`] || validationErrors[`dedDepen_notAllowed_${dedIndex}`]}
                                />
                            </div>
                        </div>
                    ))}
                    
                    <button 
                        type="button" 
                        onClick={addDedDepen} 
                        className="gradient-button"
                        style={{ marginTop: '10px', background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)' }}
                    >
                        + Adicionar Dedução de Dependente
                    </button>
                    </>
                )}
            </fieldset>
            )}

            {activeTab === 'pensao' && (
            <fieldset>
                <legend>
                    Pensão Alimentícia
                    <button type="button" onClick={togglePensaoAlimenticia} className="gradient-button collapse-btn">
                        {isPensaoAlimenticiaCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isPensaoAlimenticiaCollapsed && (
                    <>
                    {formData.penAlim.map((penItem, penIndex) => (
                        <div key={penIndex} style={{ marginBottom: '15px', padding: '12px', border: '1px solid #d0d0d0', borderRadius: '4px', backgroundColor: '#fefefe', position: 'relative' }}>
                            {formData.penAlim.length > 1 && (
                                <button 
                                    type="button" 
                                    onClick={() => removePenAlim(penIndex)} 
                                    className="remove-button"
                                    style={{ position: 'absolute', top: '8px', right: '8px', backgroundColor: '#f44336', color: 'white', padding: '4px 8px', border: 'none', borderRadius: '3px', cursor: 'pointer', fontSize: '12px' }}
                                >
                                    Remover
                                </button>
                            )}
                            
                            <div className="form-row">
                                <SelectField 
                                    label="Tipo de Rendimento" 
                                    name="tpRend" 
                                    section="penAlim" 
                                    index={penIndex}
                                    value={penItem.tpRend} 
                                    onChange={handleFieldChange}
                                    error={validationErrors[`penAlim_tpRend_${penIndex}`]}
                                >
                                    <option value="">Selecione</option>
                                    <option value="11">Remuneração Mensal</option>
                                    <option value="12">13º Salário</option>
                                    <option value="18">RRA</option>
                                    <option value="79">Rendimento Isento ou Não Tributável</option>
                                </SelectField>
                                <InputField 
                                    label="CPF do Dependente" 
                                    name="cpfDep" 
                                    section="penAlim" 
                                    index={penIndex}
                                    value={penItem.cpfDep} 
                                    onChange={handleInputChange} 
                                    onBlur={handleBlur}
                                    maxLength="14" 
                                    error={cpfCnpjErrors[`cpfDep_penAlim_${penIndex}`]}
                                />
                                <InputField 
                                    label="Valor da Pensão" 
                                    name="vlrPensao" 
                                    section="penAlim" 
                                    index={penIndex}
                                    value={penItem.vlrPensao} 
                                    onChange={handleInputChange}
                                    error={validationErrors[`penAlim_vlrPensao_${penIndex}`]}
                                    onBlur={handleBlur} 
                                />
                            </div>
                        </div>
                    ))}
                    
                    <button 
                        type="button" 
                        onClick={addPenAlim} 
                        className="gradient-button"
                        style={{ marginTop: '10px', background: 'linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%)' }}
                    >
                        + Adicionar Pensão Alimentícia
                    </button>
                    </>
                )}
            </fieldset>
            )}

            {activeTab === 'naoRetencao' && (
            <fieldset>
                <legend>
                    Processos de Não Retenção de Tributos
                    <button type="button" onClick={toggleProcNaoRetencao} className="gradient-button collapse-btn">
                        {isProcNaoRetencaoCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isProcNaoRetencaoCollapsed && (
                    <>
                        <div className="form-row">
                            <SelectField label="Tipo de Processo" name="tpProcRet" section="infoProcRet" value={formData.infoProcRet.tpProcRet} onChange={handleFieldChange} error={validationErrors.tpProcRet || validationErrors.infoProcRet_notAllowed}>
                                <option value="">Selecione</option>
                                <option value="1">Administrativo</option>
                                <option value="2">Judicial</option>
                            </SelectField>
                            <InputField label="Número do Processo" name="nrProcRet" section="infoProcRet" value={formData.infoProcRet.nrProcRet} onChange={handleInputChange} maxLength={formData.infoProcRet.tpProcRet === '1' ? '20' : '25'} error={validationErrors.infoProcRet_notAllowed} />
                            <InputField label="Código de Suspensão" name="codSusp" section="infoProcRet" value={formData.infoProcRet.codSusp} onChange={handleInputChange} maxLength="14" error={validationErrors.infoProcRet_notAllowed} />
                        </div>
                        <fieldset>
                            <legend>
                                Valores
                                <button type="button" onClick={toggleValores} className="gradient-button collapse-btn">
                                    {isValoresCollapsed ? '+' : '−'}
                                </button>
                            </legend>
                            {!isValoresCollapsed && (
                                <>
                                    <div className="form-row">
                                        <SelectField label="Indicador de Apuração" name="indApuracao" section="infoValores" value={formData.infoValores.indApuracao} onChange={handleFieldChange} error={validationErrors.indApuracao || validationErrors.infoProcRet_notAllowed}>
                                            <option value="">Selecione</option>
                                            <option value="1">Mensal</option>
                                            <option value="2">Anual (13º Salário)</option>
                                        </SelectField>
                                        <InputField label="Valor Não Retido" name="vlrNRetido" section="infoValores" value={formData.infoValores.vlrNRetido} onChange={handleInputChange} error={validationErrors.infoProcRet_notAllowed} />
                                        <InputField label="Depósito Judicial" name="vlrDepJud" section="infoValores" value={formData.infoValores.vlrDepJud} onChange={handleInputChange} error={validationErrors.infoProcRet_notAllowed} />
                                    </div>
                                    <div className="form-row">
                                        <InputField label="Valor Comp. Ano Calendário" name="vlrCmpAnoCal" section="infoValores" value={formData.infoValores.vlrCmpAnoCal} onChange={handleInputChange} error={validationErrors.infoProcRet_notAllowed} />
                                        <InputField label="Valor Comp. Ano Anterior" name="vlrCmpAnoAnt" section="infoValores" value={formData.infoValores.vlrCmpAnoAnt} onChange={handleInputChange} error={validationErrors.infoProcRet_notAllowed} />
                                        <InputField label="Valor Rendimento Suspenso" name="vlrRendSusp" section="infoValores" value={formData.infoValores.vlrRendSusp} onChange={handleInputChange} error={validationErrors.infoProcRet_notAllowed} />
                                    </div>
                                </>
                            )}
                        </fieldset>
                        <fieldset>
                            <legend>
                                Deduções Suspensas
                                <button type="button" onClick={toggleDeducoesSuspensas} className="gradient-button collapse-btn">
                                    {isDeducoesSuspensasCollapsed ? '+' : '−'}
                                </button>
                            </legend>
                            {!isDeducoesSuspensasCollapsed && (
                                <>
                                    {formData.dedSusp.map((ded, index) => (
                                        <div key={index} className="form-row">
                                            <SelectField label="Tipo de Dedução" name="indTpDeducao" section="dedSusp" index={index} value={ded.indTpDeducao} onChange={handleInputChange}>
												<option value="">Selecione</option>
                                                <option value="1">Previdência Oficial</option>
                                                <option value="5">Pensão Alimentícia</option>
                                                <option value="7">Dependentes</option>
                                            </SelectField>
                                            <InputField label="Valor da Dedução Suspensa" name="vlrDedSusp" section="dedSusp" index={index} value={ded.vlrDedSusp} onChange={handleInputChange} />

                                            <button type="button" onClick={() => removeDedSusp(index)}>Remover</button>
                                        </div>
                                    ))}
                                    <button type="button" className="gradient-button" onClick={addDedSusp}>Adicionar Dedução Suspensa</button>
                                </>
                            )}
                        </fieldset>
                        <fieldset>
                            <legend>
                                Beneficiários da Pensão
                                <button type="button" onClick={toggleBeneficiariosPensao} className="gradient-button collapse-btn">
                                    {isBeneficiariosPensaoCollapsed ? '+' : '−'}
                                </button>
                            </legend>
                            {!isBeneficiariosPensaoCollapsed && (
                                <>
                                    {formData.benefPen.map((benef, index) => (
                                        <div key={index} className="form-row">
                                            <InputField 
                                                label="CPF do Dependente" 
                                                name="cpfDep" 
                                                section="benefPen" 
                                                index={index} 
                                                value={benef.cpfDep} 
                                                onChange={handleInputChange} 
                                                onBlur={handleBlur}
                                                maxLength="14" 
                                                error={cpfCnpjErrors[`cpfDep_benefPen_${index}`]}
                                            />
                                            <InputField label="Valor da Dependência Suspensa" name="vlrDepenSusp" section="benefPen" index={index} value={benef.vlrDepenSusp} onChange={handleInputChange} />

                                            <button type="button" onClick={() => removeBenefPen(index)}>Remover</button>
                                        </div>
                                    ))}
                                    <button type="button" className="gradient-button" onClick={addBenefPen}>Adicionar Beneficiário</button>
                                </>
                            )}
                        </fieldset>
                    </>
                )}
            </fieldset>
            )}

            {activeTab === 'dependentes' && (
            <fieldset>
                <legend>
                    Dependentes não Cadastrados
                    <button type="button" onClick={toggleDependentesNaoCadastrados} className="gradient-button collapse-btn">
                        {isDependentesNaoCadastradosCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isDependentesNaoCadastradosCollapsed && (
                    <>
                        {formData.infoIRComplem.infoDep.map((dep, index) => (
                            <div key={index}>
                                <div className="form-row">
                                    <InputField 
                                        label="CPF do Dependente" 
                                        name="cpfDep" 
                                        section="infoDep" 
                                        index={index} 
                                        value={dep.cpfDep} 
                                        onChange={handleInputChange} 
                                        onBlur={handleBlur}
                                        maxLength="14" 
                                        error={cpfCnpjErrors[`cpfDep_infoDep_${index}`] || validationErrors[`infoDep_cpfDep_${index}`]}
                                    />
                                    <InputField 
                                        label="Data de Nascimento" 
                                        name="dtNascto" 
                                        section="infoDep" 
                                        index={index} 
                                        value={dep.dtNascto} 
                                        onChange={handleInputChange} 
                                        maxLength="10" 
                                        error={validationErrors[`infoDep_dtNascto_${index}`]}
                                    />
                                    <InputField label="Nome" name="nome" section="infoDep" index={index} value={dep.nome} onChange={handleInputChange} />
                                </div>
                                <div className="form-row">
                                    <SelectField 
                                        label="Dependente IRRF" 
                                        name="depIRRF" 
                                        section="infoDep" 
                                        index={index} 
                                        value={dep.depIRRF} 
                                        onChange={handleInputChange}
                                        error={validationErrors[`infoDep_depIRRF_${index}`]}
                                    >
                                        <option value="">Selecionar</option>
										<option value="S">Sim</option>
                                    </SelectField>

                                    <SelectField label="Tipo de Dependente" name="tpDep" section="infoDep" index={index} value={dep.tpDep} onChange={handleInputChange}>
                                        <option value="">Selecione</option>
                                        {tipoDepenData.map(depType => (
                                            <option key={depType.codigo} value={depType.codigo}>
                                                {`${depType.codigo} - ${depType.descricao}`}
                                            </option>
                                        ))}
                                    </SelectField>
                                    <TextAreaField label="Descrição" name="descrDep" section="infoDep" index={index} value={dep.descrDep} onChange={handleInputChange} readOnly />
                                    <button type="button" onClick={() => removeInfoDep(index)}>Remover</button>
                                </div>
                            </div>
                        ))}
                        <button type="button" className="gradient-button" onClick={addInfoDep}>Adicionar Dependente</button>
                    </>
                )}
            </fieldset>
            )}

            {activeTab === 'repos' && (
                <ReposWebService />
            )}
            
            <div className="button-group tab-navigation">
                <button 
                    type="button" 
                    className="gradient-button" 
                    onClick={goToPreviousTab} 
                    disabled={isFirstTab}
                    title="Aba Anterior"
                >
                    ◀ Anterior
                </button>
                <button 
                    ref={proximoBtnRef}
                    type="button" 
                    className="gradient-button" 
                    onClick={goToNextTab} 
                    disabled={isLastTab}
                    title="Próxima Aba"
                >
                    Próximo ▶
                </button>
            </div>

            {message && <p style={{ whiteSpace: 'pre-wrap', color: message.includes('corrija') ? '#e74c3c' : '#333' }}>{message}</p>}
			{isResultadosModalOpen && (
			    <ResultadosModal 
                    data={calculationResults} 
                    onClose={toggleResultadosModal} 
                    title="Resultados do Cálculo"
                    logs={calculationLogs}
                />
            )}
            {isParcelamentoModalOpen && (
                <ParcelamentoModal 
                    data={formData.parcelamentos} 
                    onClose={toggleParcelamentoModal} 
                    title="Dados do Parcelamento"
                    logs={calculationLogs}
                />
            )}
            {isSelectWorkerModalOpen && (
                <SelectWorkerModal
                    workers={workersList}
                    onSelect={(cpf) => {
                        handleQuery(cpf);
                        setIsSelectWorkerModalOpen(false);
                    }}
                    onClose={() => setIsSelectWorkerModalOpen(false)}
                />
            )}
            {isParcelamentoIRRFModalOpen && (
                <ParcelamentoIRRFModal
                    data={parcelamentoIRRFData}
                    onClose={() => {
                        setIsParcelamentoIRRFModalOpen(false);
                        // Foca no primeiro campo de IR após fechar
                        const firstIRField = document.querySelector('[name="tpCR"][data-section="infoCRIRRF"]');
                        if (firstIRField) firstIRField.focus();
                    }}
                    title="Prévia do Parcelamento IRRF"
                />
            )}
            
            {/* Modal de Opções FPAS - exibido antes de calcular */}
            {isFpasOptionsModalOpen && (
                <div className="modal-overlay" onClick={() => setIsFpasOptionsModalOpen(false)}>
                    <div className="modal-content fpas-options-modal" onClick={(e) => e.stopPropagation()}>
                        <h2>Opções de Enquadramento FPAS</h2>
                        
                        {/* Seção de Informação do CNAE */}
                        {formData.ideEmpregador.codCNAE && (
                            <div className="cnae-info-section">
                                <p className="cnae-info-importante">
                                    <strong>⚠️ Informação Importante para o cálculo!</strong>
                                </p>
                                
                                {isLoadingCnaeOpcoes ? (
                                    <p style={{ textAlign: 'center', color: '#666' }}>Carregando opções do CNAE...</p>
                                ) : cnaeOpcoes.length > 0 ? (
                                    <>
                                        <p className="cnae-info-subtitle">
                                            Verificar as opções do CNAE selecionado, considerando as opções de acordo com o tipo:
                                        </p>
                                        <table className="cnae-opcoes-table">
                                            <thead>
                                                <tr>
                                                    <th>Código CNAE</th>
                                                    <th>FPAS</th>
                                                    <th>Código Terceiros</th>
                                                    <th>Tipo</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {cnaeOpcoes.map((opcao, idx) => (
                                                    <tr key={idx}>
                                                        <td>{opcao.cnae_org || formData.ideEmpregador.codCNAE}</td>
                                                        <td>{opcao.codfpas}</td>
                                                        <td>{opcao.cod_terc}</td>
                                                        <td>{opcao.tipo || '-'}</td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                        <p className="cnae-info-mensagem">
                                            Verificar se as opções do CNAE selecionado atendem, caso não atendam, acessar a <strong>Aba Tabelas</strong> do lado esquerdo, para incluir a opção desejada.
                                        </p>
                                    </>
                                ) : (
                                    <p className="cnae-info-mensagem">
                                        Nenhuma opção encontrada para o CNAE {cnaeOrgFormatado || formData.ideEmpregador.codCNAE}. 
                                        Acesse a <strong>Aba Tabelas</strong> do lado esquerdo para cadastrar as opções.
                                    </p>
                                )}
                            </div>
                        )}
                        
                        {/* Seção de Simples Nacional / MEI */}
                        {String(formData.ideEmpregador.tplnsc) === '1' && (
                            <div className="simples-nacional-section" style={{ 
                                marginBottom: '20px', 
                                padding: '15px', 
                                borderRadius: '8px',
                                backgroundColor: simplesNacionalData?.optante_simples ? '#e8f5e9' : '#fff3e0',
                                border: `1px solid ${simplesNacionalData?.optante_simples ? '#4caf50' : '#ff9800'}`
                            }}>
                                <p style={{ fontWeight: 'bold', marginBottom: '10px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                    {simplesNacionalData?.optante_simples ? '✅' : '⚠️'} 
                                    <span>Consulta Simples Nacional / MEI (SERPRO)</span>
                                </p>
                                
                                {isLoadingSimplesNacional ? (
                                    <p style={{ textAlign: 'center', color: '#666' }}>
                                        🔄 Consultando Simples Nacional na Receita Federal...
                                    </p>
                                ) : simplesNacionalData?.erro ? (
                                    <p style={{ color: '#d32f2f' }}>
                                        ❌ Erro ao consultar: {simplesNacionalData.mensagem}
                                    </p>
                                ) : simplesNacionalData ? (
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '10px' }}>
                                        <div>
                                            <strong>Optante Simples Nacional:</strong>{' '}
                                            <span style={{ 
                                                color: simplesNacionalData.optante_simples ? '#2e7d32' : '#d32f2f',
                                                fontWeight: 'bold'
                                            }}>
                                                {simplesNacionalData.optante_simples ? 'SIM' : 'NÃO'}
                                            </span>
                                        </div>
                                        <div>
                                            <strong>Optante MEI:</strong>{' '}
                                            <span style={{ 
                                                color: simplesNacionalData.optante_mei ? '#2e7d32' : '#d32f2f',
                                                fontWeight: 'bold'
                                            }}>
                                                {simplesNacionalData.optante_mei ? 'SIM' : 'NÃO'}
                                            </span>
                                        </div>
                                        {simplesNacionalData.data_opcao_simples && (
                                            <div>
                                                <strong>Data Opção Simples:</strong>{' '}
                                                {simplesNacionalData.data_opcao_simples}
                                            </div>
                                        )}
                                        {simplesNacionalData.situacao_simples && (
                                            <div>
                                                <strong>Situação:</strong>{' '}
                                                {simplesNacionalData.situacao_simples}
                                            </div>
                                        )}
                                        {simplesNacionalData.from_cache && (
                                            <div style={{ gridColumn: 'span 2', fontSize: '0.85em', color: '#666' }}>
                                                <em>ℹ️ Dados obtidos do cache (última consulta há menos de 90 dias)</em>
                                            </div>
                                        )}
                                    </div>
                                ) : (
                                    <p style={{ color: '#666' }}>
                                        Nenhuma informação disponível do Simples Nacional.
                                    </p>
                                )}
                                
                                {simplesNacionalData?.optante_simples && (
                                    <p style={{ 
                                        marginTop: '10px', 
                                        padding: '10px', 
                                        backgroundColor: '#c8e6c9', 
                                        borderRadius: '4px',
                                        fontSize: '0.9em'
                                    }}>
                                        💡 <strong>Importante:</strong> Empresas optantes pelo Simples Nacional possuem tratamento tributário diferenciado. 
                                        Verifique se o cálculo deve considerar as alíquotas do Simples.
                                    </p>
                                )}
                            </div>
                        )}
                        
                        <p style={{ color: '#666', marginBottom: '20px', fontSize: '0.9em' }}>
                            Selecione as características do empregador para o cálculo das contribuições previdenciárias:
                        </p>
                        
                        <div className="fpas-options-grid">
                            <div className="fpas-option-row">
                                <label className="fpas-option-label">Cooperativa</label>
                                <div className="fpas-option-buttons">
                                    <button 
                                        type="button"
                                        className={`fpas-option-btn ${fpasOptions.coop === 'S' ? 'active' : ''}`}
                                        onClick={() => setFpasOptions(prev => ({ ...prev, coop: 'S' }))}
                                    >
                                        Sim
                                    </button>
                                    <button 
                                        type="button"
                                        className={`fpas-option-btn ${fpasOptions.coop === 'N' ? 'active' : ''}`}
                                        onClick={() => setFpasOptions(prev => ({ ...prev, coop: 'N' }))}
                                    >
                                        Não
                                    </button>
                                </div>
                            </div>
                            
                            <div className="fpas-option-row">
                                <label className="fpas-option-label">Rural (Folha de Pagamento)</label>
                                <div className="fpas-option-buttons">
                                    <button 
                                        type="button"
                                        className={`fpas-option-btn ${fpasOptions.ccp === 'S' ? 'active' : ''}`}
                                        onClick={() => setFpasOptions(prev => ({ ...prev, ccp: 'S' }))}
                                    >
                                        Sim
                                    </button>
                                    <button 
                                        type="button"
                                        className={`fpas-option-btn ${fpasOptions.ccp === 'N' ? 'active' : ''}`}
                                        onClick={() => setFpasOptions(prev => ({ ...prev, ccp: 'N' }))}
                                    >
                                        Não
                                    </button>
                                </div>
                            </div>
                            
                            <div className="fpas-option-row">
                                <label className="fpas-option-label">Agroindústria (Dec. 1.146)</label>
                                <div className="fpas-option-buttons">
                                    <button 
                                        type="button"
                                        className={`fpas-option-btn ${fpasOptions.agro === 'S' ? 'active' : ''}`}
                                        onClick={() => setFpasOptions(prev => ({ ...prev, agro: 'S' }))}
                                    >
                                        Sim
                                    </button>
                                    <button 
                                        type="button"
                                        className={`fpas-option-btn ${fpasOptions.agro === 'N' ? 'active' : ''}`}
                                        onClick={() => setFpasOptions(prev => ({ ...prev, agro: 'N' }))}
                                    >
                                        Não
                                    </button>
                                </div>
                            </div>
                            
                            <div className="fpas-option-row">
                                <label className="fpas-option-label">Setor de Atividade</label>
                                <div className="fpas-option-buttons fpas-setor-buttons">
                                    <button 
                                        type="button"
                                        className={`fpas-option-btn fpas-setor-btn ${fpasOptions.setor === 'industria' ? 'active' : ''}`}
                                        onClick={() => setFpasOptions(prev => ({ ...prev, setor: 'industria' }))}
                                    >
                                        Indústria/Construção Civil
                                    </button>
                                    <button 
                                        type="button"
                                        className={`fpas-option-btn fpas-setor-btn ${fpasOptions.setor === 'comercio' ? 'active' : ''}`}
                                        onClick={() => setFpasOptions(prev => ({ ...prev, setor: 'comercio' }))}
                                    >
                                        Serviços/Outros
                                    </button>
                                </div>
                            </div>
                        </div>
                        
                        <div className="fpas-options-actions">
                            <button 
                                type="button" 
                                className="gradient-button"
                                onClick={executeCalculate}
                            >
                                ✓ Confirmar e Calcular
                            </button>
                            <button 
                                type="button" 
                                className="gradient-button cancel-btn"
                                onClick={() => setIsFpasOptionsModalOpen(false)}
                            >
                                ✕ Cancelar
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
        </FormEditContext.Provider>
    );
}
export default MainForm;