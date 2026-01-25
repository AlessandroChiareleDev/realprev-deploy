"""
MongoDB Safe Operations - Wrapper com proteção contra timeouts
Uso: Todas as operações MongoDB devem usar estas funções
"""

import logging
from typing import Optional, Any, Dict
from mongodb_config import get_async_db, Collections

logger = logging.getLogger(__name__)

async def safe_mongo_find_one(collection_name: str, query: Dict, default=None) -> Optional[Dict]:
    """
    Busca um documento no MongoDB com proteção contra timeout
    
    Args:
        collection_name: Nome da collection (use Collections.XXX)
        query: Query MongoDB
        default: Valor padrão se falhar
    
    Returns:
        Documento encontrado ou default
    """
    try:
        db = await get_async_db()
        result = await db[collection_name].find_one(query)
        return result
    except Exception as e:
        logger.warning(f"⚠️ MongoDB find_one falhou: {e}")
        return default

async def safe_mongo_insert_one(collection_name: str, document: Dict) -> Optional[str]:
    """
    Insere documento no MongoDB com proteção contra timeout
    
    Returns:
        ID inserido ou None se falhar
    """
    try:
        db = await get_async_db()
        result = await db[collection_name].insert_one(document)
        return str(result.inserted_id)
    except Exception as e:
        logger.warning(f"⚠️ MongoDB insert_one falhou: {e}")
        return None

async def safe_mongo_find_many(collection_name: str, query: Dict, limit: int = 100) -> list:
    """
    Busca múltiplos documentos com proteção
    """
    try:
        db = await get_async_db()
        cursor = db[collection_name].find(query).limit(limit)
        results = await cursor.to_list(length=limit)
        return results
    except Exception as e:
        logger.warning(f"⚠️ MongoDB find_many falhou: {e}")
        return []

async def safe_mongo_update_one(collection_name: str, query: Dict, update: Dict) -> bool:
    """
    Atualiza documento com proteção
    """
    try:
        db = await get_async_db()
        result = await db[collection_name].update_one(query, update)
        return result.modified_count > 0
    except Exception as e:
        logger.warning(f"⚠️ MongoDB update_one falhou: {e}")
        return False

async def is_mongodb_available() -> bool:
    """
    Verifica rápido se MongoDB está disponível
    """
    try:
        from mongodb_config import check_mongodb_connection
        return await check_mongodb_connection()
    except:
        return False
