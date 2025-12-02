import React, { useState, useEffect, memo } from 'react';
import axios from 'axios';
import './App.css';
import eSocialLogo from './image2.png';

// Helper functions for formatting data between frontend and backend
const toCurrency = (num) => {
    if (num === null || num === undefined || num === '') return '';
    const value = parseFloat(num).toFixed(2);
    const [integerPart, decimalPart] = value.split('.');
    const formattedIntegerPart = integerPart.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    return `${formattedIntegerPart},${decimalPart}`;
};

const toDateString = (dateStr) => {
    if (!dateStr) return '';
    try {
        const date = new Date(dateStr);
        if (isNaN(date.getTime())) {
            return '';
        }
        const day = String(date.getUTCDate()).padStart(2, '0');
        const month = String(date.getUTCMonth() + 1).padStart(2, '0');
        const year = date.getUTCFullYear();
        return `${day}/${month}/${year}`;
    } catch (e) {
        return '';
    }
};

const formatBackendData = (data) => {
    const s = (val) => val || '';
    const n = (val) => val === null || val === undefined ? '' : String(val);
    const c = (val) => toCurrency(val);
    const d = (val) => toDateString(val);

    const emptyForm = {
        ideEmpregador: { tplnsc: '1', nrinsc: '', codCNAE: '', natJur: '' },
        evtContProc: { tpProc: '1', nrProcTrab: '', perApurPgto: '', ideSeqProc: '', obs: '', perprocini: '', perprocfim: '' },
        ideTrab: { cpfTrab: '', observacao: '' },
        calculoTributos: [],
        infoCRIRRF: { tpCR: '', vrCR: '', vrCR13: '' },
        infoIR: { vrRendTrib: '', vrRendTrib13: '', vrRendMoleGrave: '', vrRendMoleGrave13: '', vrRendIsen65: '', vrRendIsen65Dec: '', vrPrevOficial: '', vrPrevOficial13: '', vrJurosMora: '', vrJurosMora13: '', vlrRendIsenNTrib: '', descRedimentolsenNTrib: '' },
        infoRRA: { descRRA: '', qtdMesesRRA: '' },
        despProcJud: { vlrDespCustas: '', vlrDespAdvogados: '' },
        ideAdv: { tplnsc: '1', nrlnsc: '', vlrAdv: '' },
        rendIsen0561: { vlrDiarias: '', vlrAjudaCusto: '', vlrindResContrato: '', vlrAbonoPec: '', vlrAuxMoradia: '' },
        dedDepen: { tpRend: '11', cpfDep: '', vlrDeducao: '', codSusp: '' },
        penAlim: { tpRend: '11', cpfDep: '', vlrPensao: '', codSusp: '' },
        infoProcRet: { tpProcRet: '1', nrProcRet: '', codSusp: '' },
        infoValores: { indApuracao: '1', vlrNRetido: '', vlrDepJud: '', vlrCmpAnoCal: '', vlrCmpAnoAnt: '', vlrRendSusp: '' },
        dedSusp: [],
        benefPen: [],
        infoIRComplem: { dtLaudo: '', infoDep: [] }, // Corrected structure for initial empty state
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
            cpfTrab: s(data.cpfTrab),
            observacao: s(data.observacao),
        },
        calculoTributos: (data.calcTribs || []).map(calc => ({
            perRef: s(calc.perRef),
            vrBcCpMensal: c(calc.vrBcCpMensal),
            vrBcCp13: c(calc.vrBcCp13),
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
            cpfDep: s(dedDepen.cpfDep),
            vlrDeducao: c(dedDepen.vlrDeducao),
//            codSusp: s(dedDepen.codSusp),
        },
        penAlim: {
            tpRend: n(penAlim.tpRend),
            cpfDep: s(penAlim.cpfDep),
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
            cpfDep: s(b.cpfDep),
            vlrDepenSusp: c(b.vlrDepenSusp),
//            codSusp: s(b.codSusp),
        })),
        infoIRComplem: {
             dtLaudo: d(infoIRComplem.dtLaudo),
             infoDep: (infoIRComplem.infoDep || []).map(dep => ({
                cpfDep: s(dep.cpfDep),
                dtNascto: d(dep.dtNascto),
                nome: s(dep.nome),
                depIRRF: s(dep.depIRRF),
                tpDep: n(dep.tpDep),
                descrDep: s(dep.descrDep),
            })),
        },
    };
};

const InputField = React.forwardRef(({ label, name, value, onChange, section, index, subindex, ...props }, ref) => (
    <div className="form-group">
        <label>{label}</label>
        <input ref={ref} name={name} value={value || ''} onChange={onChange} data-section={section} data-index={index} data-subindex={subindex} {...props} />
    </div>
));

const SelectField = memo(({ label, name, value, onChange, section, index, children, ...props }) => (
    <div className="form-group">
        <label>{label}</label>
        <select name={name} value={value || ''} onChange={onChange} data-section={section} data-index={index} {...props}>
            {children}
        </select>
    </div>
));

const TextAreaField = memo(({ label, name, value, onChange, section, index, containerStyle, ...props }) => {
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
                style={{ overflowY: 'hidden' }}
                {...props}
            />
        </div>
    );
});

const ConsultaTributosModal = ({ data, onClose }) => {
    if (!data) {
        return null;
    }

    return (
        <div className="modal-overlay">
            <div className="modal-content">
                <h2>Consulta de Tributos</h2>
                <button onClick={onClose} className="modal-close-button">Fechar</button>
                <div className="modal-body">
                    <table>
                        <thead>
                            <tr>
                                <th>Período</th>
                                <th>BC CP Mensal</th>
                                <th>BC CP 13°</th>
                                <th>Contribuições</th>
                            </tr>
                        </thead>
                        <tbody>
                            {(data || []).map((periodo, index) => (
                                <tr key={index}>
                                    <td>{periodo.perRef}</td>
                                    <td>{periodo.vrBcCpMensal}</td>
                                    <td>{periodo.vrBcCp13}</td>
                                    <td>
                                        {periodo.infoCRContrib && periodo.infoCRContrib.length > 0 ? (
                                            <ul>
                                                {periodo.infoCRContrib.map((contrib, cIndex) => (
                                                    <li key={cIndex}>
                                                        {contrib.tpCR}: {contrib.vrCR} ({contrib.descrRec})
                                                    </li>
                                                ))}
                                            </ul>
                                        ) : 'N/A'}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

function MainForm() {
    const [formData, setFormData] = useState({
        ideEmpregador: { tplnsc: '1', nrinsc: '', codCNAE: '', natJur: '' },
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
        infoIRComplem: { dtLaudo: '', infoDep: [] }, // Corrected initial state here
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
    const [isConsultaModalOpen, setIsConsultaModalOpen] = useState(false);

    const toggleConsultaModal = () => {
        setIsConsultaModalOpen(prev => !prev);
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

    const [message, setMessage] = useState('');
    const [crData, setCrData] = useState([]);
    const [tipoDepenData, setTipoDepenData] = useState([]);
    const bcCpMensalRef = React.useRef(null);
    const receitaRefs = React.useRef([]);
	
    useEffect(() => {
        fetch('http://localhost:8000/tabcrprev/')
            .then(response => response.json())
            .then(data => setCrData(data))
            .catch(error => console.error('Error fetching CR data:', error));
    }, []);

    useEffect(() => {
        fetch('http://localhost:8000/tipodepen/')
            .then(response => response.json())
            .then(data => setTipoDepenData(data))
            .catch(error => console.error('Error fetching tipoDepen data:', error));
    }, []);

    useEffect(() => {
        if (bcCpMensalRef.current) {
            bcCpMensalRef.current.focus();
        }
    }, [currentPeriodIndex]);

    useEffect(() => {
        setTimeout(() => {
            const lastReceitaRef = receitaRefs.current[receitaRefs.current.length - 1];
            if (lastReceitaRef) {
                lastReceitaRef.focus();
            }
        }, 0);
    }, [formData.calculoTributos[currentPeriodIndex]?.infoCRContrib.length]);

    useEffect(() => {
        const startStr = formData.evtContProc.perprocini;
        const endStr = formData.evtContProc.perprocfim;

        if (startStr && startStr.length === 7 && endStr && endStr.length === 7) {
            const [startMonth, startYear] = startStr.split('/').map(Number);
            const [endMonth, endYear] = endStr.split('/').map(Number);

            if (!isNaN(startMonth) && !isNaN(startYear) && !isNaN(endMonth) && !isNaN(endYear)) {
                const newCalculoTributos = [];
                let currentDate = new Date(startYear, startMonth - 1, 1);
                const endDate = new Date(endYear, endMonth - 1, 1);

                while (currentDate <= endDate) {
                    const month = String(currentDate.getMonth() + 1).padStart(2, '0');
                    const year = currentDate.getFullYear();
                    newCalculoTributos.push({
                        perRef: `${month}/${year}`,
                        vrBcCpMensal: '',
                        vrBcCp13: '',
                        infoCRContrib: []
                    });
                    currentDate.setMonth(currentDate.getMonth() + 1);
                }
                setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
                setCurrentPeriodIndex(0);
            }
        } else {
            setFormData(prev => ({ ...prev, calculoTributos: [] }));
            setCurrentPeriodIndex(0);
        }
    }, [formData.evtContProc.perprocini, formData.evtContProc.perprocfim]);


    const formatCPF = (cpf) => {
        const cleaned = ('' + cpf).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,3})(\d{0,3})(\d{0,3})(\d{0,2})$/);
        if (!match) return cpf;
        return !match[2] ? match[1] :
            match[1] + '.' + match[2] + (match[3] ? '.' + match[3] : '') + (match[4] ? '-' + match[4] : '');
    };

    const formatCNPJ = (cnpj) => {
        const cleaned = ('' + cnpj).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,2})(\d{0,3})(\d{0,3})(\d{0,4})(\d{0,2})$/);
        if (!match) return cnpj;
        return !match[2] ? match[1] :
            match[1] + '.' + match[2] + '.' + match[3] + '/' + match[4] + (match[5] ? '-' + match[5] : '');
    };

    const formatProcessoJudicial = (processo) => {
        const cleaned = ('' + processo).replace(/\D/g, '');
        const match = cleaned.match(/^(\d{0,7})(\d{0,2})(\d{0,4})(\d{0,1})(\d{0,2})(\d{0,4})$/);
        if (!match) return processo;
        return !match[2] ? match[1] :
            match[1] + '-' + match[2] + '.' + match[3] + '.' + match[4] + '.' + match[5] + '.' + match[6];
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

        if (section === 'calculoTributos') {
            const newCalculoTributos = [...formData.calculoTributos];
            newCalculoTributos[index][name] = value;
            setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
        } else if (section === 'infoCRContrib') {
            const newCalculoTributos = [...formData.calculoTributos];
            const currentContributions = newCalculoTributos[index].infoCRContrib;

            currentContributions[subindex][name] = value;

            if (name === 'tpCR') {
                const isDuplicate = currentContributions.some((contrib, i) => contrib.tpCR === value && i !== parseInt(subindex));
                if (isDuplicate) {
                    alert("Código de Receita já utilizado neste período.");
                    currentContributions[subindex][name] = '';
                } else {
                    const selectedCR = crData.find(cr => cr.tpCRcod === value);
                    if (selectedCR) {
                        currentContributions[subindex].descrRec = selectedCR.descricaoCR;
                    }
                }
            }

            setFormData(prev => ({ ...prev, calculoTributos: newCalculoTributos }));
        } else if (section === 'dedSusp' || section === 'benefPen') {
            const newArray = [...formData[section]];
            newArray[index][name] = value;
            setFormData(prev => ({ ...prev, [section]: newArray }));
        } else if (section === 'infoDep') { // Handle infoDep nested in infoIRComplem
            setFormData(prevFormData => {
                const newInfoIRComplem = { ...prevFormData.infoIRComplem };
                const newInfoDepArray = [...newInfoIRComplem.infoDep];

                console.log('handleInputChange - infoDep:', { name, value, index });

                if (newInfoDepArray[index]) {
                    const updatedDep = { ...newInfoDepArray[index], [name]: value };
                    console.log('handleInputChange - updatedDep (before tpDep logic):', updatedDep);

                    if (name === 'tpDep') {
                        const selectedDep = tipoDepenData.find(d => d.codigo === value);
                        console.log('handleInputChange - selectedDep:', selectedDep);
                        updatedDep.descrDep = selectedDep ? selectedDep.descricao : '';
                    }
                    newInfoDepArray[index] = updatedDep;
                } else {
                    console.error('handleInputChange - newInfoDepArray[index] is undefined for index:', index);
                }
                
                newInfoIRComplem.infoDep = newInfoDepArray;
                console.log('handleInputChange - newInfoIRComplem (after update):', newInfoIRComplem);

                return {
                    ...prevFormData,
                    infoIRComplem: newInfoIRComplem
                };
            });
        } else if (section) {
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
                case 'vrBcCp13':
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
                    formattedValue = formatCurrency(value);
                    break;
                default:
                    break;
            }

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
        setFormData(prev => ({ ...prev, dedSusp: [...prev.dedSusp, { indTpDeducao: '1', vlrDedSusp: '' }] })); //, codSusp: ''
    };

    const removeDedSusp = (index) => {
        const newDedSusp = [...formData.dedSusp];
        newDedSusp.splice(index, 1);
        setFormData(prev => ({ ...prev, dedSusp: newDedSusp }));
    };

    const addBenefPen = () => {
        setFormData(prev => ({ ...prev, benefPen: [...prev.benefPen, { cpfDep: '', vlrDepenSusp: '' }] })); //, codSusp: ''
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
            if (typeof val !== 'string' || val === '') return ''; // Return empty string if it's empty
            // Keep as string, just change format
            return val.replace(/\./g, '').replace(',', '.');
        };

        const dataToSend = JSON.parse(JSON.stringify(data)); // Deep copy to avoid side effects

        // Recursive helper to apply unformatting to currency fields
        const applyUnformat = (obj) => {
            if (!obj) return;
            if (Array.isArray(obj)) {
                obj.forEach(item => applyUnformat(item));
            } else if (typeof obj === 'object') {
                for (const key in obj) {
                    if (obj.hasOwnProperty(key)) {
                        // Unformat only currency fields based on key name convention
                        if (key.startsWith('vr') || key.startsWith('vlr')) {
                            obj[key] = unformatCurrency(obj[key]);
                        } else {
                            // Recurse into nested objects
                            applyUnformat(obj[key]);
                        }
                    }
                }
            }
        };

        applyUnformat(dataToSend);
        return dataToSend;
    };

	// FUNÇÕES DE CRUD (Handlers)
    const handleSave = async () => {
        try {
            const dataToSend = formatDataForBackend(formData);
            const response = await axios.post('http://localhost:8000/evtcontproc/', dataToSend);
            if (response.status === 200) {
                setMessage('Dados salvos com sucesso!');
                // Re-query to get the fresh data from DB, including any backend-computed values
                await handleQuery(formData.ideTrab.cpfTrab);
            }
        } catch (error) {
            console.error('Erro ao salvar os dados:', error);
            const errorMessage = error.response ? JSON.stringify(error.response.data) : error.message;
            setMessage(`Erro ao salvar os dados: ${errorMessage}`);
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
            const response = await axios.get(`http://localhost:8000/evtcontproc/${cpfToQuery.replace(/\D/g, '')}`);
            if (response.status === 200) {
                const formattedData = formatBackendData(response.data);
                setFormData(formattedData);
                setMessage('Dados consultados e carregados com sucesso!');
            } else {
                setMessage(`Registro não encontrado: ${response.status} - ${response.statusText}`);
            }
        } catch (error) {
            console.error('Erro ao consultar os dados:', error);
            const errorMessage = error.response ? JSON.stringify(error.response.data) : error.message;
            setMessage(`Erro ao consultar os dados: ${errorMessage}`);
        }
    };

    const handleCalculate = async () => {
        const cpfToCalculate = formData.ideTrab.cpfTrab;
        if (!cpfToCalculate) {
            setMessage('Por favor, informe o CPF do Trabalhador para realizar o cálculo.');
            return;
        }

        try {
            setMessage('Iniciando cálculo...');
            const response = await axios.post(`http://localhost:8000/calculate/${cpfToCalculate.replace(/\D/g, '')}`);
            if (response.status === 200) {
                setMessage('Cálculo concluído com sucesso! Atualizando dados...');
                await handleQuery(cpfToCalculate);
            } else {
                setMessage(`Erro no cálculo: ${response.status} - ${response.statusText}`);
            }
        } catch (error) {
            console.error('Erro ao chamar o backend para cálculo:', error);
            setMessage(`Erro ao realizar o cálculo. Detalhes: ${error.response ? error.response.data.detail : error.message}`);
        }
    };
		
    const currentPeriod = formData.calculoTributos[currentPeriodIndex];

    return (
        <div className="form-container">
            <h2 className="form-title">
                <img src={eSocialLogo} alt="eSocial Logo" />
                <span>PREVIDENCIÁRIOS E IMPOSTO DE RENDA - S2501</span>
            </h2>
            <div className="button-group main-actions"> 
                <button onClick={handleSave}>Salvar</button>
                <button onClick={() => handleQuery()}>Consultar</button>
                <button onClick={handleCalculate}>Calcular</button>
            </div>
            <fieldset>
                <legend>
                    Identificação do Empregador
                    <button type="button" onClick={toggleIdeEmpregador} className="gradient-button">
                        {isIdeEmpregadorCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
                    </div>
                )}
            </fieldset>
			
			<fieldset>
				<legend>
                    Informações do Processo
                    <button type="button" onClick={toggleProcessoInfo} className="gradient-button">
                        {isProcessoInfoCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
                    </button>
                </legend>
                {!isProcessoInfoCollapsed && (
                    <>
                        <div className="form-row">
                            <div className="form-item">
                                <SelectField label="Tipo de Processo" name="tpProc" section="evtContProc" value={formData.evtContProc.tpProc} onChange={handleFieldChange}>						
								    <option value="">Selecione</option>
                                    <option value="1">Processo Judicial</option>
                                    <option value="2">Demanda submetida a CCP ou NINTER</option>
                                </SelectField>
                            </div>
                            <div className="form-item">
                                <InputField label="Número do Processo" name="nrProcTrab" section="evtContProc" value={formData.evtContProc.nrProcTrab} onChange={handleInputChange} maxLength="25" />
                            </div>
                            <div className="form-item">
                            <InputField label="Mês e Ano de Pagamento" name="perApurPgto" section="evtContProc" value={formData.evtContProc.perApurPgto} onChange={handleInputChange} maxLength="22" />					
                            </div>
                            <div className="form-item">
                                <InputField label="Início" name="perprocini" section="evtContProc" value={formData.evtContProc.perprocini} onChange={handleInputChange} maxLength="7" />
                            </div>
                            <div className="form-item">
                                <InputField label="Fim" name="perprocfim" section="evtContProc" value={formData.evtContProc.perprocfim} onChange={handleInputChange} maxLength="7" />
                            </div>
                            <div className="form-item">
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
			
            <fieldset>
                <legend>
                    Identificação do Trabalhador
                    <button type="button" onClick={toggleIdeTrabalhador} className="gradient-button">
                        {isIdeTrabalhadorCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
                    </button>
                </legend>
                {!isIdeTrabalhadorCollapsed && (
                    <div className="form-row">
                        <InputField label="CPF do Trabalhador" name="cpfTrab" section="ideTrab" value={formData.ideTrab.cpfTrab} onChange={handleInputChange} maxLength="14" />
                    </div>
                )}
            </fieldset>

            <fieldset>
                <legend>
                    Cálculo de Tributos
                    <div>
                        <button type="button" onClick={toggleConsultaModal} className="gradient-button">
                            Consultar
                        </button>
                        <button type="button" onClick={toggleCalculoTributos} className="gradient-button">
                            {isCalculoTributosCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
                        </button>
                    </div>
                </legend>
                {!isCalculoTributosCollapsed && (
                    <>
                        {formData.calculoTributos.length === 0 && <p>Preencha os campos "Início" e "Fim" no formato mm/aaaa para gerar os períodos.</p>}
                        {currentPeriod && (
                            <>
                                <div className="form-row">
                                    <InputField label="Período" name="perRef" section="calculoTributos" index={currentPeriodIndex} readOnly value={currentPeriod.perRef} />
                                    <InputField ref={bcCpMensalRef} label="BC CP Mensal" name="vrBcCpMensal" section="calculoTributos" index={currentPeriodIndex} value={currentPeriod.vrBcCpMensal} onChange={handleInputChange} maxLength="17" />
                                    <InputField label="BC CP 13°" name="vrBcCp13" section="calculoTributos" index={currentPeriodIndex} value={currentPeriod.vrBcCp13} onChange={handleInputChange} maxLength="17" />
                                </div>
                                <fieldset>
                                    <legend>Informações das Contribuições Sociais</legend>
                                    <datalist id="cr-list">
                                        {crData.map(cr => (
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
                            </>
                        )}
                    </>
                )}
            </fieldset>
            <div className="button-group">
                <button type="button" className="gradient-button" onClick={() => setCurrentPeriodIndex(prev => Math.max(0, prev - 1))} disabled={!formData.calculoTributos || formData.calculoTributos.length === 0 || currentPeriodIndex === 0}>Anterior</button>
                <button type="button" className="gradient-button" onClick={() => setCurrentPeriodIndex(prev => Math.min(formData.calculoTributos.length - 1, prev + 1))} disabled={!formData.calculoTributos || formData.calculoTributos.length === 0 || currentPeriodIndex >= formData.calculoTributos.length - 1}>Próximo</button>
            </div>

            <fieldset>
                <legend>
                    Informações de Imposto de Renda
                    <button type="button" onClick={toggleInfoIR} className="gradient-button">
                        {isInfoIRCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
                    <button type="button" onClick={toggleImpostoRenda} className="gradient-button">
                        {isImpostoRendaCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
                    </button>
                </legend>
                {!isImpostoRendaCollapsed && (
                    <>
                        <div className="form-row">
                            <InputField label="Rendimento Tributável" name="vrRendTrib" section="infoIR" value={formData.infoIR.vrRendTrib} onChange={handleInputChange} />
                            <InputField label="Rendimento Tributável 13°" name="vrRendTrib13" section="infoIR" value={formData.infoIR.vrRendTrib13} onChange={handleInputChange} />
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
                                <InputField label="Outros Rendimentos Isentos" name="vlrRendIsenNTrib" section="infoIR" value={formData.infoIR.vlrRendIsenNTrib} onChange={handleInputChange} />
                            <TextAreaField label="Descrição Outros Rendimentos" name="descRedimentolsenNTrib" section="infoIR" value={formData.infoIR.descRedimentolsenNTrib} onChange={handleInputChange} />
                        </div>
                    </>
                )}
            </fieldset>

            <fieldset>
                <legend>
                    Informação Rendimentos Recebidos Acumuladamente - RRA
                    <button type="button" onClick={toggleInfoRRA} className="gradient-button">
                        {isInfoRRACollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
                                <button type="button" onClick={toggleDespesasProcJud} className="gradient-button">
                                    {isDespesasProcJudCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
                                </button>
                            </legend>
                            {!isDespesasProcJudCollapsed && (
                                <div className="form-row">
                                    <InputField label="Custas Judiciais" name="vlrDespCustas" section="despProcJud" value={formData.despProcJud.vlrDespCustas} onChange={handleInputChange} />
                                    <InputField label="Honorários Advocatícios" name="vlrDespAdvogados" section="despProcJud" value={formData.despProcJud.vlrDespAdvogados} onChange={handleInputChange} />
                                </div>
                            )}
                        </fieldset>
                        <fieldset>
                            <legend>
                                Identificação do Advogado
                                <button type="button" onClick={toggleIdeAdvogado} className="gradient-button">
                                    {isIdeAdvogadoCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
                    </>
                )}
            </fieldset>

            <fieldset>
                <legend>
                    Rendimentos Isentos (0561)
                    <button type="button" onClick={toggleRendimentosIsentos} className="gradient-button">
                        {isRendimentosIsentosCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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

            <fieldset>
                <legend>
                    Deduções de Dependentes
                    <button type="button" onClick={toggleDedDependentes} className="gradient-button">
                        {isDedDependentesCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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

            <fieldset>
                <legend>
                    Pensão Alimentícia
                    <button type="button" onClick={togglePensaoAlimenticia} className="gradient-button">
                        {isPensaoAlimenticiaCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
                        <InputField label="CPF do Dependente" name="cpfDep" section="penAlim" value={formData.penAlim.cpfDep} onChange={handleInputChange} maxLength="14" />
                        <InputField label="Valor da Pensão" name="vlrPensao" section="penAlim" value={formData.penAlim.vlrPensao} onChange={handleInputChange} />

                    </div>
                )}
            </fieldset>

            <fieldset>
                <legend>
                    Processos de Não Retenção de Tributos
                    <button type="button" onClick={toggleProcNaoRetencao} className="gradient-button">
                        {isProcNaoRetencaoCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
                            <InputField label="Número do Processo" name="nrProcRet" section="infoProcRet" value={formData.infoProcRet.nrProcRet} onChange={handleInputChange} />
                            <InputField label="Código de Suspensão" name="codSusp" section="infoProcRet" value={formData.infoProcRet.codSusp} onChange={handleInputChange} />
                        </div>
                        <fieldset>
                            <legend>
                                Valores
                                <button type="button" onClick={toggleValores} className="gradient-button">
                                    {isValoresCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
                                <button type="button" onClick={toggleDeducoesSuspensas} className="gradient-button">
                                    {isDeducoesSuspensasCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
                                <button type="button" onClick={toggleBeneficiariosPensao} className="gradient-button">
                                    {isBeneficiariosPensaoCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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

            <fieldset>
                <legend>
                    Moléstia Grave
                    <button type="button" onClick={toggleMolestiaGrave} className="gradient-button">
                        {isMolestiaGraveCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
                    </button>
                </legend>
                {!isMolestiaGraveCollapsed && (
                    <div className="form-row">
                        <InputField label="Data do Laudo" name="dtLaudo" section="infoIRComplem" value={formData.infoIRComplem.dtLaudo} onChange={handleInputChange} maxLength="10" />
                    </div>
                )}
            </fieldset>

            <fieldset>
                <legend>
                    Dependentes não Cadastrados
                    <button type="button" onClick={toggleDependentesNaoCadastrados} className="gradient-button">
                        {isDependentesNaoCadastradosCollapsed ? 'Expandir (+)' : 'Reduzir (-)'}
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
            <div className="button-group">
                <button type="button" className="submit-button" onClick={handleSave}>Salvar</button>
            </div>	
            {message && <p>{message}</p>}
			{isConsultaModalOpen && (
			    <ConsultaTributosModal data={formData.calculoTributos} onClose={toggleConsultaModal} />
            )}
        </div>
    );
}
export default MainForm;