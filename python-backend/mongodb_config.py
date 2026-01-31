"""
MongoDB Configuration - RealizandoPrev S-2501
Conexão com MongoDB para drafts S-2500 e cache SERPRO
"""

import os
import logging
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import MongoClient
from pymongo.database import Database

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURAÇÃO
# ============================================================================

def get_mongo_url() -> str:
    """Retorna URL do MongoDB"""
    return os.environ.get('MONGODB_URL', 'mongodb://localhost:27017')

def get_db_name() -> str:
    """Retorna nome do banco de dados"""
    return os.environ.get('DATABASE_NAME', 'esocial_system')

# ⚡ TIMEOUT CURTO para evitar travamentos
MONGO_TIMEOUT_MS = 2000  # 2 segundos (antes: 30 segundos)

# ============================================================================
# CLIENTE ASYNC (Motor) - para FastAPI async
# ============================================================================

_async_client: Optional[AsyncIOMotorClient] = None
_async_db: Optional[AsyncIOMotorDatabase] = None

async def get_async_client() -> AsyncIOMotorClient:
    """Retorna cliente MongoDB async (Motor) - LAZY CONNECTION"""
    global _async_client
    if _async_client is None:
        mongo_url = get_mongo_url()
        logger.info(f"Conectando ao MongoDB (async): {mongo_url}")
        _async_client = AsyncIOMotorClient(
            mongo_url,
            serverSelectionTimeoutMS=MONGO_TIMEOUT_MS,  # ⚡ 2s timeout
            connectTimeoutMS=MONGO_TIMEOUT_MS,
            socketTimeoutMS=MONGO_TIMEOUT_MS
        )
    return _async_client

async def get_async_db() -> AsyncIOMotorDatabase:
    """Retorna database MongoDB async"""
    global _async_db
    if _async_db is None:
        client = await get_async_client()
        db_name = get_db_name()
        _async_db = client[db_name]
        logger.info(f"Usando database: {db_name}")
    return _async_db

async def close_async_client():
    """Fecha conexão async com MongoDB"""
    global _async_client, _async_db
    if _async_client:
        _async_client.close()
        _async_client = None
        _async_db = None
        logger.info("Conexão MongoDB (async) fechada")

# ============================================================================
# CLIENTE SYNC (PyMongo) - para operações síncronas
# ============================================================================

_sync_client: Optional[MongoClient] = None
_sync_db: Optional[Database] = None

def get_sync_client() -> MongoClient:
    """Retorna cliente MongoDB sync (PyMongo) - LAZY CONNECTION"""
    global _sync_client
    if _sync_client is None:
        mongo_url = get_mongo_url()
        logger.info(f"Conectando ao MongoDB (sync): {mongo_url}")
        _sync_client = MongoClient(
            mongo_url,
            serverSelectionTimeoutMS=MONGO_TIMEOUT_MS,  # ⚡ 2s timeout
            connectTimeoutMS=MONGO_TIMEOUT_MS,
            socketTimeoutMS=MONGO_TIMEOUT_MS
        )
    return _sync_client

def get_sync_db() -> Database:
    """Retorna database MongoDB sync"""
    global _sync_db
    if _sync_db is None:
        client = get_sync_client()
        db_name = get_db_name()
        _sync_db = client[db_name]
    return _sync_db

# Alias para compatibilidade com scheduler_s2500.py
def get_database() -> Database:
    """Alias para get_sync_db() - retorna database MongoDB sync"""
    return get_sync_db()

def close_sync_client():
    """Fecha conexão sync com MongoDB"""
    global _sync_client, _sync_db
    if _sync_client:
        _sync_client.close()
        _sync_client = None
        _sync_db = None
        logger.info("Conexão MongoDB (sync) fechada")

# ============================================================================
# COLLECTIONS - Nomes padronizados
# ============================================================================

class Collections:
    """Nomes das collections MongoDB"""
    
    # S-2500 (do sistema antigo, compartilhado)
    ESOCIAL_EVENTS = "esocial_events"         # Eventos S-2500
    S2500_DRAFTS = "s2500_drafts"             # Rascunhos S-2500
    
    # S-2501 (novo sistema)
    S2501_EVENTS = "s2501_events"             # Eventos S-2501 processados
    S2501_DRAFTS = "s2501_drafts"             # Rascunhos S-2501
    
    # ========================================
    # CACHE S-2500 → S-2501 (NOVO!)
    # Armazena dados do trabalhador do S-2500 para uso no S-2501
    # Chave: CPF + company_id | Expira: 90 dias
    # ========================================
    S2500_WORKER_CACHE = "s2500_worker_cache"
    
    # ========================================
    # AUTENTICAÇÃO (MongoDB)
    # ========================================
    USERS = "users"  # Usuários do sistema
    
    # Compartilhados
    CERTIFIED_COMPANIES = "certified_companies"  # Cache SERPRO (90 dias)
    EMPLOYEE_REGISTRATIONS = "employee_registrations"
    EMPLOYER_REGISTRATIONS = "employer_registrations"
    AUDIT_LOGS = "audit_logs"
    API_CREDENTIALS = "api_credentials"

# ============================================================================
# FUNÇÕES DE VERIFICAÇÃO
# ============================================================================

async def check_mongodb_connection() -> bool:
    """Verifica se MongoDB está acessível (async) - COM TIMEOUT RÁPIDO"""
    try:
        client = await get_async_client()
        # ⚡ Ping simples (timeout já configurado no cliente)
        await client.admin.command('ping')
        logger.info("✅ MongoDB conectado com sucesso!")
        return True
    except Exception as e:
        logger.warning(f"⚠️ MongoDB não disponível: {e}")
        return False

def check_mongodb_connection_sync() -> bool:
    """Verifica se MongoDB está acessível (sync)"""
    try:
        client = get_sync_client()
        client.admin.command('ping')
        logger.info("MongoDB conectado com sucesso! (sync)")
        return True
    except Exception as e:
        logger.error(f"Erro ao conectar MongoDB (sync): {e}")
        return False

async def ensure_indexes():
    """Cria índices necessários no MongoDB - COM PROTEÇÃO"""
    try:
        db = await get_async_db()
        
        # ⚡ Timeout rápido para criar índices
        # Índices para esocial_events (S-2500)
        await db[Collections.ESOCIAL_EVENTS].create_index("event_id", unique=True)
        await db[Collections.ESOCIAL_EVENTS].create_index("ideTrab.cpfTrab")
        await db[Collections.ESOCIAL_EVENTS].create_index("ideEmpregador.nrInsc")
        await db[Collections.ESOCIAL_EVENTS].create_index("infoProcesso.nrProcTrab")
        await db[Collections.ESOCIAL_EVENTS].create_index("status")
        await db[Collections.ESOCIAL_EVENTS].create_index([("created_at", -1)])
        
        # Outros índices...
        logger.info("✅ Índices MongoDB criados/verificados")
    except Exception as e:
        logger.warning(f"⚠️ Não foi possível criar índices MongoDB: {e}")
        # Não bloqueia a aplicação
    await db[Collections.ESOCIAL_EVENTS].create_index([("created_at", -1)])
    
    # Índices para s2501_events
    await db[Collections.S2501_EVENTS].create_index("event_id", unique=True)
    await db[Collections.S2501_EVENTS].create_index("cpf_trab")
    await db[Collections.S2501_EVENTS].create_index("cnpj_empregador")
    await db[Collections.S2501_EVENTS].create_index([("created_at", -1)])
    
    # Índices para s2501_drafts
    await db[Collections.S2501_DRAFTS].create_index("username")
    await db[Collections.S2501_DRAFTS].create_index([("createdAt", -1)])
    
    # Índices para certified_companies (cache SERPRO)
    await db[Collections.CERTIFIED_COMPANIES].create_index("cnpj", unique=True)
    await db[Collections.CERTIFIED_COMPANIES].create_index([("cached_at", 1)], expireAfterSeconds=7776000)  # 90 dias
    
    # ========================================
    # ÍNDICES PARA s2500_worker_cache (CACHE S-2500 → S-2501)
    # ========================================
    # Índice composto único: CPF + empresa (um trabalhador pode estar em múltiplas empresas)
    await db[Collections.S2500_WORKER_CACHE].create_index(
        [("cpf", 1), ("company_id", 1)], 
        unique=True,
        name="idx_cpf_company_unique"
    )
    # Índice TTL para expiração automática (90 dias)
    await db[Collections.S2500_WORKER_CACHE].create_index(
        [("expires_at", 1)], 
        expireAfterSeconds=0,
        name="idx_cache_ttl"
    )
    # Índice para busca por empresa
    await db[Collections.S2500_WORKER_CACHE].create_index(
        "company_id",
        name="idx_company"
    )
    # Índice para busca por processo
    await db[Collections.S2500_WORKER_CACHE].create_index(
        "nrProcTrab",
        name="idx_processo"
    )
    
    # ========================================
    # ÍNDICES PARA users (AUTENTICAÇÃO)
    # ========================================
    await db[Collections.USERS].create_index(
        "username", 
        unique=True,
        name="idx_username_unique"
    )
    await db[Collections.USERS].create_index(
        "role",
        name="idx_role"
    )
    
    logger.info("✅ Índices MongoDB criados com sucesso!")

# ============================================================================
# STARTUP/SHUTDOWN DO MONGODB
# ============================================================================

async def startup_mongodb() -> bool:
    """Inicializa MongoDB - NÃO BLOQUEANTE"""
    try:
        connected = await check_mongodb_connection()
        if connected:
            await ensure_indexes()
            logger.info("🚀 MongoDB pronto para uso (S-2500)")
        else:
            logger.warning("⚠️ MongoDB indisponível - Sistema funcionará apenas com SQLite (S-2501)")
        return connected
    except Exception as e:
        logger.warning(f"⚠️ Erro ao inicializar MongoDB: {e}")
        return False

# ============================================================================
# FUNÇÕES AUXILIARES PARA USO COM FASTAPI
# ============================================================================

async def shutdown_mongodb():
    """Fecha conexões MongoDB no shutdown da aplicação"""
    await close_async_client()
    close_sync_client()
