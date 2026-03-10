/**
 * S-2500 Options - Arrays de opções do XSD evtProcTrab
 * Versão: S-1.3 (v_S_01_03_00)
 * 
 * Este arquivo contém todos os ENUMs e opções necessárias para o S-2500
 */

// ============================================
// TIPO DE CONTRATO (tpContr) - 9 opções
// ============================================
export const TP_CONTR_OPTIONS = [
  { value: '1', label: 'Trabalhador com vínculo formalizado, sem alteração nas datas de admissão e de desligamento' },
  { value: '2', label: 'Trabalhador com vínculo formalizado, com alteração na data de admissão' },
  { value: '3', label: 'Trabalhador com vínculo formalizado, com inclusão ou alteração de data de desligamento' },
  { value: '4', label: 'Trabalhador com vínculo formalizado, com alteração nas datas de admissão e desligamento' },
  { value: '5', label: 'Empregado com reconhecimento de vínculo' },
  { value: '6', label: 'Trabalhador sem vínculo de emprego/estatutário (TSVE), sem reconhecimento de vínculo empregatício' },
  { value: '7', label: 'Trabalhador com vínculo de emprego formalizado em período anterior ao eSocial' },
  { value: '8', label: 'Responsabilidade indireta' },
  { value: '9', label: 'Unicidade contratual' }
];

// Labels curtos para exibição em grids
export const TP_CONTR_SHORT = {
  '1': 'Vínculo sem alteração',
  '2': 'Alteração data admissão',
  '3': 'Alteração data deslig.',
  '4': 'Alteração ambas datas',
  '5': 'Reconhecimento vínculo',
  '6': 'TSVE sem vínculo',
  '7': 'Vínculo pré-eSocial',
  '8': 'Resp. indireta',
  '9': 'Unicidade contratual'
};

// ============================================
// INDICADOR DE CONTRATO (indContr)
// ============================================
export const IND_CONTR_OPTIONS = [
  { value: 'S', label: 'Sim - Contrato cadastrado no eSocial' },
  { value: 'N', label: 'Não - Contrato NÃO cadastrado no eSocial' }
];

// ============================================
// INDICADORES S/N
// ============================================
export const SIM_NAO_OPTIONS = [
  { value: 'S', label: 'Sim' },
  { value: 'N', label: 'Não' }
];

// ============================================
// CATEGORIA DO TRABALHADOR (codCateg) - Tabela 01
// ============================================
export const COD_CATEG_OPTIONS = [
  // Empregados
  { value: '101', label: '101 - Empregado - Geral, inclusive o empregado público da administração direta ou indireta' },
  { value: '102', label: '102 - Empregado - Trabalhador Rural por Pequeno Prazo' },
  { value: '103', label: '103 - Empregado - Aprendiz' },
  { value: '104', label: '104 - Empregado - Doméstico' },
  { value: '105', label: '105 - Empregado - Contrato a termo firmado nos termos da Lei 9.601/98' },
  { value: '106', label: '106 - Trabalhador Temporário - Contrato Lei 6.019/74' },
  { value: '107', label: '107 - Empregado - Contrato de trabalho Verde e Amarelo' },
  { value: '108', label: '108 - Empregado - Verde e Amarelo com acordo para antecipação mensal da multa rescisória do FGTS' },
  { value: '111', label: '111 - Empregado - Contrato de trabalho Intermitente' },
  
  // Avulsos
  { value: '201', label: '201 - Trabalhador Avulso Portuário' },
  { value: '202', label: '202 - Trabalhador Avulso Não Portuário' },
  
  // Servidores Públicos
  { value: '301', label: '301 - Servidor Público Titular de Cargo Efetivo - Estatutário' },
  { value: '302', label: '302 - Servidor Público Ocupante de Cargo exclusivo em comissão' },
  { value: '303', label: '303 - Servidor Público - Exercício de Mandato Eletivo' },
  { value: '305', label: '305 - Servidor Público indicado para conselho ou órgão representativo' },
  { value: '306', label: '306 - Servidor Público Contratado por Tempo Determinado' },
  { value: '307', label: '307 - Militar' },
  { value: '308', label: '308 - Conscrito' },
  { value: '309', label: '309 - Agente Público - Outros' },
  
  // Contribuintes Individuais
  { value: '721', label: '721 - Contribuinte Individual - Diretor não empregado, com FGTS' },
  { value: '722', label: '722 - Contribuinte Individual - Diretor não empregado, sem FGTS' },
  { value: '723', label: '723 - Contribuinte Individual - Empresário, sócio ou membro de conselho de administração' },
  { value: '731', label: '731 - Contribuinte Individual - Transportador autônomo de passageiros' },
  { value: '734', label: '734 - Contribuinte Individual - Transportador autônomo de carga' },
  { value: '738', label: '738 - Contribuinte Individual - MEI' },
  { value: '741', label: '741 - Contribuinte Individual - Microempreendedor Individual - empregador' },
  { value: '761', label: '761 - Contribuinte Individual - Cooperado que presta serviço a empresa' },
  { value: '771', label: '771 - Contribuinte Individual - Autônomo em geral' },
  
  // Outros
  { value: '901', label: '901 - Estagiário' },
  { value: '902', label: '902 - Médico Residente' },
  { value: '903', label: '903 - Bolsista' },
  { value: '904', label: '904 - Participante de curso de formação' },
  { value: '905', label: '905 - Atleta não profissional em formação' }
];

// ============================================
// NATUREZA DA ATIVIDADE (natAtividade)
// ============================================
export const NAT_ATIVIDADE_OPTIONS = [
  { value: '1', label: 'Trabalho urbano' },
  { value: '2', label: 'Trabalho rural' }
];

// ============================================
// REGIME TRABALHISTA (tpRegTrab)
// ============================================
export const TP_REG_TRAB_OPTIONS = [
  { value: '1', label: 'CLT - Consolidação das Leis do Trabalho e legislações trabalhistas específicas' },
  { value: '2', label: 'Estatutário/Legislação específica - Estatuto do servidor público' }
];

// ============================================
// REGIME PREVIDENCIÁRIO (tpRegPrev)
// ============================================
export const TP_REG_PREV_OPTIONS = [
  { value: '1', label: 'RGPS - Regime Geral de Previdência Social' },
  { value: '2', label: 'RPPS - Regime Próprio de Previdência Social' },
  { value: '3', label: 'Regime de Previdência Social no exterior' }
];

// ============================================
// TEMPO PARCIAL (tmpParc)
// ============================================
export const TMP_PARC_OPTIONS = [
  { value: '0', label: 'Não é contrato em tempo parcial' },
  { value: '1', label: 'Limitado a 25 horas semanais' },
  { value: '2', label: 'Limitado a 30 horas semanais' },
  { value: '3', label: 'Limitado a 26 horas semanais' }
];

// ============================================
// TIPO DE CONTRATO DURAÇÃO (tpContr em duracao)
// ============================================
export const TP_CONTR_DURACAO_OPTIONS = [
  { value: '1', label: 'Prazo indeterminado' },
  { value: '2', label: 'Prazo determinado, definido em dias' },
  { value: '3', label: 'Prazo determinado, vinculado à ocorrência de um fato' }
];

// ============================================
// MOTIVO DE DESLIGAMENTO (mtvDeslig) - Tabela 19
// ============================================
export const MTV_DESLIG_OPTIONS = [
  { value: '01', label: '01 - Rescisão com justa causa, por iniciativa do empregador' },
  { value: '02', label: '02 - Rescisão sem justa causa, por iniciativa do empregador' },
  { value: '03', label: '03 - Rescisão antecipada do contrato a termo por iniciativa do empregador' },
  { value: '04', label: '04 - Rescisão antecipada do contrato a termo por iniciativa do empregado' },
  { value: '05', label: '05 - Rescisão por culpa recíproca' },
  { value: '06', label: '06 - Rescisão por término do contrato a termo' },
  { value: '07', label: '07 - Rescisão do contrato de trabalho por iniciativa do empregado' },
  { value: '09', label: '09 - Rescisão por acordo entre as partes (Art. 484-A CLT)' },
  { value: '10', label: '10 - Rescisão por falecimento do empregador individual' },
  { value: '11', label: '11 - Rescisão por falecimento do empregado' },
  { value: '12', label: '12 - Rescisão por aposentadoria do empregado' },
  { value: '14', label: '14 - Extinção do contrato por encerramento da empresa' },
  { value: '15', label: '15 - Rescisão por término de contrato a termo de diretoria não empregado' },
  { value: '16', label: '16 - Exoneração de cargo efetivo de servidor público' },
  { value: '17', label: '17 - Demissão de servidor público' },
  { value: '18', label: '18 - Vacância por posse em outro cargo inacumulável' },
  { value: '25', label: '25 - Rescisão por cessação de atividades do empregador, com antecipação de decisão judicial' },
  { value: '27', label: '27 - Rescisão indireta por culpa do empregador' },
  { value: '28', label: '28 - Extinção de contrato por término de atividades' },
  { value: '29', label: '29 - Rescisão por transferência de empregado para empresa do mesmo grupo econômico' },
  { value: '30', label: '30 - Rescisão por transferência de empregado entre empresas consorciadas' },
  { value: '31', label: '31 - Rescisão por falta de registro de desligamento anterior' },
  { value: '32', label: '32 - Término de contrato de trabalho por motivo de falecimento do titular' },
  { value: '33', label: '33 - Rescisão indireta por culpa do empregador' },
  { value: '34', label: '34 - Extinção normal do contrato a termo' },
  { value: '35', label: '35 - Término de cessão/requisição/exercício em outro órgão' },
  { value: '36', label: '36 - Término de mandato eletivo' },
  { value: '37', label: '37 - Término de mandato em conselho' },
  { value: '40', label: '40 - Mudança de regime trabalhista' },
  { value: '43', label: '43 - Reintegração' },
  { value: '44', label: '44 - Reversão' }
];

// ============================================
// MOTIVO DE DESLIGAMENTO TSVE (mtvDesligTSV) - Tabela 25
// Para categorias 7XX (Contribuintes Individuais) e 9XX (Outros)
// ============================================
export const MTV_DESLIG_TSV_OPTIONS = [
  { value: '01', label: '01 - Exoneração do diretor não empregado, sem justa causa, por deliberação da assembleia, dos sócios cotistas ou por ato do sócio quotista' },
  { value: '02', label: '02 - Término de mandato do diretor não empregado' },
  { value: '03', label: '03 - Exoneração do diretor não empregado, por destituição, por ato do sócio quotista' },
  { value: '04', label: '04 - Exoneração do diretor não empregado, por destituição, por ato judicial' },
  { value: '05', label: '05 - Exoneração de conselheiro por término de mandato' },
  { value: '06', label: '06 - Exoneração de conselheiro por destituição' },
  { value: '07', label: '07 - Conclusão de estágio ou desligamento a pedido' },
  { value: '08', label: '08 - Conclusão ou interrupção de residência médica' },
  { value: '09', label: '09 - Conclusão de bolsa de estudos' },
  { value: '10', label: '10 - Morte do trabalhador' },
  { value: '99', label: '99 - Outros' }
];

// ============================================
// PENSÃO ALIMENTÍCIA (pensAlim)
// ============================================
export const PENS_ALIM_OPTIONS = [
  { value: '0', label: 'Não existe pensão alimentícia' },
  { value: '1', label: 'Percentual de pensão alimentícia' },
  { value: '2', label: 'Valor de pensão alimentícia' },
  { value: '3', label: 'Percentual e valor de pensão alimentícia' }
];

// ============================================
// UNIDADE SALÁRIO FIXO (undSalFixo)
// ============================================
export const UND_SAL_FIXO_OPTIONS = [
  { value: '1', label: 'Por hora' },
  { value: '2', label: 'Por dia' },
  { value: '3', label: 'Por semana' },
  { value: '4', label: 'Por quinzena' },
  { value: '5', label: 'Por mês' },
  { value: '6', label: 'Por tarefa' },
  { value: '7', label: 'Não aplicável - salário exclusivamente variável' }
];

// ============================================
// CBO - Principais códigos (Tabela 24)
// ============================================
export const CBO_OPTIONS = [
  { value: '', label: 'Selecione o CBO' },
  { value: '111105', label: '111105 - Senador' },
  { value: '111205', label: '111205 - Deputado Federal' },
  { value: '121010', label: '121010 - Diretor de Empresa' },
  { value: '142105', label: '142105 - Gerente Administrativo' },
  { value: '142205', label: '142205 - Gerente Financeiro' },
  { value: '142305', label: '142305 - Gerente de RH' },
  { value: '142405', label: '142405 - Gerente de Vendas' },
  { value: '211105', label: '211105 - Atuário' },
  { value: '211205', label: '211205 - Estatístico' },
  { value: '212205', label: '212205 - Engenheiro Civil' },
  { value: '213205', label: '213205 - Engenheiro Elétrico' },
  { value: '214105', label: '214105 - Arquiteto' },
  { value: '221105', label: '221105 - Biólogo' },
  { value: '223505', label: '223505 - Enfermeiro' },
  { value: '225105', label: '225105 - Médico Clínico Geral' },
  { value: '225125', label: '225125 - Médico do Trabalho' },
  { value: '226305', label: '226305 - Fisioterapeuta' },
  { value: '226310', label: '226310 - Terapeuta Ocupacional' },
  { value: '231105', label: '231105 - Professor de nível superior' },
  { value: '241005', label: '241005 - Advogado' },
  { value: '252105', label: '252105 - Administrador' },
  { value: '252205', label: '252205 - Contador' },
  { value: '253115', label: '253115 - Analista de RH' },
  { value: '317110', label: '317110 - Programador de Sistemas' },
  { value: '351305', label: '351305 - Técnico em Contabilidade' },
  { value: '351310', label: '351310 - Assistente de Contabilidade' },
  { value: '411005', label: '411005 - Auxiliar de Escritório' },
  { value: '411010', label: '411010 - Assistente Administrativo' },
  { value: '412105', label: '412105 - Datilógrafo' },
  { value: '412205', label: '412205 - Contínuo' },
  { value: '414105', label: '414105 - Almoxarife' },
  { value: '421105', label: '421105 - Caixa' },
  { value: '422105', label: '422105 - Recepcionista' },
  { value: '510105', label: '510105 - Supervisor Administrativo' },
  { value: '514320', label: '514320 - Porteiro' },
  { value: '514325', label: '514325 - Vigia' },
  { value: '515105', label: '515105 - Garçom' },
  { value: '516105', label: '516105 - Empregado Doméstico' },
  { value: '517410', label: '517410 - Vigilante' },
  { value: '521105', label: '521105 - Vendedor de Comércio Varejista' },
  { value: '521110', label: '521110 - Promotor de Vendas' },
  { value: '521115', label: '521115 - Demonstrador de Mercadorias' },
  { value: '622020', label: '622020 - Trabalhador Agrícola' },
  { value: '715210', label: '715210 - Pedreiro' },
  { value: '716610', label: '716610 - Pintor de Obras' },
  { value: '724110', label: '724110 - Torneiro Mecânico' },
  { value: '782305', label: '782305 - Motorista de Caminhão' },
  { value: '782510', label: '782510 - Motorista de Ônibus' },
  { value: '848505', label: '848505 - Operador de Produção' },
  { value: '950305', label: '950305 - Manutenção Predial' }
];

// ============================================
// INDICADOR DE REPERCUSSÃO (indReperc)
// ============================================
export const IND_REPERC_OPTIONS = [
  { value: '1', label: 'Decisão com repercussão tributária e/ou FGTS, com rendimentos a discriminar em S-2501' },
  { value: '2', label: 'Decisão sem repercussão tributária ou FGTS' },
  { value: '3', label: 'Repercussão exclusiva para declaração de IR - com rendimentos a discriminar em S-2501' },
  { value: '4', label: 'Repercussão exclusiva para declaração de IR - com depósito judicial' },
  { value: '5', label: 'Repercussão tributária e/ou FGTS, com depósito judicial' }
];

// ============================================
// GRAU DE EXPOSIÇÃO (grauExp)
// ============================================
export const GRAU_EXP_OPTIONS = [
  { value: '1', label: '1 - Não ensejador de aposentadoria especial' },
  { value: '2', label: '2 - Ensejador de aposentadoria especial - FAE 15 - 15 anos de contribuição' },
  { value: '3', label: '3 - Ensejador de aposentadoria especial - FAE 20 - 20 anos de contribuição' },
  { value: '4', label: '4 - Ensejador de aposentadoria especial - FAE 25 - 25 anos de contribuição' }
];

// ============================================
// UF - Estados do Brasil
// ============================================
export const UF_OPTIONS = [
  { value: 'AC', label: 'AC - Acre' },
  { value: 'AL', label: 'AL - Alagoas' },
  { value: 'AM', label: 'AM - Amazonas' },
  { value: 'AP', label: 'AP - Amapá' },
  { value: 'BA', label: 'BA - Bahia' },
  { value: 'CE', label: 'CE - Ceará' },
  { value: 'DF', label: 'DF - Distrito Federal' },
  { value: 'ES', label: 'ES - Espírito Santo' },
  { value: 'GO', label: 'GO - Goiás' },
  { value: 'MA', label: 'MA - Maranhão' },
  { value: 'MG', label: 'MG - Minas Gerais' },
  { value: 'MS', label: 'MS - Mato Grosso do Sul' },
  { value: 'MT', label: 'MT - Mato Grosso' },
  { value: 'PA', label: 'PA - Pará' },
  { value: 'PB', label: 'PB - Paraíba' },
  { value: 'PE', label: 'PE - Pernambuco' },
  { value: 'PI', label: 'PI - Piauí' },
  { value: 'PR', label: 'PR - Paraná' },
  { value: 'RJ', label: 'RJ - Rio de Janeiro' },
  { value: 'RN', label: 'RN - Rio Grande do Norte' },
  { value: 'RO', label: 'RO - Rondônia' },
  { value: 'RR', label: 'RR - Roraima' },
  { value: 'RS', label: 'RS - Rio Grande do Sul' },
  { value: 'SC', label: 'SC - Santa Catarina' },
  { value: 'SE', label: 'SE - Sergipe' },
  { value: 'SP', label: 'SP - São Paulo' },
  { value: 'TO', label: 'TO - Tocantins' }
];

// ============================================
// TIPO DE INSCRIÇÃO (tpInsc)
// ============================================
export const TP_INSC_OPTIONS = [
  { value: '1', label: 'CNPJ' },
  { value: '2', label: 'CPF' }
];

// ============================================
// HELPERS - REGRAS CONDICIONAIS XSD S-2500
// ============================================

/**
 * Retorna label de uma opção pelo value
 */
export function getOptionLabel(options, value) {
  const opt = options.find(o => o.value === value);
  return opt ? opt.label : value;
}

/**
 * Verifica se tipo de contrato requer matricula
 * XSD diz N para tpContr=5,6, mas na prática o eSocial EXIGE matrícula
 * quando indContr=S e tpContr=5 (admissão por decisão judicial) — erro 1774/1775 sem ela.
 * tpContr=6 (TSVE sem vínculo) não usa matrícula se indContr=N.
 * Exceção: tpContr=7 (vínculo anterior ao eSocial) sempre exige matrícula.
 */
export function requiresMatricula(tpContr, indContr = 'S') {
  // tpContr=7: vínculo anterior ao eSocial, matrícula sempre obrigatória
  if (tpContr === '7') return true;
  if (indContr !== 'S') return false;
  // tpContr=5 com indContr=S precisa de matrícula (referencia S-2200 no RET)
  // Apenas tpContr=6 é dispensado
  return tpContr !== '6';
}

/**
 * Verifica se tipo de contrato requer/permite ideResp
 * XSD: ideResp O (obrigatório) se tpContr=8, OC (opcional) se tpContr=6
 * Validação: tpContr deve ser [6, 8] se o grupo ideResp for informado
 */
export function requiresIdeResp(tpContr) {
  return ['6', '8'].includes(tpContr);
}

/**
 * Verifica se tipo de contrato requer unicContr (OBRIGATÓRIO quando tpContr=9)
 * XSD: unicContr O se tpContr=9 (Unicidade contratual)
 */
export function requiresUnicContr(tpContr) {
  return tpContr === '9';
}

/**
 * Verifica se indContr = N requer infoCompl completo
 * XSD: infoCompl O se indContr=N
 */
export function requiresInfoCompl(indContr) {
  return indContr === 'N';
}

/**
 * Verifica se indReperc requer idePeriodo (discriminação de períodos)
 * XSD: idePeriodo O se indReperc in [1, 5]
 */
export function requiresIdePeriodo(indReperc) {
  return ['1', '5'].includes(indReperc);
}

/**
 * Verifica se categoria é intermitente (requer infoInterm)
 * XSD: infoInterm O se codCateg=111
 */
export function isIntermitente(codCateg) {
  return codCateg === '111';
}

/**
 * Verifica se categoria é TSVE (Trabalhador Sem Vínculo de Emprego)
 * Categorias 7XX (Contribuintes Individuais) e 9XX (Outros)
 * Usado para determinar se deve exibir mtvDesligTSV em vez de mtvDeslig
 */
export function isTSVE(codCateg) {
  if (!codCateg) return false;
  const cat = parseInt(codCateg);
  return (cat >= 700 && cat < 800) || (cat >= 900 && cat < 1000);
}

/**
 * Verifica se dtAdmOrig é obrigatório
 * XSD: dtAdmOrig O se tpContr in [2, 4]
 */
export function requiresDtAdmOrig(tpContr) {
  return ['2', '4'].includes(tpContr);
}

/**
 * Verifica se infoVinc é obrigatório
 * XSD: infoVinc O se tpContr != 6
 */
export function requiresInfoVinc(tpContr) {
  return tpContr !== '6';
}

/**
 * Verifica se mudCategAtiv é obrigatório
 * XSD: mudCategAtiv O se indCateg=S ou indNatAtiv=S
 */
export function requiresMudCategAtiv(indCateg, indNatAtiv) {
  return indCateg === 'S' || indNatAtiv === 'S';
}

/**
 * Verifica se tpContr requer indContr=S (contrato já no eSocial)
 * XSD: indContr=S obrigatório para tpContr 1,2,3,4 (vínculos formalizados)
 */
export function requiresIndContrSim(tpContr) {
  return ['1', '2', '3', '4'].includes(tpContr);
}

/**
 * Verifica se tpContr requer indContr=N (contrato NÃO no eSocial)
 * XSD: indContr=N obrigatório para tpContr 8 (responsabilidade indireta)
 */
export function requiresIndContrNao(tpContr) {
  return tpContr === '8';
}

/**
 * Retorna descrição curta do tpContr
 */
export function getTpContrShort(tpContr) {
  return TP_CONTR_SHORT[tpContr] || tpContr;
}

/**
 * Retorna campos obrigatórios baseado no tpContr
 * Útil para validações dinâmicas
 */
export function getRequiredFieldsByTpContr(tpContr, indContr, indCateg, indNatAtiv, indReperc) {
  const fields = {
    ideResp: requiresIdeResp(tpContr),
    unicContr: requiresUnicContr(tpContr),
    dtAdmOrig: requiresDtAdmOrig(tpContr),
    infoCompl: requiresInfoCompl(indContr),
    matricula: requiresMatricula(tpContr, indContr),
    infoVinc: requiresInfoVinc(tpContr),
    mudCategAtiv: requiresMudCategAtiv(indCateg, indNatAtiv),
    idePeriodo: requiresIdePeriodo(indReperc)
  };
  return fields;
}

export default {
  TP_CONTR_OPTIONS,
  TP_CONTR_SHORT,
  IND_CONTR_OPTIONS,
  SIM_NAO_OPTIONS,
  COD_CATEG_OPTIONS,
  NAT_ATIVIDADE_OPTIONS,
  TP_REG_TRAB_OPTIONS,
  TP_REG_PREV_OPTIONS,
  TMP_PARC_OPTIONS,
  TP_CONTR_DURACAO_OPTIONS,
  MTV_DESLIG_OPTIONS,
  MTV_DESLIG_TSV_OPTIONS,
  PENS_ALIM_OPTIONS,
  UND_SAL_FIXO_OPTIONS,
  CBO_OPTIONS,
  IND_REPERC_OPTIONS,
  GRAU_EXP_OPTIONS,
  UF_OPTIONS,
  TP_INSC_OPTIONS,
  getOptionLabel,
  requiresMatricula,
  requiresIdeResp,
  requiresUnicContr,
  requiresInfoCompl,
  requiresIdePeriodo,
  requiresDtAdmOrig,
  requiresInfoVinc,
  requiresMudCategAtiv,
  requiresIndContrSim,
  requiresIndContrNao,
  getTpContrShort,
  getRequiredFieldsByTpContr,
  isIntermitente,
  isTSVE
};
