"""
Scheduler automático para atualização das tabelas FPAS e CNAE do eSocial.
Verifica mensalmente se houve alteração, inclusão ou data-fim nas tabelas:
  - Tabela 4  (FPAS / Terceiros – códigos e alíquotas)
  - Tabela 24 (Compatibilidade FPAS × Classificação Tributária)
  - Tabela 51 (Códigos de Terceiro)
  - Tabela 56 (CNAE)
Baixa automaticamente e atualiza o banco SQLite (tabelas cnae e fpas).
"""

# CONTROLE DO SCHEDULER — altere para False para pausar
# PAUSADO em 09/03/2026: Scheduler zerava colunas (cod_terc, op_simples, mei, tipo).
# Necessita revisão antes de reativar.
SCHEDULER_FPAS_CNAE_ENABLED = False

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, date
import logging
from logging.handlers import RotatingFileHandler
import json
import os
import re

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logger = logging.getLogger('FpasCnaeScheduler')
logger.setLevel(logging.INFO)

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

file_handler = RotatingFileHandler(
    'fpas_cnae_scheduler.log',
    mode='a',
    maxBytes=200 * 1024,  # 200 KB
    backupCount=3,
    encoding='utf-8',
)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

if not logger.handlers:
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

# ---------------------------------------------------------------------------
# Constantes / Caminhos
# ---------------------------------------------------------------------------
ESOCIAL_ADM_URL = 'https://frontend.esocial.gov.br/adm/'
ESOCIAL_DOWNLOAD_URL = 'https://frontend.esocial.gov.br/adm/Home/BaixarConteudoTabela'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESUMO_PATH = os.path.join(BASE_DIR, 'fpas_cnae_scheduler_resumo.json')

# Intervalo padrão: 30 dias
SCHEDULER_INTERVAL_DAYS = int(os.getenv('FPAS_CNAE_INTERVAL_DAYS', '30'))

# Configuração das 4 tabelas monitoradas
TABELAS_CONFIG = {
    'TABELA4': {
        'codigo': 'TABELA4|1',
        'nome': 'Código e Alíquotas FPAS/Terceiros',
    },
    'TABELA24': {
        'codigo': 'TABELA24|3',
        'nome': 'Compatibilidade FPAS x Classificação Tributária',
    },
    'TABELA51': {
        'codigo': 'TABELA51|1',
        'nome': 'Códigos de Terceiro',
    },
    'TABELA56': {
        'codigo': 'TABELA56|1',
        'nome': 'CNAE - Classificação Nacional de Atividades Econômicas',
    },
}

# ---------------------------------------------------------------------------
# Scheduler global
# ---------------------------------------------------------------------------
scheduler = None

# ---------------------------------------------------------------------------
# Utilidades de data
# ---------------------------------------------------------------------------

def _parse_date(dtstr: str) -> date | None:
    """Converte strings como '01012014' ou '2014-01-01' em date."""
    if not dtstr or not dtstr.strip():
        return None
    s = dtstr.strip()
    # Formato ddmmaaaa
    if len(s) == 8 and s.isdigit():
        try:
            return date(int(s[4:8]), int(s[2:4]), int(s[0:2]))
        except ValueError:
            return None
    # Formato aaaa-mm-dd
    if len(s) == 10 and '-' in s:
        try:
            return date.fromisoformat(s)
        except ValueError:
            return None
    return None


def _date_to_str(d: date | None) -> str | None:
    """Converte date para string ISO (yyyy-mm-dd) ou None."""
    return d.isoformat() if d else None


# ---------------------------------------------------------------------------
# Download do eSocial
# ---------------------------------------------------------------------------

def _get_esocial_session():
    """Cria sessão HTTP com token anti-forgery do portal eSocial."""
    s = requests.Session()
    s.verify = False
    s.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})

    try:
        r = s.get(ESOCIAL_ADM_URL, timeout=15)
        r.raise_for_status()
    except Exception as e:
        logger.error(f"❌ Erro ao acessar portal eSocial: {e}")
        return None, None

    match = re.search(
        r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', r.text
    )
    if not match:
        logger.error("❌ Token __RequestVerificationToken não encontrado")
        return None, None

    token = match.group(1)
    logger.info("✅ Sessão eSocial criada, token obtido")
    return s, token


def _download_tabela(session, token, codigo_tabela: str) -> bytes | None:
    """Baixa CSV pipe-delimited de uma tabela do eSocial."""
    data = {
        '__RequestVerificationToken': token,
        'CodigoTabela': codigo_tabela,
        'hfCurrentPageIndex': '1',
        'hfPreviousPageIndex': '1',
    }
    try:
        r = session.post(ESOCIAL_DOWNLOAD_URL, data=data, timeout=60)
        if r.status_code == 200 and len(r.content) > 50:
            logger.info(f"✅ {codigo_tabela} baixada: {len(r.content)} bytes")
            return r.content
        else:
            logger.warning(
                f"⚠️  Resposta inesperada para {codigo_tabela}: "
                f"status={r.status_code}, len={len(r.content)}"
            )
            return None
    except Exception as e:
        logger.error(f"❌ Erro ao baixar {codigo_tabela}: {e}")
        return None


# ---------------------------------------------------------------------------
# Parsers por tabela
# ---------------------------------------------------------------------------

def _parse_tabela4(csv_bytes: bytes) -> list[dict]:
    """
    TABELA 4 – FPAS/Terceiros.
    Formato CSV: CODFPAS|INDCOOP|DtInicio|DtFim|CLASSTRIB|CODTERC|ALIQTERC
    Ex: 507|0;Nulo|01012014|||0001|2,5
    Retorna lista de dicts com campos normalizados.
    """
    text = csv_bytes.decode('utf-8-sig', errors='replace')
    lines = text.strip().split('\n')
    if len(lines) < 2:
        return []

    entries = []
    for line in lines[1:]:
        parts = line.strip().split('|')
        if len(parts) < 7:
            continue
        codfpas = parts[0].strip()
        indcoop = parts[1].strip()    # ex: "0;Nulo"
        dt_inicio = _parse_date(parts[2].strip())
        dt_fim = _parse_date(parts[3].strip())
        classtrib = parts[4].strip()  # ex: "01;02;03"
        codterc = parts[5].strip()    # ex: "0001"
        aliqterc_str = parts[6].strip().replace(',', '.')
        try:
            aliqterc = float(aliqterc_str) if aliqterc_str else 0.0
        except ValueError:
            aliqterc = 0.0

        entries.append({
            'codfpas': codfpas,
            'indcoop': indcoop,
            'dtinicio': dt_inicio,
            'dtfim': dt_fim,
            'classtrib': classtrib,
            'codterc': codterc,
            'aliqterc': aliqterc,
        })

    logger.info(f"📊 Tabela 4: {len(entries)} registros parseados")
    return entries


def _parse_tabela24(csv_bytes: bytes) -> list[dict]:
    """
    TABELA 24 – Compatibilidade FPAS × Classificação Tributária.
    Formato CSV: CODIGO|LCLASSTRIB|DTINICIO|DTFIM
    Ex: 507|01;02;03;...;99|01012014|
    """
    text = csv_bytes.decode('utf-8-sig', errors='replace')
    lines = text.strip().split('\n')
    if len(lines) < 2:
        return []

    entries = []
    for line in lines[1:]:
        parts = line.strip().split('|')
        if len(parts) < 3:
            continue
        codigo = parts[0].strip()
        classtrib_list = parts[1].strip()  # semicolon-separated
        dt_inicio = _parse_date(parts[2].strip())
        dt_fim = _parse_date(parts[3].strip()) if len(parts) > 3 else None

        entries.append({
            'codigo': codigo,
            'classtrib_list': classtrib_list,
            'dtinicio': dt_inicio,
            'dtfim': dt_fim,
        })

    logger.info(f"📊 Tabela 24: {len(entries)} registros parseados")
    return entries


def _parse_tabela51(csv_bytes: bytes) -> list[dict]:
    """
    TABELA 51 – Códigos de Terceiro.
    Formato CSV: CODIGO|DESCRICAO|DTINICIO|DTFIM|OBRIGA
    Ex: 0001|Salário Educação|01012014||S
    """
    text = csv_bytes.decode('utf-8-sig', errors='replace')
    lines = text.strip().split('\n')
    if len(lines) < 2:
        return []

    entries = []
    for line in lines[1:]:
        parts = line.strip().split('|')
        if len(parts) < 4:
            continue
        codigo = parts[0].strip()
        descricao = parts[1].strip()
        dt_inicio = _parse_date(parts[2].strip())
        dt_fim = _parse_date(parts[3].strip()) if len(parts) > 3 else None
        obriga = parts[4].strip() if len(parts) > 4 else ''

        entries.append({
            'codigo': codigo,
            'descricao': descricao,
            'dtinicio': dt_inicio,
            'dtfim': dt_fim,
            'obriga': obriga,
        })

    logger.info(f"📊 Tabela 51: {len(entries)} registros parseados")
    return entries


def _parse_tabela56(csv_bytes: bytes) -> list[dict]:
    """
    TABELA 56 – CNAE.
    Formato CSV: CodCNAE|Descricao|DtInicio|DtFim|Aliquota
    Ex: 0111301|Cultivo de arroz|01012013||3
    """
    text = csv_bytes.decode('utf-8-sig', errors='replace')
    lines = text.strip().split('\n')
    if len(lines) < 2:
        return []

    entries = []
    for line in lines[1:]:
        parts = line.strip().split('|')
        if len(parts) < 4:
            continue
        codcnae = parts[0].strip()
        descricao = parts[1].strip()
        dt_inicio = _parse_date(parts[2].strip())
        dt_fim = _parse_date(parts[3].strip()) if len(parts) > 3 else None
        aliquota_str = parts[4].strip().replace(',', '.') if len(parts) > 4 else '0'
        try:
            aliquota = float(aliquota_str) if aliquota_str else 0.0
        except ValueError:
            aliquota = 0.0

        entries.append({
            'codcnae': codcnae,
            'descricao': descricao,
            'dtinicio': dt_inicio,
            'dtfim': dt_fim,
            'aliquota': aliquota,  # RAT
        })

    logger.info(f"📊 Tabela 56: {len(entries)} registros parseados")
    return entries


# ---------------------------------------------------------------------------
# Comparação e detecção de mudanças
# ---------------------------------------------------------------------------

def _compare_cnae(db_records: list, esocial_data: list[dict]) -> dict:
    """
    Compara registros CNAE do banco com dados da Tabela 56 do eSocial.
    Detecta:
      - CNAEs novos (existem no eSocial mas não no BD)
      - CNAEs com data-fim adicionada
      - CNAEs com alíquota (RAT) alterada
      - CNAEs com descrição alterada
    """
    # Indexar BD por codcnae (pode haver múltiplos por codcnae com codfpas diferente)
    db_by_code = {}
    for rec in db_records:
        code = rec.codcnae
        if code not in db_by_code:
            db_by_code[code] = []
        db_by_code[code].append(rec)

    # Indexar eSocial por codcnae
    es_by_code = {e['codcnae']: e for e in esocial_data}

    novos = []         # CNAEs no eSocial que não existem no BD
    encerrados = []    # CNAEs que ganharam data-fim no eSocial
    rat_alterados = [] # CNAEs com RAT diferente
    desc_alterados = [] # CNAEs com descrição diferente

    # Detectar novos e alterações
    for codcnae, es_entry in es_by_code.items():
        if codcnae not in db_by_code:
            novos.append(es_entry)
            continue

        db_entries = db_by_code[codcnae]
        db_first = db_entries[0]  # Pegar o primeiro para comparação

        # Verificar se RAT (aliquota) mudou
        db_rat = float(db_first.rat) if db_first.rat else 0.0
        es_rat = es_entry['aliquota']
        if abs(db_rat - es_rat) > 0.001:
            rat_alterados.append({
                'codcnae': codcnae,
                'rat_antigo': db_rat,
                'rat_novo': es_rat,
                'descricao': es_entry['descricao'],
            })

        # Verificar se descrição mudou
        db_desc = (db_first.descr_ativ or '').strip()
        es_desc = es_entry['descricao'].strip()
        if db_desc.lower() != es_desc.lower():
            desc_alterados.append({
                'codcnae': codcnae,
                'desc_antiga': db_desc,
                'desc_nova': es_desc,
            })

        # Verificar se ganhou data-fim
        es_dtfim = es_entry['dtfim']
        if es_dtfim:
            # Verificar se algum registro do BD ainda está ativo (sem dtfim)
            ativos_bd = [r for r in db_entries if not r.dtfim]
            if ativos_bd:
                encerrados.append({
                    'codcnae': codcnae,
                    'descricao': es_entry['descricao'],
                    'dtfim': _date_to_str(es_dtfim),
                })

    return {
        'novos': novos,
        'encerrados': encerrados,
        'rat_alterados': rat_alterados,
        'desc_alterados': desc_alterados,
        'total_bd': len(db_by_code),
        'total_esocial': len(es_by_code),
        'houve_mudanca': bool(novos or encerrados or rat_alterados or desc_alterados),
    }


def _compare_fpas(db_records: list, tab4_data: list[dict]) -> dict:
    """
    Compara registros FPAS do banco com dados da Tabela 4 do eSocial.
    Detecta:
      - Novos FPAS/CODTERC
      - Data-fim adicionada
      - Alíquota de terceiros alterada
    """
    # Indexar BD por (codfpas, cod_terc) — chave composta
    db_by_key = {}
    for rec in db_records:
        key = (rec.codfpas, rec.cod_terc or '')
        if key not in db_by_key:
            db_by_key[key] = []
        db_by_key[key].append(rec)

    # Indexar eSocial por (codfpas, codterc)
    # Excluir CODTERC=0000 — são linhas estruturais da Tabela 4 que sempre
    # possuem ALIQTERC=0 e não representam contribuição real.
    es_by_key = {}
    for e in tab4_data:
        if e['codterc'] == '0000':
            continue  # Pular linhas-mãe sem alíquota
        key = (e['codfpas'], e['codterc'])
        if key not in es_by_key:
            es_by_key[key] = e
        # Se tem múltiplos, fica com o mais recente (sem dtfim)
        elif not e['dtfim']:
            es_by_key[key] = e

    novos = []
    encerrados = []
    aliq_alterados = []

    for key, es_entry in es_by_key.items():
        codfpas, codterc = key

        if key not in db_by_key:
            novos.append(es_entry)
            continue

        db_entries = db_by_key[key]
        db_first = db_entries[0]

        # Verificar alíquota de terceiros
        db_perc = float(db_first.percentual) if db_first.percentual else 0.0
        es_aliq = es_entry['aliqterc']
        if abs(db_perc - es_aliq) > 0.001:
            aliq_alterados.append({
                'codfpas': codfpas,
                'codterc': codterc,
                'aliq_antiga': db_perc,
                'aliq_nova': es_aliq,
            })

        # Verificar data-fim
        es_dtfim = es_entry['dtfim']
        if es_dtfim:
            ativos_bd = [r for r in db_entries if not r.dtfim]
            if ativos_bd:
                encerrados.append({
                    'codfpas': codfpas,
                    'codterc': codterc,
                    'dtfim': _date_to_str(es_dtfim),
                })

    return {
        'novos': novos,
        'encerrados': encerrados,
        'aliq_alterados': aliq_alterados,
        'total_bd': len(db_by_key),
        'total_esocial': len(es_by_key),
        'houve_mudanca': bool(novos or encerrados or aliq_alterados),
    }


# ---------------------------------------------------------------------------
# Aplicar atualizações no banco de dados
# ---------------------------------------------------------------------------

def _aplicar_atualizacoes_cnae(db, cnae_diff: dict, tab56_data: list[dict]):
    """Aplica alterações detectadas na tabela CNAE do banco SQLite."""
    from models import Cnae

    alteracoes = 0

    # 1. Novos CNAEs
    for entry in cnae_diff['novos']:
        # Gerar cnae_org no formato 0000-0/00 a partir do código de 7 dígitos
        code = entry['codcnae']
        cnae_org = ''
        if len(code) == 7:
            cnae_org = f"{code[:4]}-{code[4]}/{code[5:7]}"

        novo = Cnae(
            codcnae=code,
            cnae_org=cnae_org,
            codfpas='000',  # Será atualizado por cruzamento posterior
            rat=entry['aliquota'],
            descr_ativ=entry['descricao'],
            cod_terc='0000',  # Será atualizado por cruzamento posterior
            op_simples='',
            mei='',
            tipo='',
            dtinicio=entry['dtinicio'],
            dtfim=entry['dtfim'],
        )
        db.add(novo)
        alteracoes += 1
        logger.info(f"  🆕 CNAE novo: {code} - {entry['descricao']}")

    # 2. CNAEs encerrados (adicionar data-fim)
    for entry in cnae_diff['encerrados']:
        registros = db.query(Cnae).filter(
            Cnae.codcnae == entry['codcnae'],
            Cnae.dtfim.is_(None),
        ).all()
        for reg in registros:
            reg.dtfim = _parse_date(entry['dtfim']) if isinstance(entry['dtfim'], str) else entry['dtfim']
            alteracoes += 1
        if registros:
            logger.info(f"  📅 CNAE encerrado: {entry['codcnae']} - dtfim={entry['dtfim']}")

    # 3. RAT alterado
    for entry in cnae_diff['rat_alterados']:
        registros = db.query(Cnae).filter(
            Cnae.codcnae == entry['codcnae'],
        ).all()
        for reg in registros:
            reg.rat = entry['rat_novo']
            alteracoes += 1
        if registros:
            logger.info(
                f"  📊 CNAE RAT alterado: {entry['codcnae']} "
                f"({entry['rat_antigo']}% → {entry['rat_novo']}%)"
            )

    # 4. Descrição alterada
    for entry in cnae_diff['desc_alterados']:
        registros = db.query(Cnae).filter(
            Cnae.codcnae == entry['codcnae'],
        ).all()
        for reg in registros:
            reg.descr_ativ = entry['desc_nova']
            alteracoes += 1
        if registros:
            logger.info(
                f"  ✏️  CNAE desc alterada: {entry['codcnae']} "
                f"'{entry['desc_antiga'][:30]}...' → '{entry['desc_nova'][:30]}...'"
            )

    if alteracoes > 0:
        db.commit()
        logger.info(f"💾 {alteracoes} alterações CNAE aplicadas no banco")
    else:
        logger.info("✅ Nenhuma alteração CNAE necessária")

    return alteracoes


def _buscar_referencia_fpas(db, codfpas: str):
    """Busca tipo_contribuicao e cod_receita de um registro FPAS existente com o mesmo codfpas."""
    from models import Fpas
    ref = db.query(Fpas).filter(
        Fpas.codfpas == codfpas,
        Fpas.tipo_contribuicao != '',
        Fpas.tipo_contribuicao.isnot(None),
    ).first()
    if ref:
        return ref.tipo_contribuicao or '', ref.cod_receita or ''
    return '', ''


def _reparar_fpas_vazios(db) -> int:
    """Repara registros FPAS existentes com tipo_contribuicao/cod_receita vazios,
    herdando de outros registros com o mesmo codfpas.
    Também remove registros cod_terc=0000 (linhas estruturais sem alíquota)."""
    from models import Fpas

    reparos = 0

    # 0. Remover registros cod_terc=0000 — linhas estruturais da Tabela 4
    # que sempre possuem ALIQTERC=0 e não representam contribuição real.
    lixo_0000 = db.query(Fpas).filter(Fpas.cod_terc == '0000').all()
    if lixo_0000:
        logger.info(f"  🗑️ Removendo {len(lixo_0000)} registros FPAS cod_terc=0000 (linhas estruturais sem alíquota)")
        for reg in lixo_0000:
            logger.info(f"     ↳ Removido FPAS {reg.codfpas}/0000")
            db.delete(reg)
            reparos += 1
        db.commit()

    # 1. Reparar registros com tipo_contribuicao/cod_receita vazios
    registros_vazios = db.query(Fpas).filter(
        (Fpas.tipo_contribuicao == '') | (Fpas.tipo_contribuicao.is_(None))
    ).all()
    if registros_vazios:
        logger.info(f"  🔧 Reparando {len(registros_vazios)} registros FPAS sem tipo_contribuicao/cod_receita")
        for reg in registros_vazios:
            tipo, receita = _buscar_referencia_fpas(db, reg.codfpas)
            if tipo:
                reg.tipo_contribuicao = tipo
                reg.cod_receita = receita
                reparos += 1
                logger.info(f"     ↳ FPAS {reg.codfpas}/{reg.cod_terc}: tipo='{tipo}', receita='{receita}'")
        if reparos > 0:
            db.commit()
            logger.info(f"  ✅ Registros FPAS reparados")
    return reparos


def _aplicar_atualizacoes_fpas(db, fpas_diff: dict, tab4_data: list[dict]):
    """Aplica alterações detectadas na tabela FPAS do banco SQLite."""
    from models import Fpas

    alteracoes = 0

    # 1. Novos FPAS
    for entry in fpas_diff['novos']:
        # Herdar tipo_contribuicao e cod_receita de registros existentes com mesmo codfpas
        tipo_ref, receita_ref = _buscar_referencia_fpas(db, entry['codfpas'])

        novo = Fpas(
            codfpas=entry['codfpas'],
            tipo_contribuicao=tipo_ref,
            percentual=entry['aliqterc'],
            cod_receita=receita_ref,
            cod_terc=entry['codterc'],
            ini_per=None,
            fim_per=None,
            coop='S' if 'coop' in entry.get('indcoop', '').lower() else 'N',
            ccp='N',
            agro='N',
            dtinicio=entry['dtinicio'],
            dtfim=entry['dtfim'],
        )
        db.add(novo)
        alteracoes += 1
        logger.info(
            f"  🆕 FPAS novo: {entry['codfpas']}/{entry['codterc']} "
            f"- aliq={entry['aliqterc']}, tipo='{tipo_ref}', receita='{receita_ref}'"
        )

    # 2. FPAS encerrados
    for entry in fpas_diff['encerrados']:
        registros = db.query(Fpas).filter(
            Fpas.codfpas == entry['codfpas'],
            Fpas.cod_terc == entry['codterc'],
            Fpas.dtfim.is_(None),
        ).all()
        for reg in registros:
            dtfim_val = entry['dtfim']
            if isinstance(dtfim_val, str):
                dtfim_val = _parse_date(dtfim_val)
            reg.dtfim = dtfim_val
            alteracoes += 1
        if registros:
            logger.info(f"  📅 FPAS encerrado: {entry['codfpas']}/{entry['codterc']} - dtfim={entry['dtfim']}")

    # 3. Alíquota alterada
    for entry in fpas_diff['aliq_alterados']:
        registros = db.query(Fpas).filter(
            Fpas.codfpas == entry['codfpas'],
            Fpas.cod_terc == entry['codterc'],
        ).all()
        for reg in registros:
            reg.percentual = entry['aliq_nova']
            alteracoes += 1
        if registros:
            logger.info(
                f"  📊 FPAS alíquota alterada: {entry['codfpas']}/{entry['codterc']} "
                f"({entry['aliq_antiga']}% → {entry['aliq_nova']}%)"
            )

    if alteracoes > 0:
        db.commit()
        logger.info(f"💾 {alteracoes} alterações FPAS aplicadas no banco")
    else:
        logger.info("✅ Nenhuma alteração FPAS necessária")

    return alteracoes


# ---------------------------------------------------------------------------
# Registro de execuções (resumo)
# ---------------------------------------------------------------------------

def _salvar_resumo(resultado: dict):
    """Salva resultado da execução no histórico (últimas 50)."""
    historico = []
    if os.path.exists(RESUMO_PATH):
        try:
            with open(RESUMO_PATH, 'r', encoding='utf-8') as f:
                historico = json.load(f)
        except Exception:
            historico = []

    # Converter datas para serialização JSON
    def _serializar(obj):
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        return obj

    resultado_serial = json.loads(json.dumps(resultado, default=_serializar))

    historico.insert(0, resultado_serial)
    historico = historico[:50]

    with open(RESUMO_PATH, 'w', encoding='utf-8') as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Job principal
# ---------------------------------------------------------------------------

def verificar_atualizar_fpas_cnae():
    """
    Job principal: baixa Tabelas 4, 24, 51 e 56 do eSocial,
    compara com os dados do banco, e aplica atualizações se necessário.
    """
    logger.info("=" * 60)
    logger.info("🔄 Verificação FPAS/CNAE – Tabelas 4, 24, 51, 56")
    logger.info("=" * 60)

    inicio = datetime.now()
    resultado = {
        'data_execucao': inicio.strftime('%d/%m/%Y %H:%M:%S'),
        'tabelas_baixadas': {},
        'cnae': {'status': 'pendente'},
        'fpas': {'status': 'pendente'},
        'tabela24': {'status': 'pendente'},
        'tabela51': {'status': 'pendente'},
        'status': 'sucesso',
    }

    # 1. Criar sessão eSocial
    session, token = _get_esocial_session()
    if not session:
        resultado['status'] = 'erro'
        resultado['erro'] = 'Não foi possível criar sessão com portal eSocial'
        _salvar_resumo(resultado)
        logger.error("❌ Verificação abortada: sem sessão eSocial")
        return resultado

    # 2. Baixar todas as 4 tabelas
    csv_data = {}
    for tab_id, config in TABELAS_CONFIG.items():
        logger.info(f"📥 Baixando {tab_id}: {config['nome']}")
        csv_bytes = _download_tabela(session, token, config['codigo'])
        if csv_bytes:
            csv_data[tab_id] = csv_bytes
            resultado['tabelas_baixadas'][tab_id] = {
                'nome': config['nome'],
                'bytes': len(csv_bytes),
                'status': 'ok',
            }
        else:
            resultado['tabelas_baixadas'][tab_id] = {
                'nome': config['nome'],
                'status': 'erro_download',
            }
            logger.warning(f"⚠️  Falha ao baixar {tab_id}")

    # 3. Parsear dados
    tab4_parsed = _parse_tabela4(csv_data['TABELA4']) if 'TABELA4' in csv_data else []
    tab24_parsed = _parse_tabela24(csv_data['TABELA24']) if 'TABELA24' in csv_data else []
    tab51_parsed = _parse_tabela51(csv_data['TABELA51']) if 'TABELA51' in csv_data else []
    tab56_parsed = _parse_tabela56(csv_data['TABELA56']) if 'TABELA56' in csv_data else []

    # Guardar info das tabelas auxiliares no resultado
    resultado['tabela24'] = {
        'status': 'ok' if tab24_parsed else 'sem_dados',
        'total_registros': len(tab24_parsed),
    }
    resultado['tabela51'] = {
        'status': 'ok' if tab51_parsed else 'sem_dados',
        'total_registros': len(tab51_parsed),
    }

    # 4. Obter sessão do banco
    try:
        from database import SessionLocal
        db = SessionLocal()
    except Exception as e:
        resultado['status'] = 'erro'
        resultado['erro'] = f'Erro ao conectar banco: {e}'
        _salvar_resumo(resultado)
        logger.error(f"❌ Erro ao conectar banco: {e}")
        return resultado

    try:
        from models import Cnae, Fpas

        # ===== CNAE (Tabela 56) =====
        if tab56_parsed:
            logger.info("\n📋 Comparando CNAE (Tabela 56)...")
            db_cnae = db.query(Cnae).all()
            cnae_diff = _compare_cnae(db_cnae, tab56_parsed)

            resultado['cnae'] = {
                'status': 'ok',
                'total_bd': cnae_diff['total_bd'],
                'total_esocial': cnae_diff['total_esocial'],
                'houve_mudanca': cnae_diff['houve_mudanca'],
                'novos': len(cnae_diff['novos']),
                'encerrados': len(cnae_diff['encerrados']),
                'rat_alterados': len(cnae_diff['rat_alterados']),
                'desc_alterados': len(cnae_diff['desc_alterados']),
            }

            if cnae_diff['houve_mudanca']:
                logger.info(
                    f"  🔄 Mudanças CNAE: "
                    f"+{len(cnae_diff['novos'])} novos, "
                    f"📅{len(cnae_diff['encerrados'])} encerrados, "
                    f"📊{len(cnae_diff['rat_alterados'])} RAT alterados, "
                    f"✏️{len(cnae_diff['desc_alterados'])} desc alteradas"
                )
                total_cnae = _aplicar_atualizacoes_cnae(db, cnae_diff, tab56_parsed)
                resultado['cnae']['alteracoes_aplicadas'] = total_cnae
            else:
                logger.info("✅ CNAE sem alterações")
        else:
            resultado['cnae'] = {'status': 'sem_dados_esocial'}
            logger.warning("⚠️  Sem dados da Tabela 56 para comparar CNAE")

        # ===== FPAS (Tabela 4) =====
        if tab4_parsed:
            logger.info("\n📋 Comparando FPAS (Tabela 4)...")
            db_fpas = db.query(Fpas).all()
            fpas_diff = _compare_fpas(db_fpas, tab4_parsed)

            resultado['fpas'] = {
                'status': 'ok',
                'total_bd': fpas_diff['total_bd'],
                'total_esocial': fpas_diff['total_esocial'],
                'houve_mudanca': fpas_diff['houve_mudanca'],
                'novos': len(fpas_diff['novos']),
                'encerrados': len(fpas_diff['encerrados']),
                'aliq_alterados': len(fpas_diff['aliq_alterados']),
            }

            # Reparar registros FPAS com tipo_contribuicao/cod_receita vazios (independente de mudanças)
            total_reparos = _reparar_fpas_vazios(db)
            if total_reparos > 0:
                resultado['fpas']['reparos_aplicados'] = total_reparos

            if fpas_diff['houve_mudanca']:
                logger.info(
                    f"  🔄 Mudanças FPAS: "
                    f"+{len(fpas_diff['novos'])} novos, "
                    f"📅{len(fpas_diff['encerrados'])} encerrados, "
                    f"📊{len(fpas_diff['aliq_alterados'])} alíquotas alteradas"
                )
                total_fpas = _aplicar_atualizacoes_fpas(db, fpas_diff, tab4_parsed)
                resultado['fpas']['alteracoes_aplicadas'] = total_fpas
            else:
                logger.info("✅ FPAS sem alterações")
        else:
            resultado['fpas'] = {'status': 'sem_dados_esocial'}
            logger.warning("⚠️  Sem dados da Tabela 4 para comparar FPAS")

        # ===== Salvar backups CSV =====
        for tab_id, csv_bytes in csv_data.items():
            backup_path = os.path.join(BASE_DIR, f'{tab_id}_backup.csv')
            with open(backup_path, 'wb') as f:
                f.write(csv_bytes)
            logger.info(f"💾 Backup CSV salvo: {backup_path}")

    except Exception as e:
        resultado['status'] = 'erro'
        resultado['erro'] = str(e)
        logger.error(f"❌ Erro ao processar: {e}", exc_info=True)
        db.rollback()
    finally:
        db.close()

    # Finalizar
    duracao = (datetime.now() - inicio).total_seconds()
    resultado['duracao_segundos'] = round(duracao, 1)
    _salvar_resumo(resultado)

    logger.info(f"\n✅ Verificação FPAS/CNAE concluída em {duracao:.1f}s")
    return resultado


# ---------------------------------------------------------------------------
# Funções de controle do Scheduler
# ---------------------------------------------------------------------------

def job_wrapper():
    """Wrapper para executar verificação."""
    try:
        verificar_atualizar_fpas_cnae()
    except Exception as e:
        logger.error(f"❌ Erro no scheduler FPAS/CNAE: {e}")


def iniciar_scheduler_fpas_cnae():
    """Inicia o scheduler mensal de FPAS/CNAE."""
    global scheduler

    if not SCHEDULER_FPAS_CNAE_ENABLED:
        logger.warning("⚠️  Scheduler FPAS/CNAE DESABILITADO")
        return

    if scheduler is not None and scheduler.running:
        logger.warning("⚠️  Scheduler FPAS/CNAE já está rodando")
        return

    scheduler = BackgroundScheduler()

    scheduler.add_job(
        job_wrapper,
        'interval',
        days=SCHEDULER_INTERVAL_DAYS,
        id='verificar_fpas_cnae_esocial',
        name=f'Verificar FPAS/CNAE eSocial (a cada {SCHEDULER_INTERVAL_DAYS} dias)',
        replace_existing=True,
    )

    scheduler.start()
    logger.info(
        f"🚀 Scheduler FPAS/CNAE iniciado! "
        f"Verificando a cada {SCHEDULER_INTERVAL_DAYS} dias"
    )

    # Primeira verificação ao iniciar
    logger.info("🔄 Executando primeira verificação FPAS/CNAE ao iniciar...")
    job_wrapper()


def parar_scheduler_fpas_cnae():
    """Para o scheduler FPAS/CNAE."""
    global scheduler

    if scheduler is not None and scheduler.running:
        scheduler.shutdown()
        logger.info("🛑 Scheduler FPAS/CNAE parado")
    else:
        logger.warning("⚠️  Scheduler FPAS/CNAE não estava rodando")


def status_scheduler_fpas_cnae():
    """Retorna status atual do scheduler FPAS/CNAE."""
    global scheduler

    if scheduler is None:
        return {
            'rodando': False,
            'mensagem': 'Scheduler FPAS/CNAE não iniciado',
        }

    jobs = scheduler.get_jobs()
    if not jobs:
        return {
            'rodando': False,
            'mensagem': 'Nenhum job agendado',
        }

    job = jobs[0]
    return {
        'rodando': True,
        'nome': job.name,
        'proxima_execucao': (
            job.next_run_time.strftime('%d/%m/%Y %H:%M:%S')
            if job.next_run_time else 'N/A'
        ),
        'intervalo': f'{SCHEDULER_INTERVAL_DAYS} dias',
    }


def obter_logs_fpas_cnae():
    """Retorna histórico de execuções do scheduler FPAS/CNAE."""
    if not os.path.exists(RESUMO_PATH):
        return []
    try:
        with open(RESUMO_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []


def forcar_atualizacao_fpas_cnae():
    """
    Força uma verificação/atualização imediata (uso manual via API).
    Retorna o resultado completo.
    """
    logger.info("🔄 Atualização FPAS/CNAE forçada via API")
    return verificar_atualizar_fpas_cnae()
