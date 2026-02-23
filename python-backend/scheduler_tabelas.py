"""
Scheduler automático para atualização de tabelas do eSocial
Verifica mensalmente se houve atualização nas tabelas oficiais (ex: Tabela 50 - CBO)
Baixa automaticamente e atualiza os arquivos usados pelo frontend e backend
"""

# CONTROLE DO SCHEDULER - Altere para False para pausar
SCHEDULER_TABELAS_ENABLED = True

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import logging
from logging.handlers import RotatingFileHandler
import json
import os
import re
import shutil

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logger = logging.getLogger('TabelasScheduler')
logger.setLevel(logging.INFO)

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

file_handler = RotatingFileHandler(
    'tabelas_scheduler.log',
    mode='a',
    maxBytes=100 * 1024,   # 100 KB
    backupCount=2,
    encoding='utf-8'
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

# Diretório base = onde este arquivo está (python-backend/)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DATA_DIR = os.path.join(BASE_DIR, '..', 'frontend', 'src', 'data')

# Arquivo de resumo (histórico de execuções)
RESUMO_PATH = os.path.join(BASE_DIR, 'tabelas_scheduler_resumo.json')

# Intervalo padrão: 30 dias (em minutos)
SCHEDULER_INTERVAL_DAYS = int(os.getenv('TABELAS_INTERVAL_DAYS', '30'))

# Configuração das tabelas monitoradas
TABELAS_CONFIG = {
    'TABELA50': {
        'codigo': 'TABELA50|9',
        'nome': 'CBO - Classificação Brasileira de Ocupações',
        'csv_local': os.path.join(BASE_DIR, 'TABELA50_CBO.csv'),
        'json_backend': os.path.join(BASE_DIR, 'cbo_esocial.json'),
        'json_frontend': os.path.join(FRONTEND_DATA_DIR, 'cbo_esocial.json'),
        'parser': '_parse_tabela50',
    },
    # Adicione outras tabelas aqui no futuro, ex:
    # 'TABELA24': {
    #     'codigo': 'TABELA24|versao',
    #     'nome': 'Natureza Jurídica',
    #     ...
    # },
}

# ---------------------------------------------------------------------------
# Scheduler global
# ---------------------------------------------------------------------------
scheduler = None

# ---------------------------------------------------------------------------
# Funções de download e parse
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
        logger.error("❌ Token __RequestVerificationToken não encontrado na página")
        return None, None

    token = match.group(1)
    logger.info("✅ Sessão eSocial criada, token obtido")
    return s, token


def _download_tabela(session, token, codigo_tabela: str) -> bytes | None:
    """Baixa o conteúdo CSV de uma tabela do eSocial."""
    data = {
        '__RequestVerificationToken': token,
        'CodigoTabela': codigo_tabela,
        'hfCurrentPageIndex': '1',
        'hfPreviousPageIndex': '1',
    }
    try:
        r = session.post(ESOCIAL_DOWNLOAD_URL, data=data, timeout=60)
        if r.status_code == 200 and len(r.content) > 100:
            logger.info(f"✅ Tabela {codigo_tabela} baixada: {len(r.content)} bytes")
            return r.content
        else:
            logger.warning(
                f"⚠️  Resposta inesperada para {codigo_tabela}: "
                f"status={r.status_code}, len={len(r.content)}"
            )
            return None
    except Exception as e:
        logger.error(f"❌ Erro ao baixar tabela {codigo_tabela}: {e}")
        return None


def _parse_tabela50(csv_bytes: bytes) -> list[dict]:
    """
    Converte CSV pipe-delimited da Tabela 50 em lista de dicts.
    Formato CSV: Codigo|Descricao|DtInicio|DtFim
    Retorna apenas registros ativos (DtFim vazio).
    """
    text = csv_bytes.decode('utf-8-sig', errors='replace')
    lines = text.strip().split('\n')

    if len(lines) < 2:
        logger.warning("⚠️  CSV da Tabela 50 tem menos de 2 linhas")
        return []

    entries = []
    total = 0
    encerrados = 0

    for line in lines[1:]:  # pula header
        parts = line.strip().split('|')
        if len(parts) < 3:
            continue
        total += 1
        codigo = parts[0].strip()
        descricao = parts[1].strip()
        dt_fim = parts[3].strip() if len(parts) > 3 else ''

        if dt_fim:
            encerrados += 1
            continue  # pula encerrados

        entries.append({'code': codigo, 'title': descricao})

    # Ordenar por código
    entries.sort(key=lambda x: x['code'])

    logger.info(
        f"📊 Tabela 50: {total} registros totais, "
        f"{len(entries)} ativos, {encerrados} encerrados"
    )
    return entries


# ---------------------------------------------------------------------------
# Comparação e atualização
# ---------------------------------------------------------------------------

def _load_existing_json(path: str) -> list[dict]:
    """Carrega JSON existente ou retorna lista vazia."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []


def _compare_cbo_data(old_data: list[dict], new_data: list[dict]) -> dict:
    """
    Compara dados antigos e novos da tabela CBO.
    Retorna relatório de diferenças.
    """
    old_codes = {item['code']: item['title'] for item in old_data}
    new_codes = {item['code']: item['title'] for item in new_data}

    old_set = set(old_codes.keys())
    new_set = set(new_codes.keys())

    novos = new_set - old_set
    removidos = old_set - new_set
    
    # Verificar títulos alterados
    alterados = []
    for code in old_set & new_set:
        if old_codes[code] != new_codes[code]:
            alterados.append({
                'code': code,
                'titulo_antigo': old_codes[code],
                'titulo_novo': new_codes[code],
            })

    return {
        'novos': sorted(list(novos)),
        'removidos': sorted(list(removidos)),
        'alterados': alterados,
        'total_antigo': len(old_data),
        'total_novo': len(new_data),
        'houve_mudanca': bool(novos or removidos or alterados),
    }


def _save_json(data: list[dict], path: str):
    """Salva dados como JSON com encoding UTF-8."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.info(f"💾 JSON salvo: {path} ({len(data)} registros)")


def _save_csv_backup(csv_bytes: bytes, path: str):
    """Salva backup do CSV original."""
    with open(path, 'wb') as f:
        f.write(csv_bytes)
    logger.info(f"💾 CSV salvo: {path}")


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

    historico.insert(0, resultado)
    historico = historico[:50]  # Manter últimas 50

    with open(RESUMO_PATH, 'w', encoding='utf-8') as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Job principal
# ---------------------------------------------------------------------------

def verificar_atualizar_tabelas():
    """
    Job principal: verifica e atualiza todas as tabelas configuradas.
    Chamado pelo scheduler mensalmente.
    """
    logger.info("=" * 60)
    logger.info("🔄 Verificação mensal de tabelas eSocial iniciada")
    logger.info("=" * 60)

    inicio = datetime.now()
    resultado = {
        'data_execucao': inicio.strftime('%d/%m/%Y %H:%M:%S'),
        'tabelas': {},
        'status': 'sucesso',
    }

    # Criar sessão eSocial (uma única para todas as tabelas)
    session, token = _get_esocial_session()
    if not session:
        resultado['status'] = 'erro'
        resultado['erro'] = 'Não foi possível criar sessão com portal eSocial'
        _salvar_resumo(resultado)
        logger.error("❌ Verificação abortada: sem sessão eSocial")
        return resultado

    for tabela_id, config in TABELAS_CONFIG.items():
        logger.info(f"\n📋 Processando {tabela_id}: {config['nome']}")

        tab_resultado = {
            'nome': config['nome'],
            'status': 'sucesso',
            'houve_mudanca': False,
        }

        try:
            # 1. Baixar CSV
            csv_bytes = _download_tabela(session, token, config['codigo'])
            if not csv_bytes:
                tab_resultado['status'] = 'erro_download'
                resultado['tabelas'][tabela_id] = tab_resultado
                continue

            # 2. Parsear dados
            parser_name = config['parser']
            parser_func = globals().get(parser_name)
            if not parser_func:
                tab_resultado['status'] = 'erro_parser'
                resultado['tabelas'][tabela_id] = tab_resultado
                continue

            new_data = parser_func(csv_bytes)
            if not new_data:
                tab_resultado['status'] = 'erro_parse'
                resultado['tabelas'][tabela_id] = tab_resultado
                continue

            # 3. Comparar com dados existentes
            old_data = _load_existing_json(config['json_backend'])
            diff = _compare_cbo_data(old_data, new_data)
            tab_resultado['comparacao'] = diff

            if diff['houve_mudanca']:
                tab_resultado['houve_mudanca'] = True

                # Log detalhado das mudanças
                if diff['novos']:
                    logger.info(f"  🆕 Novos CBOs: {len(diff['novos'])}")
                    for code in diff['novos'][:10]:
                        title = next((x['title'] for x in new_data if x['code'] == code), '?')
                        logger.info(f"     + {code} - {title}")
                    if len(diff['novos']) > 10:
                        logger.info(f"     ... e mais {len(diff['novos']) - 10}")

                if diff['removidos']:
                    logger.info(f"  🗑️  CBOs encerrados: {len(diff['removidos'])}")
                    for code in diff['removidos'][:10]:
                        title = next((x['title'] for x in old_data if x['code'] == code), '?')
                        logger.info(f"     - {code} - {title}")
                    if len(diff['removidos']) > 10:
                        logger.info(f"     ... e mais {len(diff['removidos']) - 10}")

                if diff['alterados']:
                    logger.info(f"  ✏️  CBOs alterados: {len(diff['alterados'])}")
                    for alt in diff['alterados'][:5]:
                        logger.info(
                            f"     ~ {alt['code']}: "
                            f"'{alt['titulo_antigo']}' → '{alt['titulo_novo']}'"
                        )

                # 4. Atualizar arquivos
                _save_csv_backup(csv_bytes, config['csv_local'])
                _save_json(new_data, config['json_backend'])

                # Copiar para frontend
                if os.path.exists(os.path.dirname(config['json_frontend'])):
                    _save_json(new_data, config['json_frontend'])
                    logger.info("✅ Frontend atualizado com novos dados")
                else:
                    logger.warning(
                        f"⚠️  Diretório frontend não encontrado: "
                        f"{os.path.dirname(config['json_frontend'])}"
                    )

                logger.info(
                    f"✅ {tabela_id} atualizada: "
                    f"{diff['total_antigo']} → {diff['total_novo']} registros "
                    f"(+{len(diff['novos'])} novos, "
                    f"-{len(diff['removidos'])} removidos, "
                    f"~{len(diff['alterados'])} alterados)"
                )
            else:
                logger.info(f"✅ {tabela_id} sem alterações (mantendo {len(new_data)} registros)")

        except Exception as e:
            tab_resultado['status'] = 'erro'
            tab_resultado['erro'] = str(e)
            logger.error(f"❌ Erro ao processar {tabela_id}: {e}")

        resultado['tabelas'][tabela_id] = tab_resultado

    # Finalizar
    duracao = (datetime.now() - inicio).total_seconds()
    resultado['duracao_segundos'] = round(duracao, 1)
    _salvar_resumo(resultado)

    logger.info(f"\n✅ Verificação concluída em {duracao:.1f}s")
    return resultado


# ---------------------------------------------------------------------------
# Funções de controle do Scheduler (mesmo padrão dos outros)
# ---------------------------------------------------------------------------

def job_wrapper():
    """Wrapper para executar verificação."""
    try:
        verificar_atualizar_tabelas()
    except Exception as e:
        logger.error(f"❌ Erro no scheduler de tabelas: {e}")


def iniciar_scheduler_tabelas():
    """Inicia o scheduler mensal de tabelas."""
    global scheduler

    if not SCHEDULER_TABELAS_ENABLED:
        logger.warning("⚠️  Scheduler de Tabelas DESABILITADO (SCHEDULER_TABELAS_ENABLED = False)")
        return

    if scheduler is not None and scheduler.running:
        logger.warning("⚠️  Scheduler de Tabelas já está rodando")
        return

    scheduler = BackgroundScheduler()

    # Agendar verificação mensal (a cada N dias)
    scheduler.add_job(
        job_wrapper,
        'interval',
        days=SCHEDULER_INTERVAL_DAYS,
        id='verificar_tabelas_esocial',
        name=f'Verificar tabelas eSocial (a cada {SCHEDULER_INTERVAL_DAYS} dias)',
        replace_existing=True,
    )

    scheduler.start()
    logger.info(
        f"🚀 Scheduler de Tabelas iniciado! "
        f"Verificando a cada {SCHEDULER_INTERVAL_DAYS} dias"
    )

    # Executar primeira verificação imediatamente
    logger.info("🔄 Executando primeira verificação ao iniciar...")
    job_wrapper()


def parar_scheduler_tabelas():
    """Para o scheduler de tabelas."""
    global scheduler

    if scheduler is not None and scheduler.running:
        scheduler.shutdown()
        logger.info("🛑 Scheduler de Tabelas parado")
    else:
        logger.warning("⚠️  Scheduler de Tabelas não estava rodando")


def status_scheduler_tabelas():
    """Retorna status atual do scheduler de tabelas."""
    global scheduler

    if scheduler is None:
        return {
            'rodando': False,
            'mensagem': 'Scheduler de tabelas não iniciado',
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


def obter_logs_tabelas():
    """Retorna histórico de execuções do scheduler."""
    if not os.path.exists(RESUMO_PATH):
        return []
    try:
        with open(RESUMO_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []


def forcar_atualizacao():
    """
    Força uma verificação/atualização imediata (uso manual via API).
    Retorna o resultado da verificação.
    """
    logger.info("🔄 Atualização forçada solicitada via API")
    return verificar_atualizar_tabelas()
