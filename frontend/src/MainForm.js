import React, { useState, useEffect, memo } from 'react';
import axios from 'axios';
import './App.css';
import eSocialLogo from './image2.png';
import ReposWebService from './components/ReposWebService';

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

const formatBackendData = (data) => {
    const s = (val) => val || '';
    const n = (val) => val === null || val === undefined ? '' : String(val);
    const c = (val) => toCurrency(val);
    const d = (val) => toDateString(val);

    const emptyForm = {
        ideEmpregador: { tplnsc: '1', nrinsc: '', codCNAE: '', natJur: '', fae_id: '' },
        evtContProc: { tpProc: '1', nrProcTrab: '', perApurPgto: '', ideSeqProc: '', obs: '', perprocini: '', perprocfim: '' },
        ideTrab: { cpfTrab: '', observacao: '' },
        calculoTributos: [],
        infoCRIRRF: { tpCR: '', vrCR: '', vrCR13: '' },
        infoIR: { vrRendTrib: '', vrRendTrib13: '', vrRendMoleGrave: '', vrRendMoleGrave13: '', vrRendIsen65: '', vrRendIsen65Dec: '', vrPrevOficial: '', vrPrevOficial13: '', vrJurosMora: '', vrJurosMora13: '', vlrRendIsenNTrib: '', descRedimentolsenNTrib: '' },
        infoRRA: { descRRA: '', qtdMesesRRA: '' },
        despProcJud: { vlrDespCustas: '', vlrDespAdvogados: '' },
        ideAdv: { tplnsc: '1', nrlnsc: '', vlrAdv: '' },
        rendIsen0561: { vlrDiarias: '', vlrAjudaCusto: '', vlrindResContrato: '', vlrAbonoPec: '', vlrAuxMoradia: '' },
        dedDepen: { tpRend: '11', cpfDep: '', vlrDeducao: '' }, //, codSusp: '' },
        penAlim: { tpRend: '11', cpfDep: '', vlrPensao: '' }, //, codSusp: '' },
        infoProcRet: { tpProcRet: '1', nrProcRet: '', codSusp: '' },
        infoValores: { indApuracao: '1', vlrNRetido: '', vlrDepJud: '', vlrCmpAnoCal: '', vlrCmpAnoAnt: '', vlrRendSusp: '' },
        dedSusp: [],
        benefPen: [],
        infoIRComplem: { dtLaudo: '', infoDep: [] }, // Corrected structure for initial empty state
        parcelamentos: [] 
    };

    if (!data) return emptyForm;

    const infoCRIRRF = data.infoCRIRRFs && data.infoCRIRRFs.length > 0 ? data.infoCRIRRFs[0] : {};
    const infoIR = infoCRIRRF.infoIR || {};
    const infoRRA = infoCRIRRF.infoRRA || {};
    const despProcJud = infoRRA.despProcJud || {};
    const ideAdv = infoRRA.ideAdv && infoRRA.ideAdv.length > 0 ? infoRRA.ideAdv[0] : {};
    const dedDepen = infoCRIRRF.dedDepen || {};
    const penAlim = infoCRIRRF.penAlim || {};
    const infoProcRet = infoCRIRRF.infoProcRet || {};
    const infoValores = infoProcRet.infoValores || {};
    const infoIRComplem = data.infoIRComplem || emptyForm.infoIRComplem; // Use emptyForm's structure as fallback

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
        infoCRIRRF: {
            tpCR: n(infoCRIRRF.tpCR),
            vrCR: c(infoCRIRRF.vrCR),
            vrCR13: c(infoCRIRRF.vrCR13),
        },
        infoIR: {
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
        },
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
             vlrDiarias: c(infoIR.rendIsen0561?.vlrDiarias),
             vlrAjudaCusto: c(infoIR.rendIsen0561?.vlrAjudaCusto),
             vlrindResContrato: c(infoIR.rendIsen0561?.vlrindResContrato),
             vlrAbonoPec: c(infoIR.rendIsen0561?.vlrAbonoPec),
             vlrAuxMoradia: c(infoIR.rendIsen0561?.vlrAuxMoradia),
        },
        dedDepen: {
            tpRend: n(dedDepen.tpRend),
            cpfDep: formatCPF(s(dedDepen.cpfDep)),
            vlrDeducao: c(dedDepen.vlrDeducao),
//            codSusp: s(dedDepen.codSusp),
        },
        penAlim: {
            tpRend: n(penAlim.tpRend),
            cpfDep: formatCPF(s(penAlim.cpfDep)),
            vlrPensao: c(penAlim.vlrPensao),
//            codSusp: s(penAlim.codSusp),
        },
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

const InputField = React.forwardRef(({ label, name, value, onChange, section, index, subindex, containerClassName, error, onBlur, ...props }, ref) => {
    const isEditable = React.useContext(FormEditContext);
    return (
        <div className={`form-group ${containerClassName || ''}`}>
            <label>{label}</label>
            <input ref={ref} name={name} value={value || ''} onChange={onChange} data-section={section} data-index={index} data-subindex={subindex} onBlur={onBlur} disabled={!isEditable} {...props} />
            {error && <div className="error-message">{error}</div>}
        </div>
    );
});

const SelectField = memo(({ label, name, value, onChange, section, index, children, error, ...props }) => {
    const isEditable = React.useContext(FormEditContext);
    return (
        <div className={`form-group ${error ? 'has-error' : ''}`}>
            <label>{label}</label>
            <select name={name} value={value || ''} onChange={onChange} data-section={section} data-index={index} disabled={!isEditable} {...props}>
                {children}
            </select>
            {error && <div className="error-message">{error}</div>}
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

const ResultadosModal = ({ data, onClose, title }) => {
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

        const visibleKeys = new Set(['periodo']);
        if (records && records.length > 0) {
            records.forEach(record => {
                for (const col of allColumns) {
                    const value = record[col.key];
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
            });
        }
        return allColumns.filter(col => visibleKeys.has(col.key));
    };

    const visibleColumns = getVisibleColumns(data);

    return (
        <div className="modal-overlay">
            <div className="modal-content">
                <h2>{title}</h2>
                <button onClick={onClose} className="modal-close-button">Fechar</button>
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
                </div>
            </div>
        </div>
    );
};

const ParcelamentoModal = ({ data, onClose, title }) => {
    if (!data || data.length === 0) {
        return (
            <div className="modal-overlay">
                <div className="modal-content">
                    <h2>{title}</h2>
                    <button onClick={onClose} className="modal-close-button">Fechar</button>
                    <div className="modal-body">
                        <p>Nenhum dado de parcelamento para exibir.</p>
                    </div>
                </div>
            </div>
        );
    }
    const getVisibleParcelamentoColumns = (parcelamentos) => {
        const allColumns = [
            { key: 'parcela', label: 'Parcela' },
            { key: 'mesano_pagto', label: 'Mês/Ano Pagto', format: (val) => toMonthYearString(val) },
            { key: 'cpf', label: 'CPF' },
            { key: 'proceso', label: 'Processo' },
            { key: 'periodo', label: 'Período', format: (val) => toMonthYearString(val) },
            { key: 'basecal', label: 'Base Cálculo Mensal', format: toCurrency },
            { key: 'basecaldec', label: 'Base Cálculo 13º', format: toCurrency },
            { key: 'insscal', label: 'INSS Mensal', format: toCurrency },
            { key: 'inssdec', label: 'INSS 13º', format: toCurrency },
            { key: 'insstotal', label: 'INSS Total', format: toCurrency },
            { key: 'codreceitainss', label: 'Cod. Receita INSS' },
            { key: 'gilrat', label: 'GILRAT', format: toCurrency },
            { key: 'codreceitagilrat', label: 'Cod. Receita GILRAT' },
            { key: 'contribpatronal', label: 'Contrib. Patronal', format: toCurrency },
            { key: 'contribpatrondecreceita', label: 'Cod. Receita Patronal' },
            { key: 'saleduc', label: 'Salário-Educação', format: toCurrency },
            { key: 'saleducreceita', label: 'Cod. Receita Salário-Educ.' },
            { key: 'incra', label: 'Incra', format: toCurrency },
            { key: 'incrareceita', label: 'Cod. Receita Incra' },
            { key: 'senai', label: 'SENAI', format: toCurrency },
            { key: 'senaireceita', label: 'Cod. Receita SENAI' },
            { key: 'sesi', label: 'SESI', format: toCurrency },
            { key: 'sesireceita', label: 'Cod. Receita SESI' },
            { key: 'sebrae', label: 'SEBRAE', format: toCurrency },
            { key: 'sebraireceita', label: 'Cod. Receita SEBRAE' },
            { key: 'senac', label: 'SENAC', format: toCurrency },
            { key: 'senacreceita', label: 'Cod. Receita SENAC' },
            { key: 'sesc', label: 'SESC', format: toCurrency },
            { key: 'sescreceita', 'label': 'Cod. Receita SESC' },
            { key: 'dpc', label: 'DPC', format: toCurrency },
            { key: 'dpcreceita', label: 'Cod. Receita DPC' },
            { key: 'fundaerov', label: 'Fundaerov', format: toCurrency },
            { key: 'fundaerocreceita', label: 'Cod. Receita Fundaerov' },
            { key: 'sest', label: 'SEST', format: toCurrency },
            { key: 'sestreceita', label: 'Cod. Receita SEST' },
            { key: 'senat', label: 'SENAT', format: toCurrency },
            { key: 'senatreceita', label: 'Cod. Receita SENAT' },
            { key: 'senar', label: 'SENAR', format: toCurrency },
            { key: 'senarreceita', label: 'Cod. Receita SENAR' },
            { key: 'sescoop', label: 'SESCOOP', format: toCurrency },
            { key: 'sescoopreceita', label: 'Cod. Receita SESCOOP' },
        ];

        const visibleKeys = new Set();
        if (parcelamentos && parcelamentos.length > 0) {
            parcelamentos.forEach(record => {
                for (const col of allColumns) {
                    const value = record[col.key];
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
            });
        }

        visibleKeys.add('parcela');
        visibleKeys.add('mesano_pagto');
        visibleKeys.add('periodo');

        return allColumns.filter(col => visibleKeys.has(col.key));
    };
    const visibleColumns = getVisibleParcelamentoColumns(data);

    return (
        <div className="modal-overlay">
            <div className="modal-content">
                <h2>{title}</h2>
                <button onClick={onClose} className="modal-close-button">Fechar</button>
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

function MainForm() {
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
        admin: { canSave: true, canEdit: true, canConsult: true, canDelete: true, canCalculate: true, canSettings: true, canAdmin: true },
        operador: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false },
        consulta: { canSave: false, canEdit: false, canConsult: true, canDelete: false, canCalculate: false, canSettings: false, canAdmin: false },
        user: { canSave: true, canEdit: true, canConsult: true, canDelete: false, canCalculate: true, canSettings: false, canAdmin: false },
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
    const [bcCpMensalRef, setBcCpMensalRef] = useState({});
    const [receitaRefs, setReceitaRefs] = useState([]);
    const [formData, setFormData] = useState({
        ideEmpregador: { tplnsc: '', nrinsc: '', codCNAE: '', natJur: '', fae_id: '' },
        evtContProc: { tpProc: '', nrProcTrab: '', perApurPgto: '', ideSeqProc: '', obs: '', perprocini: '', perprocfim: '' },
        ideTrab: { cpfTrab: '', observacao: '' },
        calculoTributos: [],
        infoCRIRRF: { tpCR: '', vrCR: '', vrCR13: '' },
        infoIR: { vrRendTrib: '', vrRendTrib13: '', vrRendMoleGrave: '', vrRendMoleGrave13: '', vrRendIsen65: '', vrRendIsen65Dec: '', vrPrevOficial: '', vrPrevOficial13: '', vrJurosMora: '', vrJurosMora13: '', vlrRendIsenNTrib: '', descRedimentolsenNTrib: '' },
        infoRRA: { descRRA: '', qtdMesesRRA: '' },
        despProcJud: { vlrDespCustas: '', vlrDespAdvogados: '' },
        ideAdv: { tplnsc: '', nrlnsc: '', vlrAdv: '' },
        rendIsen0561: { vlrDiarias: '', vlrAjudaCusto: '', vlrindResContrato: '', vlrAbonoPec: '', vlrAuxMoradia: '' },
        dedDepen: { tpRend: '', cpfDep: '', vlrDeducao: '' },
        penAlim: { tpRend: '', cpfDep: '', vlrPensao: '' },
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
    const [calculationResults, setCalculationResults] = useState([]);
    const [workersList, setWorkersList] = useState([]);
    const [gilratAdjustments, setGilratAdjustments] = useState({});
    const [validationErrors, setValidationErrors] = useState({});
    const [isEditing, setIsEditing] = useState(true);
    const [originalFormData, setOriginalFormData] = useState(null);
    const [message, setMessage] = useState('');

    // Tabs navigation state
    const [activeTab, setActiveTab] = useState('empregador');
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

    // Navigation functions
    const goToNextTab = () => {
        const currentIndex = tabs.findIndex(t => t.key === activeTab);
        if (currentIndex < tabs.length - 1) {
            setActiveTab(tabs[currentIndex + 1].key);
        }
    };

    const goToPreviousTab = () => {
        const currentIndex = tabs.findIndex(t => t.key === activeTab);
        if (currentIndex > 0) {
            setActiveTab(tabs[currentIndex - 1].key);
        }
    };

    const isFirstTab = tabs.findIndex(t => t.key === activeTab) === 0;
    const isLastTab = tabs.findIndex(t => t.key === activeTab) === tabs.length - 1;

    useEffect(() => {
        // Apply initial editability based on role when RBAC is strict
        if (rbacStrict && userRole === 'consulta') {
            setIsEditing(false);
        }
        // persist the current strict flag so other components can read it
        try { localStorage.setItem('rbac_strict', JSON.stringify(rbacStrict)); } catch {}
    // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);

    useEffect(() => {
        // Scroll to top smoothly when switching tabs
        window.scrollTo({ top: 0, behavior: 'smooth' });
        
        // Focus on first visible input field of the active tab
        setTimeout(() => {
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
        }
        setManualEntryMode(option);
    };
		
    const validateForm = () => {
        let errors = {};
        let isValid = true;

        if (formData.penAlim.cpfDep && formData.penAlim.cpfDep.replace(/\D/g, '').length > 0) {
            const unformattedVlrPensao = parseFloat(formData.penAlim.vlrPensao.replace(/\./g, '').replace(',', '.') || '0');
            if (unformattedVlrPensao <= 0) {
                errors.vlrPensao = 'O Valor da Pensão deve ser maior que zero se o CPF do Dependente estiver preenchido.';
                isValid = false;
            }
        }
        
        setValidationErrors(errors);
        return isValid;
    };

    const handleBlur = (e) => {
        const { name, value, dataset } = e.target;
        const { section } = dataset;

        let errors = { ...validationErrors };

        if (name === 'vlrPensao' && section === 'penAlim') {
            const cpfDepCleaned = formData.penAlim.cpfDep.replace(/\D/g, '');
            if (cpfDepCleaned.length > 0) {
                const unformattedVlrPensao = parseFloat(value.replace(/\./g, '').replace(',', '.') || '0');
                if (unformattedVlrPensao <= 0) {
                    errors.vlrPensao = 'O Valor da Pensão deve ser maior que zero se o CPF do Dependente estiver preenchido.';
                } else {
                    delete errors.vlrPensao;
                }
            } else {
                delete errors.vlrPensao;
            }
        }

        setValidationErrors(errors);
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
                break;
            case 'nrinsc':
                if (formData.ideEmpregador.tplnsc === '1') {
                    formattedValue = formatCNPJ(value);
                } else {
                    formattedValue = formatCPF(value);
                }
                break;
            case 'nrlnsc':
                if (formData.ideAdv.tplnsc === '1') {
                    formattedValue = formatCNPJ(value);
                } else {
                    formattedValue = formatCPF(value);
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
        } else if (section) {
            setFormData(prev => ({
                ...prev,
                [section]: {
                    ...prev[section],
                    [name]: formattedValue,
                },
            }));
        }
    };

    const handleFieldChange = (e) => {
        const { name, value, dataset } = e.target;
        const { section } = dataset;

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

        newFormData[section][name] = value;

        setFormData(newFormData);
    };

    const addContribution = (periodIndex) => {
        const newCalculoTributos = [...formData.calculoTributos];
        newCalculoTributos[periodIndex].infoCRContrib.push({ tpCR: '', vrCR: '', descrRec: '' });
        setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
    };

    const removeContribution = (periodIndex, contribIndex) => {
        const newCalculoTributos = [...formData.calculoTributos];
        newCalculoTributos[periodIndex].infoCRContrib.splice(contribIndex, 1);
        setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
    };

    const addDedSusp = () => {
        setFormData(prev => ({ ...prev, dedSusp: [...prev.dedSusp, { indTpDeducao: '1', vlrDedSusp: '' }] }));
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

    const getNrInscMaxLength = () => {
        return formData.ideEmpregador.tplnsc === '1' ? 18 : 14;
    };

    const getNrInscAdvMaxLength = () => {
        return formData.ideAdv.tplnsc === '1' ? 18 : 14;
    };

    const formatDataForBackend = (data) => {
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

        let newInfoCRIRRF = { ...infoCRIRRF };

        let newInfoIR = { ...infoIR };
        if (Object.values(newInfoIR).some(val => val !== '')) {
            let newRendIsen0561 = { ...rendIsen0561 };
            if (Object.values(newRendIsen0561).some(val => val !== '')) {
                newInfoIR.rendIsen0561 = newRendIsen0561;
            }
            newInfoCRIRRF.infoIR = newInfoIR;
        }

        let newInfoRRA = { ...infoRRA };
        if (Object.values(newInfoRRA).some(val => val !== '')) {
            let newDespProcJud = { ...despProcJud };
            if (Object.values(newDespProcJud).some(val => val !== '')) {
                newInfoRRA.despProcJud = newDespProcJud;
            }
            if (Object.values(ideAdv).some(val => val !== '')) {
                newInfoRRA.ideAdv = [ideAdv];
            } else {
                newInfoRRA.ideAdv = [];
            }
            newInfoCRIRRF.infoRRA = newInfoRRA;
        }

        let newDedDepen = { ...dedDepen };
        if (Object.values(newDedDepen).some(val => val !== '')) {
            newInfoCRIRRF.dedDepen = newDedDepen;
        }

        let newPenAlim = { ...penAlim };
        if (Object.values(newPenAlim).some(val => val !== '')) {
            newInfoCRIRRF.penAlim = newPenAlim;
        }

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
        
        return {
            ...restOfData,
            infoCRIRRF: Object.values(newInfoCRIRRF).some(val => val !== '' || (Array.isArray(val) && val.length > 0) || (typeof val === 'object' && Object.values(val).some(v => v !== ''))) ? newInfoCRIRRF : undefined,
        };
    };

    const handleSave = async () => {
        if (!perms.canSave) {
            setMessage('Ação não permitida para seu perfil.');
            return;
        }
        
        console.log('Iniciando salvamento...');
        
        if (!validateForm()) {
            setMessage('Por favor, corrija os erros de validação antes de salvar.');
            console.log('Validação falhou');
            return;
        }
        
        console.log('Validação passou, preparando dados...');

        try {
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

            const unformattedFormData = formatDataForBackend(updatedFormData);
            console.log('Dados formatados:', unformattedFormData);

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
            
            console.log('Dados a enviar:', dataToSend);
            console.log('Headers:', getAuthHeaders());
            console.log('Enviando requisição para: http://localhost:8001/evtcontproc/');

            const response = await axios.post('http://localhost:8001/evtcontproc/', dataToSend, { 
                headers: getAuthHeaders(),
                timeout: 30000 // 30 segundos
            });
            console.log('Resposta do servidor:', response);
            
            if (response.status === 200 && response.data) {
                setMessage('Dados salvos com sucesso! Formulário será limpo em 2 segundos...');
                console.log('Dados salvos com sucesso!');
                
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

                // Clear form after 2 seconds so user sees the success message
                setTimeout(() => clearForm(), 2000);
            }
        } catch (error) {
            console.error('Erro ao salvar:', error);
            console.error('Detalhes do erro:', error.response);
            console.error('Dados do erro:', error.response?.data);
            const errorMessage = error.response ? JSON.stringify(error.response.data) : error.message;
            setMessage(`Erro ao salvar os dados: ${errorMessage}`);
        }
    };

    const clearForm = () => {
        setFormData(formatBackendData(null));
        setGilratAdjustments({});
        setCalculationResults([]);
        setIsEditing(true);
        setOriginalFormData(null);
        setMessage('Formulário limpo para novo lançamento.');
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

        try {
            setMessage('Iniciando cálculo-prévio...');
            
            const dataForBackend = formatDataForBackend(formData);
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

                const formattedData = formatBackendData({ parcelamentos: response.data.parcelamentos });
                setFormData(prev => ({ ...prev, parcelamentos: formattedData.parcelamentos }));

            } else {
                setMessage(`Erro no cálculo: ${response.status} - ${response.statusText}`);
            }
        } catch (error) {
            setMessage(`Erro ao realizar o cálculo. Detalhes: ${error.response ? error.response.data.detail : error.message}`);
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
                    <button type="button" className="gradient-button icon-btn" onClick={handleSave} title="Salvar">
                        💾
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
            </div>

            <div className="tabs">
                {tabs.map((t) => (
                    <button
                        key={t.key}
                        type="button"
                        className={`tab-btn ${activeTab === t.key ? 'active' : ''}`}
                        onClick={() => setActiveTab(t.key)}
                    >
                        {t.label}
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
                        <SelectField label="Tipo de Inscrição" name="tplnsc" section="ideEmpregador" value={formData.ideEmpregador.tplnsc} onChange={handleFieldChange}>
						    <option value="">Selecione</option>
                            <option value="1">CNPJ</option>
                            <option value="2">CPF</option>
                        </SelectField>
                        <InputField label="Número de Inscrição" name="nrinsc" section="ideEmpregador" value={formData.ideEmpregador.nrinsc} onChange={handleInputChange} maxLength={getNrInscMaxLength()} />
                        <InputField label="Código CNAE" name="codCNAE" section="ideEmpregador" value={formData.ideEmpregador.codCNAE} onChange={handleInputChange} maxLength="9" />
                        <InputField label="Natureza Jurídica" name="natJur" section="ideEmpregador" value={formData.ideEmpregador.natJur} onChange={handleInputChange} maxLength="5" />
						<SelectField label="Alíquota FAE" name="fae_id" section="ideEmpregador" value={formData.ideEmpregador.fae_id} onChange={handleFieldChange}>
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
                                <InputField label="Número do Processo" name="nrProcTrab" section="evtContProc" value={formData.evtContProc.nrProcTrab} onChange={handleInputChange} maxLength="25" />
                            </div>
                            <div className="form-item form-item-perApurPgto">
                            <InputField label="Mês e Ano de Pagamento" name="perApurPgto" section="evtContProc" value={formData.evtContProc.perApurPgto} onChange={handleInputChange} maxLength="22" />					
                            </div>
                            <div className="form-item form-item-perprocini">
                                <InputField label="Início" name="perprocini" section="evtContProc" value={formData.evtContProc.perprocini} onChange={handleInputChange} maxLength="7" />
                            </div>
                            <div className="form-item form-item-perprocfim">
                                <InputField label="Fim" name="perprocfim" section="evtContProc" value={formData.evtContProc.perprocfim} onChange={handleInputChange} maxLength="7" />
                            </div>
                            <div className="form-item form-item-ideSeqProc">
                                <InputField label="Sequencial" name="ideSeqProc" section="evtContProc" value={formData.evtContProc.ideSeqProc} onChange={handleInputChange} maxLength="3" />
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
                    <div className="form-row">
                        <InputField label="CPF do Trabalhador" name="cpfTrab" section="ideTrab" value={formData.ideTrab.cpfTrab} onChange={handleInputChange} maxLength="14" />
                    </div>
                )}
            </fieldset>
            )}

            {activeTab === 'calculos' && (
            <fieldset>
                <legend>
                    Opções de Parcelamento
                </legend>
                <div className="form-row">
                    <label>
                        <input
                            type="checkbox"
                            checked={hasInstallment}
                            onChange={(e) => setHasInstallment(e.target.checked)}
                            disabled={!isEditing}
                        />
                        Habilitar Parcelamento
                    </label>
                </div>

                {hasInstallment && (
                    <div className="form-row">
                        <SelectField
                            label="Tipo de Parcelamento"
                            name="installmentType"
                            section="parcelamento"
                            value={installmentType}
                            onChange={(e) => setInstallmentType(e.target.value)}
                            disabled={!isEditing}
                        >
                            <option value="none">Selecione</option>
                            <option value="cpc916">Artigo 916 do CPC</option>
                            <option value="judicial">Parcelamento Judicial</option>
                        </SelectField>

                        {installmentType === 'judicial' && (
                            <InputField
                                label="Número de Parcelas"
                                name="numInstallments"
                                section="parcelamento"
                                value={numInstallments}
                                onChange={(e) => setNumInstallments(e.target.value)}
                                type="number"
                                min="1"
                                disabled={!isEditing}
                            />
                        )}
                    </div>
                )}
            </fieldset>
            )}

            {activeTab === 'calculos' && (
            <fieldset>
                <legend>
                    Opção por Lançamentos Manuais
                </legend>
                <div className="form-row">
                    <label style={{ marginRight: '20px' }}>Deseja a opção por lançamentos manuais?</label>
                    <label style={{ marginRight: '15px' }}>
                        <input
                            type="radio"
                            name="manualEntry"
                            checked={manualEntryMode === 'sim'}
                            onChange={() => handleManualEntryChange('sim')}
                            disabled={!isEditing}
                        />
                        {' '}SIM
                    </label>
                    <label>
                        <input
                            type="radio"
                            name="manualEntry"
                            checked={manualEntryMode === 'nao'}
                            onChange={() => handleManualEntryChange('nao')}
                            disabled={!isEditing}
                        />
                        {' '}NÃO
                    </label>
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

            {activeTab === 'calculos' && Object.keys(gilratAdjustments).length > 0 && (
            <fieldset>
                <legend>Ajustes GILRAT por Ano</legend>
                <div className="form-row">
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
                    <button 
                        type="button" 
                        onClick={toggleResultadosModal} 
                        className="gradient-button"
                        disabled={manualEntryMode === 'sim'}
                    >
                        Consultar Tributos
                    </button>
                    <button 
                        type="button" 
                        onClick={toggleParcelamentoModal} 
                        className="gradient-button"
                        disabled={manualEntryMode === 'sim' || !formData.parcelamentos || formData.parcelamentos.length === 0}
                    >
                        Visualizar Parcelamento
                    </button>
                    {perms.canCalculate && (
                        <button 
                            type="button" 
                            onClick={handleCalculate} 
                            className="gradient-button"
                            disabled={manualEntryMode === 'sim'}
                        >
                            Calcular
                        </button>
                    )}
                    {perms.canDelete && (
                        <button 
                            type="button" 
                            onClick={handleDeleteCalculation} 
                            className="gradient-button delete-button"
                            disabled={manualEntryMode === 'sim'}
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
                                    <InputField label="INSS SAL" name="vrinss" section="calculoTributos" index={currentPeriodIndex} value={currentPeriod.vrinss} onChange={handleInputChange} maxLength="14" />
                                    <InputField label="BC CP 13°" name="vrBcCp13" section="calculoTributos" index={currentPeriodIndex} value={currentPeriod.vrBcCp13} onChange={handleInputChange} maxLength="14" />
                                    <InputField label="INSS 13°" name="vrinss13" section="calculoTributos" index={currentPeriodIndex} value={currentPeriod.vrinss13} onChange={handleInputChange} maxLength="14" />									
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
                <button type="button" className="gradient-button" onClick={() => setCurrentPeriodIndex(prev => Math.min(formData.calculoTributos.length - 1, prev + 1))} disabled={!formData.calculoTributos || formData.calculoTributos.length === 0 || currentPeriodIndex >= formData.calculoTributos.length - 1}>Próximo</button>
            </div>
            )}

            {activeTab === 'ir' && (
            <>
            <fieldset>
                <legend>
                    Informações de Imposto de Renda
                    <button type="button" onClick={toggleInfoIR} className="gradient-button collapse-btn">
                        {isInfoIRCollapsed ? '+' : '−'}
                    </button>
                </legend>
                {!isInfoIRCollapsed && (
                    <div className="form-row">
                        <SelectField label="Código da Receita" name="tpCR" section="infoCRIRRF" value={formData.infoCRIRRF.tpCR} onChange={handleInputChange}>
                            <option value="">Selecione</option>
                            <option value="593656">593656 - IRRF - Decisão da Justiça do Trabalho</option>
                            <option value="056152">056152 - IRRF - CCP/NINTER</option>
                            <option value="188951">188951 - IRRF - RRA</option>
                        </SelectField>
                        <InputField label="Valor do Imposto de Renda" name="vrCR" section="infoCRIRRF" value={formData.infoCRIRRF.vrCR} onChange={handleInputChange} maxLength="17" />
                        <InputField label="Valor do IR 13º" name="vrCR13" section="infoCRIRRF" value={formData.infoCRIRRF.vrCR13} onChange={handleInputChange} maxLength="17" />
                    </div>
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
                        <div className="form-row">
                            <InputField label="Rendimento Tributável" name="vrRendTrib" section="infoIR" value={formData.infoIR.vrRendTrib} onChange={handleInputChange} />
                            <InputField label="Rendimento Tributável 13°" name="vrRendTrib13" section="infoIR" value={formData.infoIR.vrRendTrib13} onChange={handleInputChange} disabled={formData.infoCRIRRF.tpCR === '188951'} />
                            <InputField label="Moléstia Grave" name="vrRendMoleGrave" section="infoIR" value={formData.infoIR.vrRendMoleGrave} onChange={handleInputChange} />
                            <InputField label="Moléstia Grave 13°" name="vrRendMoleGrave13" section="infoIR" value={formData.infoIR.vrRendMoleGrave13} onChange={handleInputChange} />
                        </div>
                        <div className="form-row">
                            <InputField label="Isenção 65 anos" name="vrRendIsen65" section="infoIR" value={formData.infoIR.vrRendIsen65} onChange={handleInputChange} />
                            <InputField label="Isenção 65 anos 13°" name="vrRendIsen65Dec" section="infoIR" value={formData.infoIR.vrRendIsen65Dec} onChange={handleInputChange} />
                            <InputField label="Juros de Mora" name="vrJurosMora" section="infoIR" value={formData.infoIR.vrJurosMora} onChange={handleInputChange} />
                            <InputField label="Juros de Mora 13°" name="vrJurosMora13" section="infoIR" value={formData.infoIR.vrJurosMora13} onChange={handleInputChange} />
                        </div>
                        <div className="form-row">
                            <InputField label="Previdência Oficial" name="vrPrevOficial" section="infoIR" value={formData.infoIR.vrPrevOficial} onChange={handleInputChange} />
                            <InputField label="Previdência Oficial 13°" name="vrPrevOficial13" section="infoIR" value={formData.infoIR.vrPrevOficial13} onChange={handleInputChange} />                                                
                                <InputField label="Outros Rendimentos Isentos" name="vlrRendIsenNTrib" section="infoIR" value={formData.infoIR.vlrRendIsenNTrib} onChange={handleInputChange} disabled={formData.infoCRIRRF.tpCR === '188951'} />
                            <TextAreaField label="Descrição Outros Rendimentos" name="descRedimentolsenNTrib" section="infoIR" value={formData.infoIR.descRedimentolsenNTrib} onChange={handleInputChange} disabled={formData.infoCRIRRF.tpCR === '188951'} />
                        </div>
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
                    <div className="form-row">
                        <InputField label="Data do Laudo" name="dtLaudo" section="infoIRComplem" value={formData.infoIRComplem.dtLaudo} onChange={handleInputChange} maxLength="10" />
                    </div>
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
                                        <InputField label="Número de Inscrição" name="nrlnsc" section="ideAdv" value={formData.ideAdv.nrlnsc} onChange={handleInputChange} maxLength={getNrInscAdvMaxLength()} />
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
                        <InputField label="Diárias" name="vlrDiarias" section="rendIsen0561" value={formData.rendIsen0561.vlrDiarias} onChange={handleInputChange} />
                        <InputField label="Ajuda de Custo" name="vlrAjudaCusto" section="rendIsen0561" value={formData.rendIsen0561.vlrAjudaCusto} onChange={handleInputChange} />
                        <InputField label="Ind. Rescisão Contrato" name="vlrindResContrato" section="rendIsen0561" value={formData.rendIsen0561.vlrindResContrato} onChange={handleInputChange} />
                        <InputField label="Abono Pecuniário" name="vlrAbonoPec" section="rendIsen0561" value={formData.rendIsen0561.vlrAbonoPec} onChange={handleInputChange} />
                        <InputField label="Auxílio Moradia" name="vlrAuxMoradia" section="rendIsen0561" value={formData.rendIsen0561.vlrAuxMoradia} onChange={handleInputChange} />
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
                    <div className="form-row">
                        <SelectField label="Tipo de Rendimento" name="tpRend" section="dedDepen" value={formData.dedDepen.tpRend} onChange={handleFieldChange}>
                            <option value="">Selecione</option>
                            <option value="11">Remuneração Mensal</option>
                            <option value="12">13º Salário</option>
                        </SelectField>
                        <InputField label="CPF do Dependente" name="cpfDep" section="dedDepen" value={formData.dedDepen.cpfDep} onChange={handleInputChange} maxLength="14" />
                        <InputField label="Valor da Dedução" name="vlrDeducao" section="dedDepen" value={formData.dedDepen.vlrDeducao} onChange={handleInputChange} />

                    </div>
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
                    <div className="form-row">
                        <SelectField label="Tipo de Rendimento" name="tpRend" section="penAlim" value={formData.penAlim.tpRend} onChange={handleFieldChange}>
                            <option value="">Selecione</option>
                            <option value="11">Remuneração Mensal</option>
                            <option value="12">13º Salário</option>
                            <option value="18">RRA</option>
                            <option value="79">Rendimento Isento ou Não Tributável</option>
                        </SelectField>
                        <InputField label="CPF do Dependente" name="cpfDep" section="penAlim" value={formData.penAlim.cpfDep} onChange={handleInputChange} maxLength="14" error={validationErrors.cpfDep} />
                        <InputField label="Valor da Pensão" name="vlrPensao" section="penAlim" value={formData.penAlim.vlrPensao} onChange={handleInputChange} error={validationErrors.vlrPensao} onBlur={handleBlur} />

                    </div>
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
                            <SelectField label="Tipo de Processo" name="tpProcRet" section="infoProcRet" value={formData.infoProcRet.tpProcRet} onChange={handleFieldChange}>
                                <option value="">Selecione</option>
                                <option value="1">Administrativo</option>
                                <option value="2">Judicial</option>
                            </SelectField>
                            <InputField label="Número do Processo" name="nrProcRet" section="infoProcRet" value={formData.infoProcRet.nrProcRet} onChange={handleInputChange} maxLength={formData.infoProcRet.tpProcRet === '1' ? '20' : '25'} />
                            <InputField label="Código de Suspensão" name="codSusp" section="infoProcRet" value={formData.infoProcRet.codSusp} onChange={handleInputChange} maxLength="14" />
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
                                        <SelectField label="Indicador de Apuração" name="indApuracao" section="infoValores" value={formData.infoValores.indApuracao} onChange={handleFieldChange}>
                                            <option value="">Selecione</option>
                                            <option value="1">Mensal</option>
                                            <option value="2">Anual (13º Salário)</option>
                                        </SelectField>
                                        <InputField label="Valor Não Retido" name="vlrNRetido" section="infoValores" value={formData.infoValores.vlrNRetido} onChange={handleInputChange} />
                                        <InputField label="Depósito Judicial" name="vlrDepJud" section="infoValores" value={formData.infoValores.vlrDepJud} onChange={handleInputChange} />
                                    </div>
                                    <div className="form-row">
                                        <InputField label="Valor Comp. Ano Calendário" name="vlrCmpAnoCal" section="infoValores" value={formData.infoValores.vlrCmpAnoCal} onChange={handleInputChange} />
                                        <InputField label="Valor Comp. Ano Anterior" name="vlrCmpAnoAnt" section="infoValores" value={formData.infoValores.vlrCmpAnoAnt} onChange={handleInputChange} />
                                        <InputField label="Valor Rendimento Suspenso" name="vlrRendSusp" section="infoValores" value={formData.infoValores.vlrRendSusp} onChange={handleInputChange} />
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
                                            <InputField label="CPF do Dependente" name="cpfDep" section="benefPen" index={index} value={benef.cpfDep} onChange={handleInputChange} maxLength="14" />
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
                                    <InputField label="CPF do Dependente" name="cpfDep" section="infoDep" index={index} value={dep.cpfDep} onChange={handleInputChange} maxLength="14" />
                                    <InputField label="Data de Nascimento" name="dtNascto" section="infoDep" index={index} value={dep.dtNascto} onChange={handleInputChange} maxLength="10" />
                                    <InputField label="Nome" name="nome" section="infoDep" index={index} value={dep.nome} onChange={handleInputChange} />
                                </div>
                                <div className="form-row">
                                    <SelectField label="Dependente IRRF" name="depIRRF" section="infoDep" index={index} value={dep.depIRRF} onChange={handleInputChange}>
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
                    type="button" 
                    className="gradient-button" 
                    onClick={goToNextTab} 
                    disabled={isLastTab}
                    title="Próxima Aba"
                >
                    Próximo ▶
                </button>
            </div>

            {message && <p>{message}</p>}
			{isResultadosModalOpen && (
			    <ResultadosModal data={calculationResults} onClose={toggleResultadosModal} title="Resultados do Cálculo" />
            )}
            {isParcelamentoModalOpen && (
                <ParcelamentoModal 
                    data={formData.parcelamentos} 
                    onClose={toggleParcelamentoModal} 
                    title="Dados do Parcelamento"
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
        </div>
        </FormEditContext.Provider>
    );
}
export default MainForm;