"""
Database connection and initialization module for eSocial S-2500 System
Enhanced with comprehensive schema validation and indexing
"""

import os
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient, IndexModel, ASCENDING, DESCENDING, TEXT
from pymongo.errors import OperationFailure
from datetime import datetime
from typing import Dict, List, Any, Optional

# Configure logger
logger = logging.getLogger(__name__)

# Global database client
_client = None
_async_client = None

def get_mongo_url():
    """Get MongoDB connection URL from environment"""
    return os.environ.get('MONGO_URL', 'mongodb://mongodb:27017')

def get_db_name():
    """Get database name from environment"""
    return os.environ.get('DB_NAME', 'esocial_system')

def get_database():
    """Get synchronous database connection"""
    global _client
    if _client is None:
        mongo_url = get_mongo_url()
        _client = MongoClient(mongo_url)
    
    db_name = get_db_name()
    return _client[db_name]

async def get_async_database():
    """Get asynchronous database connection"""
    global _async_client
    if _async_client is None:
        mongo_url = get_mongo_url()
        _async_client = AsyncIOMotorClient(mongo_url)
    
    db_name = get_db_name()
    return _async_client[db_name]

async def init_database():
    """Initialize database with comprehensive schema validation and indexing"""
    try:
        db = await get_async_database()

        # Test connection
        await db.command('ping')
        logger.info(f"Connected to MongoDB database: {get_db_name()}")

        # Initialize collections with validation and indexes
        await init_s2500_collection(db)
        await init_audit_logs_collection(db)
        await init_workers_collection(db)
        await init_batches_collection(db)
        await init_queries_collection(db)

        # Simple registration collections
        await init_employee_registrations_collection(db)
        await init_employer_registrations_collection(db)

        # Create supporting collections for S-2500 workflow
        await create_supporting_collections(db)

        # Create comprehensive indexes for optimal S-2500 query performance
        await create_comprehensive_indexes(db)

        # Create data integrity views and procedures
        await create_data_integrity_views(db)

        # Run schema migration if needed
        await run_schema_migration_if_needed(db)

        logger.info("Database initialization completed successfully")

    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        raise

async def create_comprehensive_indexes(db):
    """Create comprehensive indexes for optimal S-2500 query performance"""
    try:
        logger.info("Creating comprehensive indexes for S-2500 collections")
        
        # The indexes are already created in individual collection init functions
        # This function can be used for additional performance indexes
        
        collection = db['esocial_events']
        
        # Additional compound indexes for complex queries
        additional_indexes = [
            # Advanced compound indexes for reporting and analytics
            IndexModel([
                ("ideEmpregador.nrInsc", ASCENDING),
                ("infoProcesso.origem", ASCENDING),
                ("status", ASCENDING),
                ("created_at", DESCENDING)
            ], name="idx_employer_origin_status_created"),
            
            IndexModel([
                ("ideTrab.cpfTrab", ASCENDING),
                ("ideTrab.infoContr.codCateg", ASCENDING),
                ("ideTrab.infoContr.dtInicio", DESCENDING)
            ], name="idx_worker_category_start"),
            
            IndexModel([
                ("infoProcesso.nrProcTrab", ASCENDING),
                ("ideTrab.infoContr.infoVlr.vrTotal", DESCENDING)
            ], name="idx_process_value_desc"),
            
            # Performance indexes for aggregation pipelines
            IndexModel([
                ("ideTrab.infoContr.infoVlr.idePeriodo.perRef", ASCENDING),
                ("ideEmpregador.nrInsc", ASCENDING)
            ], name="idx_period_employer"),
            
            IndexModel([
                ("status", ASCENDING),
                ("ideTrab.infoContr.infoVlr.indReperc", ASCENDING),
                ("created_at", DESCENDING)
            ], name="idx_status_repercussion_created")
        ]
        
        await collection.create_indexes(additional_indexes)
        logger.info("Created additional comprehensive indexes")
        
    except Exception as e:
        logger.error(f"Error creating comprehensive indexes: {e}")
        raise

def get_s2500_indexes():
    """Get comprehensive indexing strategy for S-2500 collections"""
    return [
        # Primary and unique indexes
        IndexModel([("event_id", ASCENDING)], unique=True, name="idx_event_id_unique"),
        
        # Worker search indexes
        IndexModel([("ideTrab.cpfTrab", ASCENDING)], name="idx_worker_cpf"),
        IndexModel([("ideTrab.nmTrab", TEXT)], name="idx_worker_name_text"),
        IndexModel([("ideTrab.infoContr.matricula", ASCENDING)], name="idx_worker_matricula"),
        
        # Process search indexes
        IndexModel([("infoProcesso.nrProcTrab", ASCENDING)], name="idx_process_number"),
        IndexModel([("infoProcesso.origem", ASCENDING)], name="idx_process_origin"),
        
        # Employer indexes
        IndexModel([("ideEmpregador.nrInsc", ASCENDING)], name="idx_employer_inscription"),
        IndexModel([("ideEmpregador.tpInsc", ASCENDING), ("ideEmpregador.nrInsc", ASCENDING)], name="idx_employer_composite"),
        
        # Establishment indexes
        IndexModel([("ideTrab.infoContr.ideEstab.nrInsc", ASCENDING)], name="idx_establishment"),
        
        # Status and workflow indexes
        IndexModel([("status", ASCENDING)], name="idx_status"),
        IndexModel([("status", ASCENDING), ("created_at", DESCENDING)], name="idx_status_created"),
        
        # Date-based indexes for filtering and sorting
        IndexModel([("created_at", DESCENDING)], name="idx_created_desc"),
        IndexModel([("updated_at", DESCENDING)], name="idx_updated_desc"),
        IndexModel([("processed_at", DESCENDING)], name="idx_processed_desc"),
        
        # Period-based indexes for calculations
        IndexModel([("ideTrab.infoContr.infoVlr.idePeriodo.perRef", ASCENDING)], name="idx_period_ref"),
        IndexModel([("ideTrab.infoContr.dtInicio", ASCENDING)], name="idx_contract_start"),
        IndexModel([("ideTrab.infoContr.dtFim", ASCENDING)], name="idx_contract_end"),
        
        # Soft delete and archival indexes
        IndexModel([("deleted", ASCENDING)], name="idx_deleted"),
        IndexModel([("deleted", ASCENDING), ("deleted_at", ASCENDING)], name="idx_deleted_date"),
        
        # Protocol and receipt tracking
        IndexModel([("protocol_number", ASCENDING)], name="idx_protocol_number", sparse=True),
        IndexModel([("receipt_number", ASCENDING)], name="idx_receipt_number", sparse=True),
        
        # Contract category and type indexes
        IndexModel([("ideTrab.infoContr.codCateg", ASCENDING)], name="idx_worker_category"),
        IndexModel([("ideTrab.infoContr.tpContr", ASCENDING)], name="idx_contract_type"),
        
        # Compound indexes for common query patterns
        IndexModel([
            ("ideTrab.cpfTrab", ASCENDING),
            ("status", ASCENDING),
            ("created_at", DESCENDING)
        ], name="idx_worker_status_created"),
        
        IndexModel([
            ("ideEmpregador.nrInsc", ASCENDING),
            ("ideTrab.infoContr.ideEstab.nrInsc", ASCENDING),
            ("created_at", DESCENDING)
        ], name="idx_employer_establishment_created"),
        
        # Value and financial data indexes
        IndexModel([("ideTrab.infoContr.infoVlr.vrTotal", ASCENDING)], name="idx_total_value"),
        IndexModel([("ideTrab.infoContr.infoVlr.indReperc", ASCENDING)], name="idx_repercussion"),
        
        # XML processing indexes
        IndexModel([("raw_xml", "hashed")], name="idx_raw_xml_hash", sparse=True),
        IndexModel([("signed_xml", "hashed")], name="idx_signed_xml_hash", sparse=True)
    ]

def get_audit_logs_indexes():
    """Get indexes for audit logs collection"""
    return [
        IndexModel([("event_id", ASCENDING)], name="idx_audit_event_id"),
        IndexModel([("operation", ASCENDING)], name="idx_audit_operation"),
        IndexModel([("timestamp", DESCENDING)], name="idx_audit_timestamp"),
        IndexModel([
            ("event_id", ASCENDING),
            ("timestamp", DESCENDING)
        ], name="idx_audit_event_timestamp")
    ]

def get_workers_indexes():
    """Get indexes for workers collection"""
    return [
        IndexModel([("cpfTrab", ASCENDING)], unique=True, name="idx_worker_cpf_unique"),
        IndexModel([("nmTrab", TEXT)], name="idx_worker_name_search"),
        IndexModel([("dtNascto", ASCENDING)], name="idx_worker_birth_date"),
        IndexModel([("created_at", DESCENDING)], name="idx_worker_created")
    ]

async def init_employee_registrations_collection(db):
    """Initialize employee registrations collection with indexes"""
    collection_name = 'employee_registrations'
    collections = await db.list_collection_names()
    if collection_name not in collections:
        await db.create_collection(collection_name)
        logger.info(f"Created collection {collection_name}")
    coll = db[collection_name]
    indexes = [
        IndexModel([("cpf", ASCENDING)], name="idx_empreg_cpf"),
        IndexModel([("created_at", DESCENDING)], name="idx_empreg_created_desc"),
    ]
    await coll.create_indexes(indexes)

async def init_employer_registrations_collection(db):
    """Initialize employer registrations collection with indexes"""
    collection_name = 'employer_registrations'
    collections = await db.list_collection_names()
    if collection_name not in collections:
        await db.create_collection(collection_name)
        logger.info(f"Created collection {collection_name}")
    coll = db[collection_name]
    indexes = [
        IndexModel([("cnpj", ASCENDING)], name="idx_empresa_cnpj"),
        IndexModel([("created_at", DESCENDING)], name="idx_empresa_created_desc"),
    ]
    await coll.create_indexes(indexes)

def get_s2500_comprehensive_schema():
    """Get comprehensive S-2500 schema validation with all XSD fields"""
    return {
        "$jsonSchema": {
            "bsonType": "object",
            "title": "S-2500 Event Complete Schema",
            "required": ["event_id", "ideEvento", "ideEmpregador", "infoProcesso", "ideTrab", "created_at"],
            "properties": {
                "event_id": {
                    "bsonType": "string",
                    "maxLength": 36,
                    "description": "Unique event identifier"
                },
                "ideEvento": {
                    "bsonType": "object",
                    "required": ["indRetif", "tpAmb", "procEmi", "verProc"],
                    "properties": {
                        "indRetif": {
                            "enum": ["1", "2"],
                            "description": "Indicativo de retificação"
                        },
                        "nrRecibo": {
                            "bsonType": "string",
                            "maxLength": 23,
                            "description": "Número do recibo para retificação"
                        },
                        "tpAmb": {
                            "enum": ["1", "2", "7", "8", "9"],
                            "description": "Tipo de ambiente"
                        },
                        "procEmi": {
                            "enum": ["1", "2", "3", "4", "22"],
                            "description": "Processo de emissão"
                        },
                        "verProc": {
                            "bsonType": "string",
                            "maxLength": 20,
                            "description": "Versão do processo emissor"
                        }
                    }
                },
                "ideEmpregador": {
                    "bsonType": "object",
                    "required": ["tpInsc", "nrInsc"],
                    "properties": {
                        "tpInsc": {
                            "enum": ["1", "2"],
                            "description": "Tipo de inscrição do empregador"
                        },
                        "nrInsc": {
                            "bsonType": "string",
                            "maxLength": 14,
                            "description": "Número de inscrição do empregador"
                        }
                    }
                },
                "ideResp": {
                    "bsonType": "object",
                    "properties": {
                        "tpInsc": {
                            "enum": ["1", "2"],
                            "description": "Tipo de inscrição do responsável"
                        },
                        "nrInsc": {
                            "bsonType": "string",
                            "maxLength": 14,
                            "description": "Número de inscrição do responsável"
                        },
                        "dtAdmRespDir": {
                            "bsonType": "date",
                            "description": "Data de admissão no responsável direto"
                        },
                        "matRespDir": {
                            "bsonType": "string",
                            "maxLength": 30,
                            "description": "Matrícula no responsável direto"
                        }
                    }
                },
                "infoProcesso": {
                    "bsonType": "object",
                    "required": ["origem", "nrProcTrab"],
                    "properties": {
                        "origem": {
                            "enum": ["1", "2"],
                            "description": "Origem do processo"
                        },
                        "nrProcTrab": {
                            "bsonType": "string",
                            "maxLength": 20,
                            "description": "Número do processo trabalhista"
                        },
                        "obsProcTrab": {
                            "bsonType": "string",
                            "maxLength": 999,
                            "description": "Observações do processo"
                        },
                        "dadosCompl": {
                            "bsonType": "object",
                            "properties": {
                                "infoProcJud": {
                                    "bsonType": "object",
                                    "properties": {
                                        "dtSent": {"bsonType": "date"},
                                        "ufVara": {"bsonType": "string", "maxLength": 2},
                                        "codMunic": {"bsonType": "string", "maxLength": 7},
                                        "idVara": {"bsonType": "int", "minimum": 1, "maximum": 9999}
                                    }
                                },
                                "infoCCP": {
                                    "bsonType": "object",
                                    "properties": {
                                        "dtCCP": {"bsonType": "date"},
                                        "tpCCP": {"enum": ["1", "2", "3"]},
                                        "cnpjCCP": {"bsonType": "string", "maxLength": 14}
                                    }
                                }
                            }
                        }
                    }
                },
                "ideTrab": {
                    "bsonType": "object",
                    "required": ["cpfTrab", "infoContr"],
                    "properties": {
                        "cpfTrab": {
                            "bsonType": "string",
                            "pattern": "^[0-9]{11}$",
                            "description": "CPF do trabalhador - 11 dígitos"
                        },
                        "nmTrab": {
                            "bsonType": "string",
                            "maxLength": 70,
                            "description": "Nome do trabalhador"
                        },
                        "dtNascto": {
                            "bsonType": "date",
                            "description": "Data de nascimento"
                        },
                        "ideSeqTrab": {
                            "bsonType": "int",
                            "minimum": 1,
                            "maximum": 999,
                            "description": "Número sequencial do trabalhador"
                        },
                        "infoContr": {
                            "bsonType": "array",
                            "minItems": 1,
                            "maxItems": 99,
                            "items": {
                                "bsonType": "object",
                                "required": ["tpContr", "indContr", "indCateg", "indNatAtiv", "indMotDeslig", "codCateg", "dtInicio", "ideEstab", "infoVlr"],
                                "properties": {
                                    "tpContr": {"enum": ["1", "2", "3", "4", "5", "6", "7", "8", "9"]},
                                    "indContr": {"enum": ["S", "N"]},
                                    "dtAdmOrig": {"bsonType": "date"},
                                    "indReint": {"bsonType": "string", "maxLength": 1},
                                    "indCateg": {"bsonType": "string", "maxLength": 1},
                                    "indNatAtiv": {"bsonType": "string", "maxLength": 1},
                                    "indMotDeslig": {"bsonType": "string", "maxLength": 1},
                                    "matricula": {"bsonType": "string", "maxLength": 30},
                                    "codCateg": {"bsonType": "int", "minimum": 101, "maximum": 999},
                                    "dtInicio": {"bsonType": "date"},
                                    "dtFim": {"bsonType": "date"},
                                    "ideEstab": {
                                        "bsonType": "object",
                                        "required": ["tpInsc", "nrInsc"],
                                        "properties": {
                                            "tpInsc": {"enum": ["1", "3", "4"]},
                                            "nrInsc": {"bsonType": "string"}
                                        }
                                    },
                                    "infoVlr": {
                                        "bsonType": "object",
                                        "required": ["dtPgto", "indReperc", "vrTotal", "indenAbono"],
                                        "properties": {
                                            "dtPgto": {"bsonType": "date"},
                                            "indReperc": {"enum": ["1", "2", "3", "4", "5"]},
                                            "vrTotal": {"bsonType": "double", "minimum": 0.01},
                                            "indenAbono": {"bsonType": "string", "maxLength": 1},
                                            "idePeriodo": {
                                                "bsonType": "array",
                                                "items": {
                                                    "bsonType": "object",
                                                    "required": ["perRef"],
                                                    "properties": {
                                                        "perRef": {
                                                            "bsonType": "string",
                                                            "pattern": "^[0-9]{4}-[0-9]{2}$",
                                                            "description": "Período referência AAAA-MM"
                                                        },
                                                        "baseCalculo": {
                                                            "bsonType": "object",
                                                            "properties": {
                                                                "vrBcCpMensal": {"bsonType": "double", "minimum": 0},
                                                                "vrBcCp13": {"bsonType": "double", "minimum": 0}
                                                            }
                                                        },
                                                        "infoFGTS": {
                                                            "bsonType": "object",
                                                            "properties": {
                                                                "vrBcFGTSProcTrab": {"bsonType": "double", "minimum": 0},
                                                                "vrBcFGTSSefip": {"bsonType": "double", "minimum": 0}
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                },
                "status": {
                    "enum": ["PENDING", "SIGNED", "SENT", "PROCESSED", "ERROR"],
                    "default": "PENDING",
                    "description": "Status do evento"
                },
                "raw_xml": {
                    "bsonType": "string",
                    "description": "XML bruto antes da assinatura"
                },
                "signed_xml": {
                    "bsonType": "string",
                    "description": "XML assinado digitalmente"
                },
                "protocol_number": {
                    "bsonType": "string",
                    "description": "Número do protocolo eSocial"
                },
                "response_data": {
                    "bsonType": "object",
                    "description": "Dados da resposta eSocial"
                },
                "receipt_number": {
                    "bsonType": "string",
                    "description": "Número do recibo"
                },
                "processed_at": {
                    "bsonType": "date",
                    "description": "Data de processamento eSocial"
                },
                "created_at": {
                    "bsonType": "date",
                    "description": "Data de criação"
                },
                "updated_at": {
                    "bsonType": "date",
                    "description": "Data de atualização"
                },
                "deleted": {
                    "bsonType": "bool",
                    "default": False,
                    "description": "Marcador de exclusão lógica"
                },
                "deleted_at": {
                    "bsonType": "date",
                    "description": "Data de exclusão"
                }
            }
        }
    }

async def init_s2500_collection(db):
    """Initialize S-2500 events collection with comprehensive schema and indexes"""
    collection_name = 'esocial_events'
    
    try:
        # Check if collection exists
        collections = await db.list_collection_names()
        
        if collection_name in collections:
            logger.info(f"Collection {collection_name} already exists, updating schema")
            # Update validation schema
            await db.command({
                'collMod': collection_name,
                'validator': get_s2500_comprehensive_schema()
            })
        else:
            # Create collection with validation
            await db.create_collection(
                collection_name,
                validator=get_s2500_comprehensive_schema()
            )
            logger.info(f"Created collection {collection_name} with comprehensive schema validation")
        
        # Create indexes
        collection = db[collection_name]
        await collection.create_indexes(get_s2500_indexes())
        logger.info(f"Created comprehensive indexes for {collection_name}")
        
    except Exception as e:
        logger.error(f"Error initializing {collection_name} collection: {str(e)}")
        raise

async def init_audit_logs_collection(db):
    """Initialize audit logs collection"""
    collection_name = 'audit_logs'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        # Create indexes
        collection = db[collection_name]
        await collection.create_indexes(get_audit_logs_indexes())
        logger.info(f"Created indexes for {collection_name}")
        
    except Exception as e:
        logger.error(f"Error initializing {collection_name} collection: {str(e)}")
        raise

async def init_workers_collection(db):
    """Initialize workers collection"""
    collection_name = 'workers'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        # Create indexes
        collection = db[collection_name]
        await collection.create_indexes(get_workers_indexes())
        logger.info(f"Created indexes for {collection_name}")
        
    except Exception as e:
        logger.error(f"Error initializing {collection_name} collection: {str(e)}")
        raise

async def init_batches_collection(db):
    """Initialize batches collection"""
    collection_name = 'batches'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        # Basic indexes for batches
        collection = db[collection_name]
        await collection.create_indexes([
            IndexModel([("batch_id", ASCENDING)], unique=True, name="idx_batch_id_unique"),
            IndexModel([("status", ASCENDING)], name="idx_batch_status"),
            IndexModel([("created_at", DESCENDING)], name="idx_batch_created")
        ])
        logger.info(f"Created indexes for {collection_name}")
        
    except Exception as e:
        logger.error(f"Error initializing {collection_name} collection: {str(e)}")
        raise

async def init_queries_collection(db):
    """Initialize queries collection"""
    collection_name = 'queries'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        # Basic indexes for queries
        collection = db[collection_name]
        await collection.create_indexes([
            IndexModel([("query_id", ASCENDING)], unique=True, name="idx_query_id_unique"),
            IndexModel([("protocol_number", ASCENDING)], name="idx_query_protocol"),
            IndexModel([("created_at", DESCENDING)], name="idx_query_created")
        ])
        logger.info(f"Created indexes for {collection_name}")
        
    except Exception as e:
        logger.error(f"Error initializing {collection_name} collection: {str(e)}")
        raise

async def create_supporting_collections(db):
    """Create supporting collections for S-2500 workflow"""
    try:
        logger.info("Creating supporting collections for S-2500 compliance")
        
        # Schema migrations tracking
        await create_migrations_collection(db)
        
        # Field metadata for dynamic validation
        await create_field_metadata_collection(db)
        
        # Validation rules collection
        await create_validation_rules_collection(db)
        
        # Government response tracking
        await create_government_responses_collection(db)
        
        # Data integrity reports
        await create_integrity_reports_collection(db)
        
        logger.info("Supporting collections created successfully")
        
    except Exception as e:
        logger.error(f"Error creating supporting collections: {e}")
        raise

async def create_migrations_collection(db):
    """Create schema migrations tracking collection"""
    collection_name = '_migrations'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        collection = db[collection_name]
        await collection.create_indexes([
            IndexModel([("version", ASCENDING), ("name", ASCENDING)], unique=True, name="idx_migration_version_name"),
            IndexModel([("completion_date", DESCENDING)], name="idx_migration_completion"),
            IndexModel([("completed", ASCENDING)], name="idx_migration_status")
        ])
        
    except Exception as e:
        logger.error(f"Error creating {collection_name} collection: {e}")
        raise

async def create_field_metadata_collection(db):
    """Create field metadata collection for dynamic validation"""
    collection_name = 'field_metadata'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        # Insert comprehensive S-2500 field metadata
        await populate_s2500_field_metadata(db[collection_name])
        
        collection = db[collection_name]
        await collection.create_indexes([
            IndexModel([("field_path", ASCENDING)], unique=True, name="idx_field_path"),
            IndexModel([("field_group", ASCENDING)], name="idx_field_group"),
            IndexModel([("required", ASCENDING)], name="idx_field_required"),
            IndexModel([("validation_type", ASCENDING)], name="idx_validation_type")
        ])
        
    except Exception as e:
        logger.error(f"Error creating {collection_name} collection: {e}")
        raise

async def create_validation_rules_collection(db):
    """Create validation rules collection"""
    collection_name = 'validation_rules'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        # Insert comprehensive S-2500 validation rules
        await populate_s2500_validation_rules(db[collection_name])
        
        collection = db[collection_name]
        await collection.create_indexes([
            IndexModel([("rule_id", ASCENDING)], unique=True, name="idx_rule_id"),
            IndexModel([("rule_type", ASCENDING)], name="idx_rule_type"),
            IndexModel([("severity", ASCENDING)], name="idx_rule_severity"),
            IndexModel([("active", ASCENDING)], name="idx_rule_active")
        ])
        
    except Exception as e:
        logger.error(f"Error creating {collection_name} collection: {e}")
        raise

async def create_government_responses_collection(db):
    """Create government responses tracking collection"""
    collection_name = 'government_responses'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        collection = db[collection_name]
        await collection.create_indexes([
            IndexModel([("protocol_number", ASCENDING)], name="idx_response_protocol"),
            IndexModel([("event_id", ASCENDING)], name="idx_response_event"),
            IndexModel([("response_type", ASCENDING)], name="idx_response_type"),
            IndexModel([("received_at", DESCENDING)], name="idx_response_received"),
            IndexModel([("status_code", ASCENDING)], name="idx_response_status")
        ])
        
    except Exception as e:
        logger.error(f"Error creating {collection_name} collection: {e}")
        raise

async def create_integrity_reports_collection(db):
    """Create data integrity reports collection"""
    collection_name = 'integrity_reports'
    
    try:
        collections = await db.list_collection_names()
        
        if collection_name not in collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        
        collection = db[collection_name]
        await collection.create_indexes([
            IndexModel([("report_id", ASCENDING)], unique=True, name="idx_report_id"),
            IndexModel([("report_type", ASCENDING)], name="idx_report_type"),
            IndexModel([("generated_at", DESCENDING)], name="idx_report_generated"),
            IndexModel([("compliance_score", DESCENDING)], name="idx_compliance_score")
        ])
        
    except Exception as e:
        logger.error(f"Error creating {collection_name} collection: {e}")
        raise

async def create_data_integrity_views(db):
    """Create data integrity views and procedures for S-2500 compliance monitoring"""
    try:
        logger.info("Creating data integrity views for S-2500 compliance")
        
        # Create aggregation pipeline for compliance dashboard
        await create_compliance_dashboard_view(db)
        
        # Create worker summary view
        await create_worker_summary_view(db)
        
        # Create process summary view  
        await create_process_summary_view(db)
        
        # Create financial summary view
        await create_financial_summary_view(db)
        
        logger.info("Data integrity views created successfully")
        
    except Exception as e:
        logger.error(f"Error creating data integrity views: {e}")
        raise

async def create_compliance_dashboard_view(db):
    """Create compliance dashboard aggregation view"""
    try:
        view_name = "compliance_dashboard"
        
        # Drop existing view if it exists
        try:
            await db.drop_collection(view_name)
        except:
            pass
        
        # Create aggregation pipeline for compliance metrics
        pipeline = [
            {
                "$group": {
                    "_id": {
                        "year": {"$year": "$created_at"},
                        "month": {"$month": "$created_at"},
                        "status": "$status"
                    },
                    "event_count": {"$sum": 1},
                    "total_workers": {"$addToSet": "$ideTrab.cpfTrab"},
                    "total_value": {"$sum": {"$sum": "$ideTrab.infoContr.infoVlr.vrTotal"}},
                    "avg_processing_time": {
                        "$avg": {
                            "$divide": [
                                {"$subtract": ["$processed_at", "$created_at"]},
                                86400000  # Convert to days
                            ]
                        }
                    }
                }
            },
            {
                "$project": {
                    "year": "$_id.year",
                    "month": "$_id.month", 
                    "status": "$_id.status",
                    "event_count": 1,
                    "unique_workers": {"$size": "$total_workers"},
                    "total_value": {"$round": ["$total_value", 2]},
                    "avg_processing_days": {"$round": ["$avg_processing_time", 2]},
                    "_id": 0
                }
            },
            {"$sort": {"year": -1, "month": -1, "status": 1}}
        ]
        
        # Create view
        await db.create_collection(view_name, viewOn="esocial_events", pipeline=pipeline)
        logger.info(f"Created view: {view_name}")
        
    except Exception as e:
        logger.error(f"Error creating compliance dashboard view: {e}")
        raise

async def create_worker_summary_view(db):
    """Create worker summary aggregation view"""
    try:
        view_name = "worker_summary"
        
        try:
            await db.drop_collection(view_name)
        except:
            pass
        
        pipeline = [
            {
                "$group": {
                    "_id": "$ideTrab.cpfTrab",
                    "worker_name": {"$first": "$ideTrab.nmTrab"},
                    "total_events": {"$sum": 1},
                    "total_contracts": {"$sum": {"$size": "$ideTrab.infoContr"}},
                    "total_value": {"$sum": {"$sum": "$ideTrab.infoContr.infoVlr.vrTotal"}},
                    "latest_event": {"$max": "$created_at"},
                    "status_summary": {
                        "$push": {
                            "status": "$status",
                            "event_id": "$event_id",
                            "created_at": "$created_at"
                        }
                    }
                }
            },
            {
                "$project": {
                    "cpfTrab": "$_id",
                    "worker_name": 1,
                    "total_events": 1,
                    "total_contracts": 1,
                    "total_value": {"$round": ["$total_value", 2]},
                    "latest_event": 1,
                    "recent_statuses": {"$slice": ["$status_summary", -5]},
                    "_id": 0
                }
            },
            {"$sort": {"latest_event": -1}}
        ]
        
        await db.create_collection(view_name, viewOn="esocial_events", pipeline=pipeline)
        logger.info(f"Created view: {view_name}")
        
    except Exception as e:
        logger.error(f"Error creating worker summary view: {e}")
        raise

async def create_process_summary_view(db):
    """Create process summary aggregation view"""
    try:
        view_name = "process_summary"
        
        try:
            await db.drop_collection(view_name)
        except:
            pass
        
        pipeline = [
            {
                "$group": {
                    "_id": "$infoProcesso.nrProcTrab",
                    "process_origin": {"$first": "$infoProcesso.origem"},
                    "total_events": {"$sum": 1},
                    "unique_workers": {"$addToSet": "$ideTrab.cpfTrab"},
                    "total_value": {"$sum": {"$sum": "$ideTrab.infoContr.infoVlr.vrTotal"}},
                    "first_event": {"$min": "$created_at"},
                    "latest_event": {"$max": "$created_at"},
                    "employers": {"$addToSet": "$ideEmpregador.nrInsc"}
                }
            },
            {
                "$project": {
                    "process_number": "$_id",
                    "process_origin": 1,
                    "total_events": 1,
                    "unique_workers": {"$size": "$unique_workers"},
                    "total_value": {"$round": ["$total_value", 2]},
                    "first_event": 1,
                    "latest_event": 1,
                    "duration_days": {
                        "$round": [
                            {"$divide": [{"$subtract": ["$latest_event", "$first_event"]}, 86400000]},
                            0
                        ]
                    },
                    "unique_employers": {"$size": "$employers"},
                    "_id": 0
                }
            },
            {"$sort": {"latest_event": -1}}
        ]
        
        await db.create_collection(view_name, viewOn="esocial_events", pipeline=pipeline)
        logger.info(f"Created view: {view_name}")
        
    except Exception as e:
        logger.error(f"Error creating process summary view: {e}")
        raise

async def create_financial_summary_view(db):
    """Create financial summary aggregation view"""
    try:
        view_name = "financial_summary"
        
        try:
            await db.drop_collection(view_name)
        except:
            pass
        
        pipeline = [
            {"$unwind": "$ideTrab.infoContr"},
            {"$unwind": {"path": "$ideTrab.infoContr.infoVlr.idePeriodo", "preserveNullAndEmptyArrays": True}},
            {
                "$group": {
                    "_id": {
                        "employer": "$ideEmpregador.nrInsc",
                        "period": {"$ifNull": ["$ideTrab.infoContr.infoVlr.idePeriodo.perRef", "no_period"]},
                        "repercussion": "$ideTrab.infoContr.infoVlr.indReperc"
                    },
                    "total_value": {"$sum": "$ideTrab.infoContr.infoVlr.vrTotal"},
                    "event_count": {"$sum": 1},
                    "unique_workers": {"$addToSet": "$ideTrab.cpfTrab"},
                    "categories": {"$addToSet": "$ideTrab.infoContr.codCateg"}
                }
            },
            {
                "$project": {
                    "employer": "$_id.employer",
                    "period": "$_id.period",
                    "repercussion": "$_id.repercussion",
                    "total_value": {"$round": ["$total_value", 2]},
                    "event_count": 1,
                    "unique_workers": {"$size": "$unique_workers"},
                    "categories": {"$size": "$categories"},
                    "_id": 0
                }
            },
            {"$sort": {"employer": 1, "period": -1, "repercussion": 1}}
        ]
        
        await db.create_collection(view_name, viewOn="esocial_events", pipeline=pipeline)
        logger.info(f"Created view: {view_name}")
        
    except Exception as e:
        logger.error(f"Error creating financial summary view: {e}")
        raise

async def run_schema_migration_if_needed(db):
    """Run S-2500 schema migration if needed"""
    try:
        # Import and run migration
        from migrations.s2500_schema_enhancement import S2500SchemaMigration
        migration = S2500SchemaMigration(db)
        migration_success = await migration.run_migration()
        
        if migration_success:
            logger.info("S-2500 schema migration completed successfully")
        else:
            logger.warning("S-2500 schema migration was not needed or failed")
            
    except ImportError:
        logger.warning("Migration module not found, skipping schema migration")
    except Exception as e:
        logger.error(f"Error running schema migration: {e}")
        # Don't raise here - allow database to initialize without migration

async def populate_s2500_field_metadata(collection):
    """Populate comprehensive S-2500 field metadata"""
    try:
        # Clear existing metadata
        await collection.delete_many({})
        
        field_metadata = [
            # Event identification fields
            {
                "field_path": "event_id",
                "field_group": "identification",
                "field_name": "Event ID",
                "description": "Unique event identifier",
                "required": True,
                "validation_type": "pattern",
                "validation_pattern": "^ID[12][0-9A-Fa-f]{32}$",
                "max_length": 36,
                "xsd_type": "string",
                "business_rule": "Must be unique across all events"
            },
            
            # ideEvento fields
            {
                "field_path": "ideEvento.indRetif",
                "field_group": "event_info",
                "field_name": "Retification Indicator",
                "description": "Indicates if this is original or rectification",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["1", "2"],
                "xsd_type": "string",
                "business_rule": "1=Original, 2=Rectification"
            },
            {
                "field_path": "ideEvento.nrRecibo",
                "field_group": "event_info", 
                "field_name": "Receipt Number",
                "description": "Receipt number for rectification",
                "required": False,
                "validation_type": "pattern",
                "validation_pattern": "^[0-9]{1,23}$",
                "max_length": 23,
                "xsd_type": "string",
                "business_rule": "Required when indRetif=2"
            },
            {
                "field_path": "ideEvento.tpAmb",
                "field_group": "event_info",
                "field_name": "Environment Type",
                "description": "Environment for event submission",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["1", "2", "7", "8", "9"],
                "xsd_type": "string",
                "business_rule": "1=Production, 2=Homologation, 7=PreProd, 8=Test, 9=Conformance"
            },
            {
                "field_path": "ideEvento.procEmi",
                "field_group": "event_info",
                "field_name": "Emission Process", 
                "description": "Process that generated the event",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["1", "2", "3", "4", "22"],
                "xsd_type": "string",
                "business_rule": "1=Employer app, 2=Gov app, 3=Certified app, 4=SitePF, 22=WebGeral"
            },
            {
                "field_path": "ideEvento.verProc",
                "field_group": "event_info",
                "field_name": "Process Version",
                "description": "Version of the process that generated the event",
                "required": True,
                "validation_type": "string",
                "max_length": 20,
                "min_length": 1,
                "xsd_type": "string"
            },
            
            # ideEmpregador fields
            {
                "field_path": "ideEmpregador.tpInsc",
                "field_group": "employer_info",
                "field_name": "Employer Inscription Type",
                "description": "Type of employer inscription",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["1", "2"],
                "xsd_type": "string",
                "business_rule": "1=CNPJ, 2=CPF"
            },
            {
                "field_path": "ideEmpregador.nrInsc",
                "field_group": "employer_info",
                "field_name": "Employer Inscription Number",
                "description": "Employer inscription number",
                "required": True,
                "validation_type": "conditional_pattern",
                "validation_rules": [
                    {"condition": "ideEmpregador.tpInsc=1", "pattern": "^[0-9]{14}$"},
                    {"condition": "ideEmpregador.tpInsc=2", "pattern": "^[0-9]{11}$"}
                ],
                "xsd_type": "string",
                "business_rule": "CNPJ (14 digits) when tpInsc=1, CPF (11 digits) when tpInsc=2"
            },
            
            # infoProcesso fields
            {
                "field_path": "infoProcesso.origem",
                "field_group": "process_info",
                "field_name": "Process Origin",
                "description": "Origin of the labor process",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["1", "2"],
                "xsd_type": "string",
                "business_rule": "1=Judicial process, 2=CCP/NINTER administrative process"
            },
            {
                "field_path": "infoProcesso.nrProcTrab",
                "field_group": "process_info",
                "field_name": "Labor Process Number",
                "description": "Labor process number",
                "required": True,
                "validation_type": "conditional_pattern",
                "validation_rules": [
                    {"condition": "infoProcesso.origem=1", "pattern": "^[0-9]{20}$"},
                    {"condition": "infoProcesso.origem=2", "pattern": "^[0-9]{15}$"}
                ],
                "xsd_type": "string",
                "business_rule": "20 digits for judicial process (origem=1), 15 digits for administrative (origem=2)"
            },
            {
                "field_path": "infoProcesso.obsProcTrab",
                "field_group": "process_info",
                "field_name": "Process Observations",
                "description": "Additional process observations",
                "required": False,
                "validation_type": "string",
                "max_length": 999,
                "xsd_type": "string"
            },
            
            # ideTrab fields
            {
                "field_path": "ideTrab.cpfTrab",
                "field_group": "worker_info",
                "field_name": "Worker CPF",
                "description": "Worker's CPF number",
                "required": True,
                "validation_type": "pattern",
                "validation_pattern": "^[0-9]{11}$",
                "xsd_type": "string",
                "business_rule": "Must be exactly 11 digits"
            },
            {
                "field_path": "ideTrab.nmTrab",
                "field_group": "worker_info",
                "field_name": "Worker Name",
                "description": "Worker's full name",
                "required": False,
                "validation_type": "string",
                "max_length": 70,
                "min_length": 2,
                "xsd_type": "string"
            },
            {
                "field_path": "ideTrab.dtNascto",
                "field_group": "worker_info",
                "field_name": "Birth Date",
                "description": "Worker's birth date",
                "required": False,
                "validation_type": "date",
                "xsd_type": "date"
            },
            {
                "field_path": "ideTrab.ideSeqTrab",
                "field_group": "worker_info",
                "field_name": "Sequential Worker Number",
                "description": "Sequential number when same CPF has multiple contracts",
                "required": False,
                "validation_type": "integer",
                "min_value": 1,
                "max_value": 999,
                "xsd_type": "int"
            },
            
            # Contract fields
            {
                "field_path": "ideTrab.infoContr.tpContr",
                "field_group": "contract_info",
                "field_name": "Contract Type",
                "description": "Type of employment contract",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
                "xsd_type": "string",
                "business_rule": "1=CLT, 2=Statutory, 3=Temporary, 4=Apprentice, 5=Special, 6=Rural, 7=Intern, 8=Cooperated, 9=Director"
            },
            {
                "field_path": "ideTrab.infoContr.indContr",
                "field_group": "contract_info",
                "field_name": "Contract in eSocial",
                "description": "Contract formalized in eSocial",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["S", "N"],
                "xsd_type": "string",
                "business_rule": "S=Yes, N=No"
            },
            {
                "field_path": "ideTrab.infoContr.codCateg",
                "field_group": "contract_info",
                "field_name": "Worker Category Code",
                "description": "Worker category according to eSocial table",
                "required": True,
                "validation_type": "integer",
                "min_value": 101,
                "max_value": 999,
                "xsd_type": "int"
            },
            {
                "field_path": "ideTrab.infoContr.dtInicio",
                "field_group": "contract_info",
                "field_name": "Contract Start Date",
                "description": "Contract/relationship start date",
                "required": True,
                "validation_type": "date",
                "xsd_type": "date"
            },
            {
                "field_path": "ideTrab.infoContr.dtFim",
                "field_group": "contract_info",
                "field_name": "Contract End Date",
                "description": "Contract/relationship end date",
                "required": False,
                "validation_type": "date",
                "xsd_type": "date"
            },
            {
                "field_path": "ideTrab.infoContr.matricula",
                "field_group": "contract_info",
                "field_name": "Registration Number",
                "description": "Worker registration/enrollment number",
                "required": False,
                "validation_type": "string",
                "max_length": 30,
                "xsd_type": "string"
            },
            
            # Establishment fields
            {
                "field_path": "ideTrab.infoContr.ideEstab.tpInsc",
                "field_group": "establishment_info",
                "field_name": "Establishment Inscription Type",
                "description": "Type of establishment inscription",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["1", "3", "4"],
                "xsd_type": "string",
                "business_rule": "1=CNPJ, 3=CAEPF, 4=CNO"
            },
            {
                "field_path": "ideTrab.infoContr.ideEstab.nrInsc",
                "field_group": "establishment_info",
                "field_name": "Establishment Inscription Number",
                "description": "Establishment inscription number",
                "required": True,
                "validation_type": "conditional_pattern",
                "validation_rules": [
                    {"condition": "ideEstab.tpInsc=1", "pattern": "^[0-9]{14}$"},
                    {"condition": "ideEstab.tpInsc=3", "pattern": "^[0-9]{12}$"},
                    {"condition": "ideEstab.tpInsc=4", "pattern": "^[0-9]{11}$"}
                ],
                "xsd_type": "string",
                "business_rule": "CNPJ (14), CAEPF (12), or CNO (11) digits based on tpInsc"
            },
            
            # Value information fields
            {
                "field_path": "ideTrab.infoContr.infoVlr.dtPgto",
                "field_group": "financial_info",
                "field_name": "Payment Date",
                "description": "Date of payment",
                "required": True,
                "validation_type": "date",
                "xsd_type": "date"
            },
            {
                "field_path": "ideTrab.infoContr.infoVlr.indReperc",
                "field_group": "financial_info",
                "field_name": "Repercussion Indicator",
                "description": "Repercussion on FGTS and Social Security",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["1", "2", "3", "4", "5"],
                "xsd_type": "string",
                "business_rule": "1=FGTS+SS, 2=FGTS only, 3=SS only, 4=None, 5=Special"
            },
            {
                "field_path": "ideTrab.infoContr.infoVlr.vrTotal",
                "field_group": "financial_info",
                "field_name": "Total Value",
                "description": "Total value in reais",
                "required": True,
                "validation_type": "decimal",
                "min_value": 0.01,
                "decimal_places": 2,
                "xsd_type": "decimal",
                "business_rule": "Must be positive with exactly 2 decimal places"
            },
            {
                "field_path": "ideTrab.infoContr.infoVlr.indenAbono",
                "field_group": "financial_info",
                "field_name": "Substitute Indemnity",
                "description": "Substitute indemnity for salary bonus",
                "required": True,
                "validation_type": "enum",
                "validation_values": ["S", "N"],
                "xsd_type": "string",
                "business_rule": "S=Yes, N=No"
            },
            
            # Period fields
            {
                "field_path": "ideTrab.infoContr.infoVlr.idePeriodo.perRef",
                "field_group": "period_info",
                "field_name": "Reference Period",
                "description": "Reference period for calculation",
                "required": True,
                "validation_type": "pattern",
                "validation_pattern": "^[0-9]{4}-[0-9]{2}$",
                "xsd_type": "string",
                "business_rule": "Format: YYYY-MM"
            }
        ]
        
        # Insert all field metadata
        if field_metadata:
            await collection.insert_many(field_metadata)
            logger.info(f"Inserted {len(field_metadata)} field metadata records")
        
    except Exception as e:
        logger.error(f"Error populating field metadata: {e}")
        raise

async def populate_s2500_validation_rules(collection):
    """Populate comprehensive S-2500 validation rules"""
    try:
        # Clear existing rules
        await collection.delete_many({})
        
        validation_rules = [
            {
                "rule_id": "S2500_001",
                "rule_type": "BUSINESS",
                "rule_name": "Event ID Uniqueness",
                "description": "Event ID must be unique across all events",
                "field_path": "event_id",
                "severity": "CRITICAL",
                "active": True,
                "validation_logic": "unique_across_collection",
                "error_message": "Event ID already exists in the system"
            },
            {
                "rule_id": "S2500_002",
                "rule_type": "BUSINESS",
                "rule_name": "Receipt Required for Rectification",
                "description": "Receipt number required when rectification indicator is 2",
                "field_path": "ideEvento.nrRecibo",
                "severity": "CRITICAL",
                "active": True,
                "validation_logic": "required_when",
                "condition": "ideEvento.indRetif = '2'",
                "error_message": "Receipt number is required for rectification events"
            },
            {
                "rule_id": "S2500_003",
                "rule_type": "BUSINESS",
                "rule_name": "CPF Format Validation",
                "description": "CPF must be exactly 11 digits",
                "field_path": "ideTrab.cpfTrab",
                "severity": "CRITICAL",
                "active": True,
                "validation_logic": "pattern_match",
                "pattern": "^[0-9]{11}$",
                "error_message": "CPF must contain exactly 11 numeric digits"
            },
            {
                "rule_id": "S2500_004",
                "rule_type": "BUSINESS",
                "rule_name": "Process Number Format",
                "description": "Process number format depends on origin",
                "field_path": "infoProcesso.nrProcTrab",
                "severity": "CRITICAL",
                "active": True,
                "validation_logic": "conditional_pattern",
                "conditions": [
                    {"if": "infoProcesso.origem = '1'", "pattern": "^[0-9]{20}$", "message": "Judicial process must have 20 digits"},
                    {"if": "infoProcesso.origem = '2'", "pattern": "^[0-9]{15}$", "message": "Administrative process must have 15 digits"}
                ]
            },
            {
                "rule_id": "S2500_005",
                "rule_type": "BUSINESS",
                "rule_name": "Contract Array Not Empty",
                "description": "At least one contract must be provided",
                "field_path": "ideTrab.infoContr",
                "severity": "CRITICAL",
                "active": True,
                "validation_logic": "array_min_length",
                "min_length": 1,
                "error_message": "At least one contract must be provided"
            },
            {
                "rule_id": "S2500_006",
                "rule_type": "BUSINESS",
                "rule_name": "Positive Value Required",
                "description": "Total value must be positive",
                "field_path": "ideTrab.infoContr.infoVlr.vrTotal",
                "severity": "CRITICAL",
                "active": True,
                "validation_logic": "minimum_value",
                "min_value": 0.01,
                "error_message": "Total value must be greater than zero"
            },
            {
                "rule_id": "S2500_007",
                "rule_type": "BUSINESS",
                "rule_name": "Date Sequence Validation",
                "description": "Contract end date must be after start date",
                "field_path": "ideTrab.infoContr.dtFim",
                "severity": "ERROR",
                "active": True,
                "validation_logic": "date_comparison",
                "compare_field": "ideTrab.infoContr.dtInicio",
                "comparison": "greater_than",
                "error_message": "Contract end date must be after start date"
            },
            {
                "rule_id": "S2500_008",
                "rule_type": "BUSINESS",
                "rule_name": "Category Code Range",
                "description": "Worker category code must be in valid range",
                "field_path": "ideTrab.infoContr.codCateg",
                "severity": "ERROR",
                "active": True,
                "validation_logic": "range_validation",
                "min_value": 101,
                "max_value": 999,
                "error_message": "Worker category code must be between 101 and 999"
            },
            {
                "rule_id": "S2500_009",
                "rule_type": "BUSINESS",
                "rule_name": "Period Format Validation",
                "description": "Reference period must be in YYYY-MM format",
                "field_path": "ideTrab.infoContr.infoVlr.idePeriodo.perRef",
                "severity": "ERROR",
                "active": True,
                "validation_logic": "pattern_match",
                "pattern": "^[0-9]{4}-[0-9]{2}$",
                "error_message": "Reference period must be in YYYY-MM format"
            },
            {
                "rule_id": "S2500_010",
                "rule_type": "BUSINESS",
                "rule_name": "Establishment Inscription Format",
                "description": "Establishment inscription format depends on type",
                "field_path": "ideTrab.infoContr.ideEstab.nrInsc",
                "severity": "CRITICAL",
                "active": True,
                "validation_logic": "conditional_pattern",
                "conditions": [
                    {"if": "ideEstab.tpInsc = '1'", "pattern": "^[0-9]{14}$", "message": "CNPJ must have 14 digits"},
                    {"if": "ideEstab.tpInsc = '3'", "pattern": "^[0-9]{12}$", "message": "CAEPF must have 12 digits"},
                    {"if": "ideEstab.tpInsc = '4'", "pattern": "^[0-9]{11}$", "message": "CNO must have 11 digits"}
                ]
            }
        ]
        
        # Insert all validation rules
        if validation_rules:
            await collection.insert_many(validation_rules)
            logger.info(f"Inserted {len(validation_rules)} validation rules")
        
    except Exception as e:
        logger.error(f"Error populating validation rules: {e}")
        raise

async def close_database():
    """Close database connections"""
    global _client, _async_client
    
    if _async_client:
        _async_client.close()
        _async_client = None
    
    if _client:
        _client.close()
        _client = None
    
    logger.info("Database connections closed")