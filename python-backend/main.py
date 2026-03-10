import logging
from datetime import date, datetime, timedelta
from typing import Optional, List
from decimal import Decimal, InvalidOperation
import os
import ntpath  # Para parsear caminhos Windows em containers Linux
import pytz
import time
import psutil  # type: ignore[import-untyped]

# Configure root logger once
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, status, Form, File, UploadFile
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session, joinedload, subqueryload
from jose import JWTError, jwt
from passlib.context import CryptContext

import models
import schemas
import calculation_logic
from database import SessionLocal, engine, Base, IS_SQLITE, IS_POSTGRES
from esocial.certificate_manager import CertificateManager
from esocial.certificate_extractor import CertificateExtractor
from esocial.procuracao_service import ProcuracaoService
from esocial.procuracao_lista_service import ProcuracaoListaService
from esocial.ecac_scraper_service import EcacScraperService
from services.correcao_auto100_service import CorrecaoAuto100Service
from services.correcao_autoparc_service import CorrecaoAutoParcService
from config import ESOCIAL_AMBIENTE, JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRATION_MINUTES

# --- Initial Setup ---
# Create all tables
Base.metadata.create_all(bind=engine)

# --- Lightweight schema migration (add missing columns) ---
def _ensure_columns():
    """Adiciona colunas que create_all nao cria em tabelas existentes.
    Compativel com SQLite e PostgreSQL."""
    from sqlalchemy import text, inspect as sa_inspect
    
    _migrations = [
        ("s2500_info_contr", "indUnic", "VARCHAR(1)"),
        ("s2500_ide_empregador", "ideResp_dtAdmRespDir", "VARCHAR(10)"),
        ("s2500_ide_empregador", "ideResp_matRespDir", "VARCHAR(30)"),
        ("s2500_info_contr", "mtvDesligTSV", "VARCHAR(2)"),
        ("s2500_info_contr", "sucessaoVinc_tpInsc", "VARCHAR(1)"),
        ("s2500_info_contr", "sucessaoVinc_nrInsc", "VARCHAR(14)"),
        ("s2500_info_contr", "sucessaoVinc_matricAnt", "VARCHAR(30)"),
        ("s2500_info_contr", "sucessaoVinc_dtAdm", "VARCHAR(10)"),
        ("s2500_info_contr", "infoTerm_dtTerm", "VARCHAR(10)"),
        ("s2500_info_contr", "infoTerm_mtvDesligTSV", "VARCHAR(2)"),
        ("s2500_info_contr", "observacoes", "TEXT"),
        ("s2500_info_contr", "mudCategAtiv", "TEXT"),
        ("s2500_info_contr", "unicContr", "TEXT"),
        ("s2500_ide_periodo", "infoInterm", "TEXT"),
    ]
    
    inspector = sa_inspect(engine)
    for table, column, col_type in _migrations:
        try:
            existing_cols = [c['name'] for c in inspector.get_columns(table)]
            if column not in existing_cols:
                with engine.begin() as conn:
                    conn.execute(text(f'ALTER TABLE "{table}" ADD COLUMN "{column}" {col_type}'))
                logging.info(f"Coluna {table}.{column} adicionada com sucesso.")
        except Exception:
            pass  # Coluna ja existe ou tabela nao existe

_ensure_columns()

app = FastAPI()

# --- Tracking de uptime do sistema ---
_APP_START_TIME = time.time()
_REQUEST_TIMES: list = []       # últimos N tempos de resposta (ms)
_REQUEST_ERRORS: int = 0        # total de requests com erro
_REQUEST_TOTAL: int = 0         # total de requests

# Middleware para coletar métricas de requests
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request as StarletteRequest

class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: StarletteRequest, call_next):
        global _REQUEST_ERRORS, _REQUEST_TOTAL
        start = time.time()
        try:
            response = await call_next(request)
            elapsed_ms = (time.time() - start) * 1000
            _REQUEST_TOTAL += 1
            _REQUEST_TIMES.append(elapsed_ms)
            # Manter apenas os últimos 500 tempos
            if len(_REQUEST_TIMES) > 500:
                _REQUEST_TIMES.pop(0)
            if response.status_code >= 400:
                _REQUEST_ERRORS += 1
            return response
        except Exception as exc:
            _REQUEST_TOTAL += 1
            _REQUEST_ERRORS += 1
            raise exc

app.add_middleware(MetricsMiddleware)

# --- Rotas Modulares ---
from routes.consulta_extra import router as consulta_extra_router
app.include_router(consulta_extra_router)

from routes_correcao import router as correcao_router
app.include_router(correcao_router)

from routers.relatorios import router as relatorios_router
app.include_router(relatorios_router)

# --- Status do Sistema ---
@app.get("/status")
async def system_status():
    """Retorna status do sistema"""
    db_type = "sqlite" if IS_SQLITE else "postgresql"
    return {
        "status": "ok",
        "databases": {
            db_type: {
                "status": "active",
                "usage": "S-2500 (Processos) + S-2501 (Tributos)"
            }
        },
        "mode": db_type
    }

# --- Versão / Changelog (servido a partir de changelog.json) ---
@app.get("/api/version")
async def get_version():
    """Retorna versão atual e changelog do sistema (fonte única de verdade)"""
    changelog_path = os.path.join(os.path.dirname(__file__), "changelog.json")
    try:
        with open(changelog_path, "r", encoding="utf-8") as f:
            import json as _json
            data = _json.load(f)
        return data
    except FileNotFoundError:
        return {"version": "0.0.0", "build_date": "unknown", "changelog": [], "category_meta": {}}
    except Exception as e:
        return {"error": str(e), "version": "0.0.0", "build_date": "unknown", "changelog": [], "category_meta": {}}

# --- Health Check (usado pelo dashboard de monitoramento) ---
@app.get("/health")
async def health_check():
    """Health check endpoint para o dashboard de monitoramento"""
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    overall = "ok" if db_ok else "degraded"
    return {
        "status": overall,
        "database": "ok" if db_ok else "error",
        "timestamp": datetime.now().isoformat()
    }

# --- Monitoramento (métricas reais) ---
@app.get("/monitor/stats")
async def monitor_stats():
    """Retorna metricas reais do sistema para o dashboard de monitoramento"""
    from sqlalchemy import text

    # 1. Uptime
    uptime_seconds = time.time() - _APP_START_TIME
    days = int(uptime_seconds // 86400)
    hours = int((uptime_seconds % 86400) // 3600)
    minutes = int((uptime_seconds % 3600) // 60)
    if days > 0:
        uptime_str = f"{days}d {hours}h {minutes}m"
    else:
        uptime_str = f"{hours}h {minutes}m"

    # 2. Tempo medio de resposta (ultimos requests)
    avg_response = round(sum(_REQUEST_TIMES) / len(_REQUEST_TIMES), 1) if _REQUEST_TIMES else 0

    # 3. Taxa de erro
    error_rate = round(_REQUEST_ERRORS / _REQUEST_TOTAL, 4) if _REQUEST_TOTAL > 0 else 0

    # 4. Tamanho do banco
    if IS_SQLITE:
        db_path = os.path.join(os.path.dirname(__file__), "s2501.db")
        try:
            db_size_bytes = os.path.getsize(db_path)
            db_size_mb = round(db_size_bytes / (1024 * 1024), 1)
        except Exception:
            db_size_mb = 0
    else:
        # PostgreSQL: query database size
        try:
            with engine.connect() as conn:
                result = conn.execute(text("SELECT pg_database_size(current_database())"))
                db_size_bytes = result.scalar()
                db_size_mb = round(db_size_bytes / (1024 * 1024), 1)
        except Exception:
            db_size_mb = 0

    # 5. Contagem de registros
    try:
        with engine.connect() as conn:
            total_processos = conn.execute(text("SELECT COUNT(*) FROM s2500_processos")).scalar() or 0
            total_trabalhadores = conn.execute(text("SELECT COUNT(*) FROM ide_trabs")).scalar() or 0
            total_calculos = conn.execute(text("SELECT COUNT(*) FROM calc_tribs")).scalar() or 0
            
            try:
                total_retornos = conn.execute(text("SELECT COUNT(*) FROM retorno_s5501")).scalar() or 0
            except Exception:
                total_retornos = 0
            
            try:
                total_certificados = conn.execute(text("SELECT COUNT(*) FROM certificados")).scalar() or 0
            except Exception:
                total_certificados = 0
            
            total_usuarios = conn.execute(text("SELECT COUNT(*) FROM users")).scalar() or 0
    except Exception as e:
        logger.error(f"Erro ao consultar contagens: {e}")
        total_processos = 0
        total_trabalhadores = 0
        total_calculos = 0
        total_retornos = 0
        total_certificados = 0
        total_usuarios = 0

    # 6. Performance (baseada no tempo médio de resposta)
    # < 100ms = 100%, 100-200ms = 90%, 200-500ms = 70%, >500ms = 50%
    if avg_response <= 0:
        performance = 100
    elif avg_response <= 100:
        performance = 100
    elif avg_response <= 200:
        performance = round(100 - (avg_response - 100) * 0.1, 1)
    elif avg_response <= 500:
        performance = round(90 - (avg_response - 200) * 0.067, 1)
    else:
        performance = max(30, round(70 - (avg_response - 500) * 0.04, 1))

    # 7. CPU e Memória do processo
    try:
        process = psutil.Process(os.getpid())
        memory_mb = round(process.memory_info().rss / (1024 * 1024), 1)
        cpu_percent = round(process.cpu_percent(interval=0.1), 1)
    except Exception:
        memory_mb = 0
        cpu_percent = 0

    db_type_label = "PostgreSQL (Supabase)" if IS_POSTGRES else "SQLite"

    return {
        "uptime": uptime_str,
        "uptimeSeconds": round(uptime_seconds),
        "avgResponseTime": avg_response,
        "errorRate": error_rate,
        "totalRequests": _REQUEST_TOTAL,
        "totalErrors": _REQUEST_ERRORS,
        "dbSizeMB": db_size_mb,
        "dbType": db_type_label,
        "performance": performance,
        "memoryMB": memory_mb,
        "cpuPercent": cpu_percent,
        "counts": {
            "processos": total_processos,
            "trabalhadores": total_trabalhadores,
            "calculos": total_calculos,
            "retornos": total_retornos,
            "certificados": total_certificados,
            "usuarios": total_usuarios
        },
        "lastUpdate": datetime.now().strftime("%H:%M:%S")
    }

# --- Scheduler S-5501 Automático ---
from scheduler_s5501 import iniciar_scheduler as iniciar_scheduler_s5501
from scheduler_s5501 import parar_scheduler as parar_scheduler_s5501
from scheduler_s5501 import status_scheduler as status_scheduler_s5501

# --- Scheduler S-2500 Automático ---
from scheduler_s2500 import iniciar_scheduler as iniciar_scheduler_s2500
from scheduler_s2500 import parar_scheduler as parar_scheduler_s2500
from scheduler_s2500 import status_scheduler as status_scheduler_s2500

# --- Scheduler de Tabelas eSocial (CBO, etc) ---
from scheduler_tabelas import (
    iniciar_scheduler_tabelas,
    parar_scheduler_tabelas,
    status_scheduler_tabelas,
    obter_logs_tabelas,
    forcar_atualizacao as forcar_atualizacao_tabelas,
)

# --- Scheduler de Tabelas FPAS/CNAE (Tabelas 4, 24, 51, 56) ---
from scheduler_tabelas_fpas_cnae import (
    iniciar_scheduler_fpas_cnae,
    parar_scheduler_fpas_cnae,
    status_scheduler_fpas_cnae,
    obter_logs_fpas_cnae,
    forcar_atualizacao_fpas_cnae,
)

@app.on_event("startup")
async def startup_event():
    """Iniciar schedulers e criar usuário admin padrão ao subir o backend"""
    # --- Criar usuário admin padrão se não existir ---
    db = SessionLocal()
    try:
        existing = db.query(models.User).filter(models.User.username == "Xande").first()
        if not existing:
            from passlib.context import CryptContext
            _pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
            admin_user = models.User(
                username="Xande",
                hashed_password=_pwd.hash("1234"),
                role=models.RoleEnum.admin,
                disabled=False,
                force_password_change=False,
            )
            db.add(admin_user)
            db.commit()
            logger.info("👤 Usuário admin 'Xande' criado automaticamente.")
        else:
            logger.info("👤 Usuário admin 'Xande' já existe.")
    except Exception as e:
        logger.error(f"Erro ao criar usuário admin padrão: {e}")
        db.rollback()
    finally:
        db.close()

    # Iniciar scheduler S-5501 (S-2501 retornos)
    iniciar_scheduler_s5501()
    
    # Iniciar scheduler S-2500 (S-2500 retornos)
    iniciar_scheduler_s2500()
    
    # Iniciar scheduler de tabelas eSocial (CBO mensal)
    iniciar_scheduler_tabelas()
    
    # Iniciar scheduler FPAS/CNAE (Tabelas 4, 24, 51, 56 - mensal)
    iniciar_scheduler_fpas_cnae()
    
    db_mode = "SQLite" if IS_SQLITE else "PostgreSQL (Supabase)"
    logger.info(f"✅ Sistema pronto! Modo: {db_mode}")

@app.on_event("shutdown")
async def shutdown_event():
    """Parar schedulers ao desligar o backend"""
    parar_scheduler_s5501()
    parar_scheduler_s2500()
    parar_scheduler_tabelas()
    parar_scheduler_fpas_cnae()

# --- Database Session Dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Security and Authentication ---

# CORS middleware
origins = [
    "https://realprev.com",
    "https://www.realprev.com",
    "http://realprev.com",
    "http://www.realprev.com",
    "http://localhost:3001",  # desenvolvimento local
    "http://localhost:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Password Hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT Settings (importado do config.py)
SECRET_KEY = JWT_SECRET_KEY
ALGORITHM = JWT_ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = JWT_EXPIRATION_MINUTES

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- Security Utility Functions ---

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# --- Database User Helpers ---

def get_user(db: Session, username: str):
    logging.info(f"get_user: Searching for username='{username}'")
    all_users = db.query(models.User).all()
    logging.info(f"get_user: Total users in DB: {len(all_users)}")
    for u in all_users:
        logging.info(f"  - User: '{u.username}' (id={u.id}, role={u.role})")
    
    user = db.query(models.User).filter(models.User.username == username).first()
    logging.info(f"get_user: Query result for '{username}': {user}")
    return user

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    logging.info(f"get_current_user: Received token prefix: {token[:20]}...")
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role_from_token: str = payload.get("role") # Extract role from token
        logging.info(f"JWT Payload: sub='{username}', role='{role_from_token}'") # Log JWT payload details
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except JWTError as e:
        logging.exception(f"get_current_user: JWTError during token decoding: {e}")
        raise credentials_exception
    
    user = get_user(db, username=token_data.username)
    if user is None:
        logging.warning(f"User '{token_data.username}' not found in database for token, raising credentials exception.")
        raise credentials_exception
    return user

async def get_current_active_user(current_user: models.User = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

async def check_password_change_required(current_user: models.User = Depends(get_current_active_user)):
    # Temporarily bypass password change requirement for testing
    return current_user

def get_current_user_with_role(required_roles: List[models.RoleEnum]):
    async def role_checker(current_user: models.User = Depends(check_password_change_required)):
        logging.info(f"Role Checker: User '{current_user.username}' has role '{current_user.role.value}'. Required roles: {[r.value for r in required_roles]}")
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted",
            )
        return current_user
    return role_checker

# --- General Helper Functions ---

def clean_currency(value: str) -> Decimal:
    if not isinstance(value, str) or not value.strip():
        logging.info(f"clean_currency input: '{value}' -> output: Decimal('0.00') (empty/invalid)")
        return Decimal("0.00")
    try:
        cleaned_value = value.replace(",", "")
        decimal_value = Decimal(cleaned_value)
        logging.info(f"clean_currency input: '{value}' -> cleaned: '{cleaned_value}' -> output: {decimal_value}")
        return decimal_value
    except (InvalidOperation, TypeError, AttributeError):
        logging.error(f"clean_currency input: '{value}' -> output: Decimal('0.00') (conversion error)")
        return Decimal("0.00")

def clean_date(value: str) -> Optional[date]:
    if not value or not isinstance(value, str):
        return None
    try:
        if '-' in value:
            parts = list(map(int, value.split('T')[0].split('-')))
            return date(parts[0], parts[1], parts[2])
        elif '/' in value:
            parts = list(map(int, value.split('/')))
            return date(parts[2], parts[1], parts[0])
        return None
    except (ValueError, TypeError, IndexError):
        logging.error(f"clean_date input: '{value}' -> output: None (parsing error)")
        return None

def get_changes_description(old_obj, new_data: dict, excluded_fields: set = None) -> str:
    """
    Compara um objeto ORM com novos dados e retorna uma descrição das alterações.
    """
    if excluded_fields is None:
        import models
    
    changes = []
    for key, new_value in new_data.items():
        if key in excluded_fields:
            continue
        if new_value is None:
            continue
        old_value = getattr(old_obj, key, None)
        if str(old_value) != str(new_value):
            changes.append(f"{key}: '{old_value}' → '{new_value}'")
    
    return "; ".join(changes) if changes else "Nenhuma alteração"

# --- Configuration Endpoint ---

@app.get("/api/config/ambiente")
async def obter_configuracao_ambiente(current_user: models.User = Depends(get_current_user)):
    """
    Retorna a configuração atual do ambiente eSocial
    Útil para verificar se está em homologação ou produção
    """
    from config import get_ambiente_info, SCHEDULER_INTERVAL_MINUTES, SCHEDULER_ALERT_DAYS
    
    info = get_ambiente_info()
    
    return {
        "ambiente": info['ambiente'],
        "tp_amb_xml": info['tp_amb'],
        "producao": info['producao'],
        "descricao": "Produção" if info['producao'] else "Homologação",
        "scheduler": {
            "intervalo_minutos": SCHEDULER_INTERVAL_MINUTES,
            "alerta_dias": SCHEDULER_ALERT_DAYS
        },
        "url_envio": info['urls']['envio'],
        "url_consulta": info['urls']['consulta']
    }

# --- Authentication Endpoints ---

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    logging.info(f"Login attempt - Username: '{form_data.username}'")
    
    user = get_user(db, form_data.username)
    if not user:
        logging.warning(f"Login failed - User not found: '{form_data.username}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    password_valid = verify_password(form_data.password, user.hashed_password)
    logging.info(f"Password verification for '{form_data.username}': {password_valid}")
    
    if not password_valid:
        logging.warning(f"Login failed - Invalid password for user: '{form_data.username}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    log_entry = models.UserLog(
        username=user.username, 
        action="login",
        description=f"Login realizado com sucesso - Perfil: {user.role.value}"
    )
    db.add(log_entry)
    db.commit()

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value}, expires_delta=access_token_expires
    )
    logging.info(f"Login successful for user '{user.username}'. Token created with role '{user.role.value}'.")
    return {"access_token": access_token, "token_type": "bearer", "force_password_change": user.force_password_change}

@app.post("/register", response_model=schemas.User)
async def register_user(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    db_user = get_user(db, username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = get_password_hash(password)
    db_user = models.User(username=username, hashed_password=hashed_password, role=models.RoleEnum.user)
    logging.info(f"User '{username}' registered with role '{models.RoleEnum.user.value}'.")
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Admin-only: create users with a chosen role
@app.post("/users", response_model=schemas.User)
async def create_user_with_role(
    user_data: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    existing = get_user(db, user_data.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = get_password_hash(user_data.password)
    db_user = models.User(username=user_data.username, hashed_password=hashed_password, role=user_data.role, force_password_change=True)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.put("/users/me/password")
async def change_password(
    password_data: schemas.PasswordChange,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    logging.info(f"Password change attempt for user: {current_user.username}")
    
    # Verify old password
    password_valid = verify_password(password_data.old_password, current_user.hashed_password)
    logging.info(f"Old password verification: {password_valid}")
    
    if not password_valid:
        logging.warning(f"Password change failed - incorrect old password for: {current_user.username}")
        raise HTTPException(status_code=400, detail="Senha atual incorreta")
    
    if password_data.old_password == password_data.new_password:
        logging.warning(f"Password change failed - new password same as old for: {current_user.username}")
        raise HTTPException(status_code=400, detail="Nova senha não pode ser igual à antiga")
    
    current_user.hashed_password = get_password_hash(password_data.new_password)
    current_user.force_password_change = False
    db.commit()
    logging.info(f"Password changed successfully for user: {current_user.username}")
    return {"message": "Password changed successfully"}

@app.get("/users/me/", response_model=schemas.User)
async def read_users_me(current_user: models.User = Depends(check_password_change_required)):
    return current_user

@app.get("/users/", response_model=List[schemas.User])
async def list_users(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    users = db.query(models.User).all()
    return users

@app.put("/users/{user_id}", response_model=schemas.User)
async def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Proteção: não permitir alteração de usuários admin
    if user.role == models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Usuários administradores não podem ser alterados")
    
    changes = []
    if user_update.username is not None:
        existing = db.query(models.User).filter(models.User.username == user_update.username, models.User.id != user_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Username já está em uso")
        if user.username != user_update.username:
            changes.append(f"username: '{user.username}' → '{user_update.username}'")
        user.username = user_update.username
    
    if user_update.role is not None:
        if user.role != user_update.role:
            changes.append(f"role: '{user.role.value}' → '{user_update.role.value}'")
        user.role = user_update.role
    
    if user_update.password is not None:
        changes.append("senha resetada")
        user.hashed_password = get_password_hash(user_update.password)
        user.force_password_change = True
    
    db.commit()
    db.refresh(user)
    
    # Log de auditoria
    changes_desc = "; ".join(changes) if changes else "Nenhuma alteração"
    log_entry = models.UserLog(
        username=current_user.username,
        action="edit",
        description=f"Usuário '{user.username}' (ID {user_id}) atualizado. Alterações: {changes_desc}"
    )
    db.add(log_entry)
    db.commit()
    
    return user

@app.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Proteção: não permitir exclusão de usuários admin
    if user.role == models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Usuários administradores não podem ser excluídos")
    
    # Proteção: não permitir que o usuário exclua a si mesmo
    if user.id == current_user.id:
        raise HTTPException(status_code=403, detail="Você não pode excluir sua própria conta")
    
    db.delete(user)
    db.commit()
    return {"message": f"Usuário '{user.username}' excluído com sucesso"}

# --- Application Endpoints ---

@app.get("/tabcrprev/", response_model=List[schemas.TabCRPrev])
def read_tabcrprev(db: Session = Depends(get_db)):
    return db.query(models.tabCRPrev).all()

@app.get("/tipodepen/")
def read_tipodepen(db: Session = Depends(get_db)):
    tipos = db.query(models.TipoDepen).all()
    content = [
        {"id": tipo.id, "codigo": tipo.codigo, "descricao": tipo.descricao}
        for tipo in tipos
    ]
    return JSONResponse(content=content)

@app.get("/api/fae/", response_model=List[schemas.Fae])
def read_fae_list(db: Session = Depends(get_db)):
    return db.query(models.Fae).all()

@app.get("/workers/")
def get_workers_list(db: Session = Depends(get_db)):
    """
    Returns a JSON object with a `workers` array containing all worker CPFs.
    This makes the response shape explicit for the frontend and easier to extend.
    """
    workers = db.query(models.IdeTrab.cpfTrab).order_by(models.IdeTrab.cpfTrab).all()
    # The query returns a list of tuples, so we need to flatten it
    cpf_list = [worker[0] for worker in workers]
    return JSONResponse(content={"workers": cpf_list})


def _calcular_correcoes_background(
    evt_cont_proc_id: int,
    cleaned_cpf: str,
    nr_proc_trab: str
):
    """Executa cálculos de correção monetária em background (fora da request HTTP).
    
    Cria sua própria sessão SQLAlchemy, pois a sessão da request já foi encerrada.
    """
    from database import SessionLocal
    db_bg = SessionLocal()
    try:
        logging.info(f"🔄 [BG] Iniciando cálculo automático de correção monetária para CPF: {cleaned_cpf}")
        
        # 1. Calcular correção automática 100%
        try:
            service_auto100 = CorrecaoAuto100Service(session=db_bg)
            resultado_auto100 = service_auto100.calcular_auto100_processo(
                evt_cont_proc_id=evt_cont_proc_id,
                aplicar_multa=False,
                forcar_recalculo=True
            )
            logging.info(f"✅ [BG] Correção Auto 100% calculada: R$ {resultado_auto100.total_atualizado} ({resultado_auto100.total_tributos} tributos)")
        except Exception as e100:
            logging.error(f"⚠️ [BG] Erro ao calcular correção Auto 100%: {e100}", exc_info=True)
        
        # 2. Calcular correção de parcelamento (se houver parcelamentos)
        parcelas = db_bg.query(models.parcelamento).filter(
            models.parcelamento.cpf == cleaned_cpf
        ).all()
        
        if parcelas and nr_proc_trab:
            data_pagamento = datetime.now().date()
            parcelas_calculadas = 0
            
            for parcela in parcelas:
                try:
                    CorrecaoAutoParcService.calcular_autoparc_processo(
                        db=db_bg,
                        parcela=parcela.parcela,
                        mesano_pagto=parcela.mesano_pagto,
                        cpf=cleaned_cpf,
                        proceso=nr_proc_trab,
                        periodo=parcela.periodo,
                        data_pagamento=data_pagamento,
                        forcar_recalculo=True
                    )
                    parcelas_calculadas += 1
                except Exception as epar:
                    logging.error(f"⚠️ [BG] Erro parcela {parcela.parcela}: {epar}")
                    continue
            
            logging.info(f"✅ [BG] Correção Parcelamento: {parcelas_calculadas}/{len(parcelas)} parcelas calculadas")
        elif not parcelas:
            logging.info("ℹ️ [BG] Sem parcelamentos para calcular correção")
        
        logging.info(f"✅ [BG] Cálculo automático de correção concluído para CPF: {cleaned_cpf}")
    except Exception as ecorr:
        logging.error(f"❌ [BG] Erro no cálculo automático de correção: {ecorr}", exc_info=True)
    finally:
        db_bg.close()


@app.post("/evtcontproc/", response_model=schemas.IdeTrab)
def create_evtcontproc(data: schemas.S2501Create, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))):
    cleaned_cpf = "".join(filter(str.isdigit, data.ideTrab.cpfTrab))
    if not cleaned_cpf:
        raise HTTPException(status_code=400, detail="Invalid CPF provided")

    try:
        # Primeiro, carregar o trabalhador e capturar valores antigos ANTES de qualquer modificação
        db_ide_trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cleaned_cpf).first()
        is_new_record = False
        old_values = {}
        old_dependents = []
        old_deductions = []
        old_calc_tribs = []
        
        # Capturar valores antigos do empregador ANTES de atualizar
        db_empregador_old = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.nrinsc == data.ideEmpregador.nrinsc).first()
        if db_empregador_old and db_ide_trab:
            old_values['nrinsc'] = db_empregador_old.nrinsc
            old_values['codCNAE'] = db_empregador_old.codCNAE
            old_values['natJur'] = db_empregador_old.natJur
        
        if not db_ide_trab:
            is_new_record = True
        else:
            # Capturar valores antigos para comparação
            old_values['observacao'] = db_ide_trab.observacao
            if db_ide_trab.evtContProc:
                old_values['tpProc'] = db_ide_trab.evtContProc.tpProc
                old_values['nrProcTrab'] = db_ide_trab.evtContProc.ideProc.nrProc if db_ide_trab.evtContProc.ideProc else None
                old_values['perApurPgto'] = db_ide_trab.evtContProc.perApurPgto
                old_values['ideSeqProc'] = db_ide_trab.evtContProc.ideSeqProc
                old_values['obs'] = db_ide_trab.evtContProc.obs
                old_values['perprocini'] = db_ide_trab.evtContProc.perprocini
                old_values['perprocfim'] = db_ide_trab.evtContProc.perprocfim
            
            # Capturar cálculos de tributos antigos
            for calc in db_ide_trab.calcTribs:
                old_calc_tribs.append({
                    'perRef': calc.perRef,
                    'vrBcCpMensal': str(calc.vrBcCpMensal) if calc.vrBcCpMensal else '',
                    'vrinss': str(calc.vrinss) if calc.vrinss else '',
                    'vrBcCp13': str(calc.vrBcCp13) if calc.vrBcCp13 else '',
                    'vrinss13': str(calc.vrinss13) if calc.vrinss13 else ''
                })
            
            # Capturar dependentes antigos
            if db_ide_trab.infoIRComplem:
                for dep in db_ide_trab.infoIRComplem.infoDep:
                    old_dependents.append({
                        'cpfDep': dep.cpfDep,
                        'nome': dep.nome,
                        'tpDep': dep.tpDep,
                        'dtNascto': str(dep.dtNascto) if dep.dtNascto else None
                    })
            
            # Capturar deduções antigas (dedDepen e penAlim)
            for info_cr in db_ide_trab.infoCRIRRFs:
                if info_cr.dedDepen:
                    old_deductions.append({
                        'tipo': 'Dedução Dependente',
                        'cpfDep': info_cr.dedDepen.cpfDep,
                        'valor': str(info_cr.dedDepen.vlrDeducao) if info_cr.dedDepen.vlrDeducao else '0'
                    })
                if info_cr.penAlim:
                    old_deductions.append({
                        'tipo': 'Pensão Alimentícia',
                        'cpfDep': info_cr.penAlim.cpfDep,
                        'valor': str(info_cr.penAlim.vlrPensao) if info_cr.penAlim.vlrPensao else '0'
                    })
        
        # Agora atualizar/criar o empregador
        db_empregador = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.nrinsc == data.ideEmpregador.nrinsc).first()
        # Excluir campos que não existem no modelo
        empregador_data = {k: v for k, v in data.ideEmpregador.dict().items() if k not in ('setor',)}
        if not db_empregador:
            db_empregador = models.IdeEmpregador(**empregador_data)
            db.add(db_empregador)
        else:
            for key, value in empregador_data.items():
                setattr(db_empregador, key, value)
        
        db.flush()

        # Consultar Simples Nacional automaticamente se for CNPJ e ainda não foi consultado
        # tplnsc == 1 significa CNPJ (pode vir como int ou string)
        is_cnpj = str(data.ideEmpregador.tplnsc) == "1"
        if is_cnpj and db_empregador.optante_simples is None:
            try:
                from services.serpro_service import SerproSimplesCAEPFService
                import asyncio
                import json as _json
                
                cnpj_clean = "".join(c for c in data.ideEmpregador.nrinsc if c.isdigit())
                logging.info(f"S-2501: Consultando Simples Nacional automaticamente para CNPJ {cnpj_clean}...")
                
                # Tentar cache SQLite primeiro
                simples_data = None
                try:
                    cached = db.query(models.SerproCacheSimples).filter(
                        models.SerproCacheSimples.cnpj == cnpj_clean,
                        models.SerproCacheSimples.expires_at > datetime.utcnow()
                    ).first()
                    if cached and cached.data:
                        simples_data = _json.loads(cached.data)
                        logging.info(f"S-2501 Simples Nacional {cnpj_clean}: CACHE HIT")
                except Exception as cache_err:
                    logging.warning(f"Cache error: {cache_err}")
                
                # Se nao tem cache, consultar API SERPRO
                if simples_data is None:
                    try:
                        service = SerproSimplesCAEPFService()
                        # Executar async em contexto sync
                        loop = asyncio.new_event_loop()
                        simples_data = loop.run_until_complete(service.consultar_simples(cnpj_clean))
                        loop.close()
                        
                        # Salvar no cache SQLite
                        if simples_data and not simples_data.get("erro"):
                            try:
                                existing = db.query(models.SerproCacheSimples).filter(
                                    models.SerproCacheSimples.cnpj == cnpj_clean
                                ).first()
                                if existing:
                                    existing.data = _json.dumps(simples_data)
                                    existing.cached_at = datetime.utcnow()
                                    existing.expires_at = datetime.utcnow() + timedelta(days=90)
                                    existing.cached_by = current_user.username
                                else:
                                    new_cache = models.SerproCacheSimples(
                                        cnpj=cnpj_clean,
                                        data=_json.dumps(simples_data),
                                        cached_at=datetime.utcnow(),
                                        expires_at=datetime.utcnow() + timedelta(days=90),
                                        cached_by=current_user.username
                                    )
                                    db.add(new_cache)
                                db.commit()
                                logging.info(f"S-2501 Simples Nacional {cnpj_clean}: SALVO NO CACHE SQLite")
                            except Exception as cache_err:
                                logging.warning(f"Erro ao salvar cache: {cache_err}")
                    except Exception as api_err:
                        logging.warning(f"Erro ao consultar Simples Nacional API: {api_err}")
                
                # Atualizar registro do empregador com dados de Simples Nacional
                if simples_data and not simples_data.get("erro"):
                    db_empregador.optante_simples = simples_data.get("optante_simples", False)
                    db_empregador.optante_mei = simples_data.get("optante_mei", False)
                    db_empregador.data_opcao_simples = simples_data.get("data_opcao_simples")
                    db_empregador.data_opcao_mei = simples_data.get("data_opcao_mei")
                    db_empregador.simples_consultado_em = datetime.utcnow()
                    # Salvar razao social se veio da consulta
                    if simples_data.get("razao_social"):
                        db_empregador.razao_social = simples_data.get("razao_social")
                    logging.info(f"S-2501: Simples Nacional salvo para {cnpj_clean} - Optante: {db_empregador.optante_simples}, MEI: {db_empregador.optante_mei}")
            except Exception as simples_err:
                logging.warning(f"Erro ao consultar/salvar Simples Nacional: {simples_err}")
                # Nao bloqueia o salvamento principal

        # Criar trabalhador se for novo
        if not db_ide_trab:
            db_ide_trab = models.IdeTrab(cpfTrab=cleaned_cpf)
            db.add(db_ide_trab)
        
        # Preservar o nome (observacao) se já existir e o novo valor estiver vazio
        if data.ideTrab.observacao:
            db_ide_trab.observacao = data.ideTrab.observacao
        db_ide_trab.has_installment = data.ideTrab.has_installment
        db_ide_trab.installment_type = data.ideTrab.installment_type
        db_ide_trab.num_installments = data.ideTrab.num_installments
        db_ide_trab.manual_entry_mode = data.ideTrab.manual_entry_mode

        # Accept gilrat_adjustments either as a dict (year->value) or as a list of { ano, percentual }
        raw_adjustments = getattr(data, 'gilrat_adjustments', None)
        adjustments_map = {}
        if raw_adjustments:
            try:
                if isinstance(raw_adjustments, dict):
                    adjustments_map = {str(k): str(v) for k, v in raw_adjustments.items()}
                elif isinstance(raw_adjustments, list):
                    for item in raw_adjustments:
                        if not item:
                            continue
                        if isinstance(item, dict):
                            ano = item.get('ano')
                            perc = item.get('percentual')
                            if ano is None:
                                continue
                            adjustments_map[str(int(ano))] = str(perc)
                        else:
                            # skip unknown list items
                            continue
            except Exception as e:
                logging.error(f"Error normalizing gilrat_adjustments payload: {e}")

        for year_str, percentual_str in adjustments_map.items():
            try:
                year = int(year_str)
                percentual = Decimal(str(percentual_str).replace(',', '.'))
                ajuste_gilrat = db.query(models.AjusteGilrat).filter_by(ano=year, cpffuncionario=cleaned_cpf).first()
                if ajuste_gilrat:
                    ajuste_gilrat.percentual = percentual
                else:
                    new_ajuste = models.AjusteGilrat(ano=year, cpffuncionario=cleaned_cpf, percentual=percentual)
                    db.add(new_ajuste)
                logging.info(f"GILRAT Adjustment saved/updated for CPF {cleaned_cpf}, Year {year}: {percentual}")
            except (ValueError, InvalidOperation) as e:
                logging.error(f"Error processing GILRAT adjustment for year {year_str}, value {percentual_str}: {e}")

        if db_ide_trab.evtContProc:
             evt_data = data.evtContProc.dict()
             for key, value in evt_data.items():
                 setattr(db_ide_trab.evtContProc, key, value)
             db_ide_trab.evtContProc.ideEmpregador = db_empregador
        else:
            db_ide_proc = models.IdeProc(nrProc=data.evtContProc.nrProcTrab, tpProc=int(data.evtContProc.tpProc) if data.evtContProc.tpProc else 0)
            db_ide_evento = models.IdeEvento()
            db_evt_cont_proc = models.EvtContProc(**data.evtContProc.dict(), ideEmpregador=db_empregador, ideProc=db_ide_proc, ideEvento=db_ide_evento)
            db_ide_trab.evtContProc = db_evt_cont_proc
        
        # Limpar CalcTrib e InfoCRContrib explicitamente
        calc_trib_ids = [calc.id for calc in db.query(models.CalcTrib).filter(models.CalcTrib.ide_trab_id == db_ide_trab.id).all()]
        if calc_trib_ids:
            db.query(models.InfoCRContrib).filter(models.InfoCRContrib.calc_trib_id.in_(calc_trib_ids)).delete(synchronize_session=False)
        db.query(models.CalcTrib).filter(models.CalcTrib.ide_trab_id == db_ide_trab.id).delete(synchronize_session=False)
        
        logging.info(f"Starting to process {len(data.calculoTributos)} calculation periods for saving.")
        for i, calc_data in enumerate(data.calculoTributos):
            logging.info(f"Saving period {i+1}/{len(data.calculoTributos)}: {calc_data.perRef}")
            db_calc = models.CalcTrib(
                perRef=calc_data.perRef, 
                vrBcCpMensal=clean_currency(calc_data.vrBcCpMensal), 
                vrinss=clean_currency(calc_data.vrinss), 
                vrBcCp13=clean_currency(calc_data.vrBcCp13), 
                vrinss13=clean_currency(calc_data.vrinss13)
            )
            logging.info(f"[DEBUG] Período {calc_data.perRef}: infoCRContrib tem {len(calc_data.infoCRContrib) if calc_data.infoCRContrib else 0} itens")
            for contrib_data in calc_data.infoCRContrib:
                if contrib_data.tpCR:
                    logging.info(f"[DEBUG]   Adicionando contribuição: tpCR={contrib_data.tpCR}, vrCR={contrib_data.vrCR}, descrRec={contrib_data.descrRec}")
                    db_calc.infoCRContrib.append(models.InfoCRContrib(tpCR=int(contrib_data.tpCR), vrCR=clean_currency(contrib_data.vrCR), descrRec=contrib_data.descrRec))
            db_ide_trab.calcTribs.append(db_calc)
        logging.info("Finished processing all calculation periods for saving.")

        # Limpar InfoCRIRRF e todas as tabelas relacionadas explicitamente
        # Primeiro, pegar os IDs de InfoCRIRRF para limpar as tabelas filhas
        info_crirrf_ids = [crirrf.id for crirrf in db.query(models.InfoCRIRRF).filter(models.InfoCRIRRF.ide_trab_id == db_ide_trab.id).all()]
        
        if info_crirrf_ids:
            # Limpar InfoRRA e suas tabelas relacionadas
            info_rra_ids = [rra.id for rra in db.query(models.InfoRRA).filter(models.InfoRRA.info_crirrf_id.in_(info_crirrf_ids)).all()]
            if info_rra_ids:
                db.query(models.DespProcJud).filter(models.DespProcJud.info_rra_id.in_(info_rra_ids)).delete(synchronize_session=False)
                db.query(models.IdeAdv).filter(models.IdeAdv.info_rra_id.in_(info_rra_ids)).delete(synchronize_session=False)
                db.query(models.InfoRRA).filter(models.InfoRRA.info_crirrf_id.in_(info_crirrf_ids)).delete(synchronize_session=False)
            
            # Limpar InfoIR e suas tabelas relacionadas
            info_ir_ids = [ir.id for ir in db.query(models.InfoIR).filter(models.InfoIR.info_crirrf_id.in_(info_crirrf_ids)).all()]
            if info_ir_ids:
                db.query(models.RendIsen0561).filter(models.RendIsen0561.info_ir_id.in_(info_ir_ids)).delete(synchronize_session=False)
                db.query(models.InfoIR).filter(models.InfoIR.info_crirrf_id.in_(info_crirrf_ids)).delete(synchronize_session=False)
            
            # Limpar InfoProcRet e suas tabelas relacionadas
            info_proc_ret_ids = [proc.id for proc in db.query(models.InfoProcRet).filter(models.InfoProcRet.info_crirrf_id.in_(info_crirrf_ids)).all()]
            if info_proc_ret_ids:
                info_valores_ids = [val.id for val in db.query(models.InfoValores).filter(models.InfoValores.info_proc_ret_id.in_(info_proc_ret_ids)).all()]
                if info_valores_ids:
                    ded_susp_ids = [ded.id for ded in db.query(models.DedSusp).filter(models.DedSusp.info_valores_id.in_(info_valores_ids)).all()]
                    if ded_susp_ids:
                        db.query(models.BenefPen).filter(models.BenefPen.ded_susp_id.in_(ded_susp_ids)).delete(synchronize_session=False)
                        db.query(models.DedSusp).filter(models.DedSusp.info_valores_id.in_(info_valores_ids)).delete(synchronize_session=False)
                    db.query(models.InfoValores).filter(models.InfoValores.info_proc_ret_id.in_(info_proc_ret_ids)).delete(synchronize_session=False)
                db.query(models.InfoProcRet).filter(models.InfoProcRet.info_crirrf_id.in_(info_crirrf_ids)).delete(synchronize_session=False)
            
            # Limpar DedDepen e PenAlim
            db.query(models.DedDepen).filter(models.DedDepen.info_crirrf_id.in_(info_crirrf_ids)).delete(synchronize_session=False)
            db.query(models.PenAlim).filter(models.PenAlim.info_crirrf_id.in_(info_crirrf_ids)).delete(synchronize_session=False)
            
            # Finalmente, limpar InfoCRIRRF
            db.query(models.InfoCRIRRF).filter(models.InfoCRIRRF.ide_trab_id == db_ide_trab.id).delete(synchronize_session=False)
        
        db.flush()
        
        # Processar infoCRIRRF - pode ser um objeto único ou uma lista
        info_crirrf_list = []
        if data.infoCRIRRF:
            if isinstance(data.infoCRIRRF, list):
                info_crirrf_list = data.infoCRIRRF
            else:
                info_crirrf_list = [data.infoCRIRRF]
        
        for crirrf_data in info_crirrf_list:
            if not crirrf_data.tpCR:
                continue
                
            # Main InfoCRIRRF object
            db_info_crirrf = models.InfoCRIRRF(
                tpCR=int(crirrf_data.tpCR),
                vrCR=clean_currency(crirrf_data.vrCR),
                vrCR13=clean_currency(crirrf_data.vrCR13)
            )

            # Nested InfoIR
            if crirrf_data.infoIR:
                info_ir_data = crirrf_data.infoIR
                db_info_ir = models.InfoIR(
                    vrRendTrib=clean_currency(info_ir_data.vrRendTrib),
                    vrRendTrib13=clean_currency(info_ir_data.vrRendTrib13),
                    vrRendMoleGrave=clean_currency(info_ir_data.vrRendMoleGrave),
                    vrRendMoleGrave13=clean_currency(info_ir_data.vrRendMoleGrave13),
                    vrRendIsen65=clean_currency(info_ir_data.vrRendIsen65),
                    vrRendIsen65Dec=clean_currency(info_ir_data.vrRendIsen65Dec),
                    vrJurosMora=clean_currency(info_ir_data.vrJurosMora),
                    vrJurosMora13=clean_currency(info_ir_data.vrJurosMora13),
                    vlrRendIsenNTrib=clean_currency(info_ir_data.vlrRendIsenNTrib),
                    descRedimentolsenNTrib=info_ir_data.descRedimentolsenNTrib,
                    vrPrevOficial=clean_currency(info_ir_data.vrPrevOficial),
                    vrPrevOficial13=clean_currency(info_ir_data.vrPrevOficial13)
                )
                if info_ir_data.rendIsen0561:
                    rend_data = info_ir_data.rendIsen0561
                    db_info_ir.rendIsen0561 = models.RendIsen0561(
                        vlrDiarias=clean_currency(rend_data.vlrDiarias),
                        vlrAjudaCusto=clean_currency(rend_data.vlrAjudaCusto),
                        vlrindResContrato=clean_currency(rend_data.vlrindResContrato),
                        vlrAbonoPec=clean_currency(rend_data.vlrAbonoPec),
                        vlrAuxMoradia=clean_currency(rend_data.vlrAuxMoradia)
                    )
                db_info_crirrf.infoIR = db_info_ir

            # Nested InfoRRA
            if crirrf_data.infoRRA:
                info_rra_data = crirrf_data.infoRRA
                db_info_rra = models.InfoRRA(
                    descRRA=info_rra_data.descRRA,
                    qtdMesesRRA=int(info_rra_data.qtdMesesRRA) if info_rra_data.qtdMesesRRA else None
                )
                if info_rra_data.despProcJud:
                    desp_data = info_rra_data.despProcJud
                    db_info_rra.despProcJud = models.DespProcJud(
                        vlrDespCustas=clean_currency(desp_data.vlrDespCustas),
                        vlrDespAdvogados=clean_currency(desp_data.vlrDespAdvogados)
                    )
                for adv_data in info_rra_data.ideAdv:
                    db_info_rra.ideAdv.append(models.IdeAdv(
                        tplnsc=int(adv_data.tplnsc),
                        nrlnsc=adv_data.nrlnsc,
                        vlrAdv=clean_currency(adv_data.vlrAdv)
                    ))
                db_info_crirrf.infoRRA = db_info_rra

            # Nested DedDepen
            if crirrf_data.dedDepen and crirrf_data.dedDepen.cpfDep:
                ded_depen_data = crirrf_data.dedDepen
                db_info_crirrf.dedDepen = models.DedDepen(
                    tpRend=int(ded_depen_data.tpRend),
                    cpfDep=ded_depen_data.cpfDep,
                    vlrDeducao=clean_currency(ded_depen_data.vlrDeducao)
                )
            
            # Nested PenAlim
            if crirrf_data.penAlim and crirrf_data.penAlim.cpfDep:
                pen_alim_data = crirrf_data.penAlim
                db_info_crirrf.penAlim = models.PenAlim(
                    tpRend=int(pen_alim_data.tpRend),
                    cpfDep=pen_alim_data.cpfDep,
                    vlrPensao=clean_currency(pen_alim_data.vlrPensao)
                )

            # Nested InfoProcRet
            if crirrf_data.infoProcRet and crirrf_data.infoProcRet.nrProcRet:
                proc_ret_data = crirrf_data.infoProcRet
                db_proc_ret = models.InfoProcRet(
                    tpProcRet=int(proc_ret_data.tpProcRet),
                    nrProcRet=proc_ret_data.nrProcRet,
                    codSusp=proc_ret_data.codSusp if proc_ret_data.codSusp else None
                )
                if proc_ret_data.infoValores:
                    valores_data = proc_ret_data.infoValores
                    db_valores = models.InfoValores(
                        indApuracao=int(valores_data.indApuracao),
                        vlrNRetido=clean_currency(valores_data.vlrNRetido),
                        vlrDepJud=clean_currency(valores_data.vlrDepJud),
                        vlrCmpAnoCal=clean_currency(valores_data.vlrCmpAnoCal),
                        vlrCmpAnoAnt=clean_currency(valores_data.vlrCmpAnoAnt),
                        vlrRendSusp=clean_currency(valores_data.vlrRendSusp)
                    )
                    for ded_susp_data in valores_data.dedSusp:
                        db_ded_susp = models.DedSusp(
                            indTpDeducao=int(ded_susp_data.indTpDeducao),
                            vlrDedSusp=clean_currency(ded_susp_data.vlrDedSusp)
                        )
                        for benef_pen_data in ded_susp_data.benefPen:
                            db_ded_susp.benefPen.append(models.BenefPen(
                                cpfDep=benef_pen_data.cpfDep,
                                vlrDepenSusp=clean_currency(benef_pen_data.vlrDepenSusp)
                            ))
                        db_valores.dedSusp.append(db_ded_susp)
                    db_proc_ret.infoValores = db_valores
                db_info_crirrf.infoProcRet = db_proc_ret

            db_ide_trab.infoCRIRRFs.append(db_info_crirrf)

        # Limpar InfoIRComplem e InfoDep explicitamente
        info_ir_complem_ids = [complem.id for complem in db.query(models.InfoIRComplem).filter(models.InfoIRComplem.ide_trab_id == db_ide_trab.id).all()]
        if info_ir_complem_ids:
            db.query(models.InfoDep).filter(models.InfoDep.info_ir_complem_id.in_(info_ir_complem_ids)).delete(synchronize_session=False)
        db.query(models.InfoIRComplem).filter(models.InfoIRComplem.ide_trab_id == db_ide_trab.id).delete(synchronize_session=False)
        
        if data.infoIRComplem:
            db_info_ir_complem = models.InfoIRComplem(dtLaudo=clean_date(data.infoIRComplem.dtLaudo))
            db_ide_trab.infoIRComplem = db_info_ir_complem
            for dep_data in data.infoIRComplem.infoDep:
                if dep_data.cpfDep:
                    db_dep = models.InfoDep(
                        cpfDep=dep_data.cpfDep, dtNascto=clean_date(dep_data.dtNascto),
                        nome=dep_data.nome, depIRRF=dep_data.depIRRF,
                        tpDep=dep_data.tpDep, descrDep=dep_data.descrDep
                    )
                    db_info_ir_complem.infoDep.append(db_dep)
        
        process_nr = db_ide_trab.evtContProc.ideProc.nrProc if db_ide_trab.evtContProc and db_ide_trab.evtContProc.ideProc else None
        
        if process_nr:
            db.query(models.ResultCalc).filter(models.ResultCalc.cpf == cleaned_cpf, models.ResultCalc.proceso == process_nr).delete(synchronize_session=False)
            logging.info(f"Cleared existing ResultCalc for CPF {cleaned_cpf} and process {process_nr}.")
            db.query(models.parcelamento).filter(models.parcelamento.cpf == cleaned_cpf, models.parcelamento.proceso == process_nr).delete(synchronize_session=False)
            logging.info(f"Cleared existing Parcelamento for CPF {cleaned_cpf} and process {process_nr}.")

            if data.result_calcs:
                for result_data in data.result_calcs:
                    db_result = models.ResultCalc(**result_data.model_dump())
                    db_result.cpf = cleaned_cpf
                    db.add(db_result)
                logging.info(f"Added {len(data.result_calcs)} ResultCalc records.")

            if data.parcelamentos:
                for parcela_data in data.parcelamentos:
                    db_parcela = models.parcelamento(**parcela_data.model_dump())
                    db_parcela.cpf = cleaned_cpf
                    db.add(db_parcela)

                logging.info(f"Added {len(data.parcelamentos)} Parcelamento records.")

        db.commit()
        db.refresh(db_ide_trab)
        
        # Função auxiliar para normalizar valores (tratar None e string vazia como iguais)
        def normalize_value(val):
            if val is None or val == '' or val == 'None':
                return ''
            return str(val).strip()
        
        # Log de auditoria com detalhes das alterações
        if is_new_record:
            log_entry = models.UserLog(
                username=current_user.username,
                action="create",
                description=f"Cadastro criado para CPF: {cleaned_cpf}"
            )
        else:
            changes = []
            
            # Comparar observação
            old_obs = normalize_value(old_values.get('observacao'))
            new_obs = normalize_value(data.ideTrab.observacao)
            if old_obs != new_obs:
                changes.append(f"observacao: '{old_obs}' → '{new_obs}'")
            
            # Comparar dados do processo
            if data.evtContProc:
                old_tp = normalize_value(old_values.get('tpProc'))
                new_tp = normalize_value(data.evtContProc.tpProc)
                if old_tp != new_tp:
                    changes.append(f"tpProc: '{old_tp}' → '{new_tp}'")
                    
                old_nr = normalize_value(old_values.get('nrProcTrab'))
                new_nr = normalize_value(data.evtContProc.nrProcTrab)
                if old_nr != new_nr:
                    changes.append(f"nrProcTrab: '{old_nr}' → '{new_nr}'")
                    
                old_per = normalize_value(old_values.get('perApurPgto'))
                new_per = normalize_value(data.evtContProc.perApurPgto)
                if old_per != new_per:
                    changes.append(f"perApurPgto: '{old_per}' → '{new_per}'")
                    
                old_seq = normalize_value(old_values.get('ideSeqProc'))
                new_seq = normalize_value(data.evtContProc.ideSeqProc)
                if old_seq != new_seq:
                    changes.append(f"ideSeqProc: '{old_seq}' → '{new_seq}'")
                    
                old_obs_proc = normalize_value(old_values.get('obs'))
                new_obs_proc = normalize_value(data.evtContProc.obs)
                if old_obs_proc != new_obs_proc:
                    changes.append(f"obs: '{old_obs_proc}' → '{new_obs_proc}'")
                    
                old_ini = normalize_value(old_values.get('perprocini'))
                new_ini = normalize_value(data.evtContProc.perprocini)
                if old_ini != new_ini:
                    changes.append(f"perprocini: '{old_ini}' → '{new_ini}'")
                    
                old_fim = normalize_value(old_values.get('perprocfim'))
                new_fim = normalize_value(data.evtContProc.perprocfim)
                if old_fim != new_fim:
                    changes.append(f"perprocfim: '{old_fim}' → '{new_fim}'")
            
            # Comparar dados do empregador
            if data.ideEmpregador:
                old_nrinsc = normalize_value(old_values.get('nrinsc'))
                new_nrinsc = normalize_value(data.ideEmpregador.nrinsc)
                if old_nrinsc != new_nrinsc:
                    changes.append(f"nrinsc: '{old_nrinsc}' → '{new_nrinsc}'")
                    
                old_cnae = normalize_value(old_values.get('codCNAE'))
                new_cnae = normalize_value(data.ideEmpregador.codCNAE)
                if old_cnae != new_cnae:
                    changes.append(f"codCNAE: '{old_cnae}' → '{new_cnae}'")
                    
                old_nat = normalize_value(old_values.get('natJur'))
                new_nat = normalize_value(data.ideEmpregador.natJur)
                if old_nat != new_nat:
                    changes.append(f"natJur: '{old_nat}' → '{new_nat}'")
            
            # Comparar dependentes
            new_dependents = []
            if data.infoIRComplem and data.infoIRComplem.infoDep:
                for dep in data.infoIRComplem.infoDep:
                    if dep.cpfDep:
                        new_dependents.append({
                            'cpfDep': dep.cpfDep,
                            'nome': dep.nome,
                            'tpDep': dep.tpDep,
                            'dtNascto': str(dep.dtNascto) if dep.dtNascto else None
                        })
            
            if len(old_dependents) != len(new_dependents):
                changes.append(f"dependentes: {len(old_dependents)} → {len(new_dependents)}")
            else:
                # Comparar cada dependente
                for old_dep in old_dependents:
                    found = False
                    for new_dep in new_dependents:
                        if old_dep['cpfDep'] == new_dep['cpfDep']:
                            found = True
                            if old_dep != new_dep:
                                changes.append(f"dependente {new_dep['cpfDep']}: dados alterados")
                            break
                    if not found:
                        changes.append(f"dependente {old_dep['cpfDep']}: removido")
                
                for new_dep in new_dependents:
                    found = any(old_dep['cpfDep'] == new_dep['cpfDep'] for old_dep in old_dependents)
                    if not found:
                        changes.append(f"dependente {new_dep['cpfDep']} ({new_dep.get('nome', 'sem nome')}) adicionado")
            
            # Comparar cálculos de tributos
            if data.calculoTributos:
                # Verificar se houve mudança no número de períodos
                if len(data.calculoTributos) != len(old_calc_tribs):
                    changes.append(f"períodos de cálculo: {len(old_calc_tribs)} → {len(data.calculoTributos)}")
                
                # Comparar valores de cada período
                for new_calc in data.calculoTributos:
                    # Buscar período correspondente nos dados antigos
                    old_calc = next((c for c in old_calc_tribs if c['perRef'] == new_calc.perRef), None)
                    
                    if old_calc:
                        # Comparar BC CP Mensal
                        old_bc = normalize_value(old_calc.get('vrBcCpMensal'))
                        new_bc = normalize_value(new_calc.vrBcCpMensal)
                        if old_bc != new_bc:
                            changes.append(f"BC CP Mensal ({new_calc.perRef}): '{old_bc}' → '{new_bc}'")
                        
                        # Comparar INSS
                        old_inss = normalize_value(old_calc.get('vrinss'))
                        new_inss = normalize_value(new_calc.vrinss)
                        if old_inss != new_inss:
                            changes.append(f"INSS ({new_calc.perRef}): '{old_inss}' → '{new_inss}'")
                        
                        # Comparar BC CP 13º
                        old_bc13 = normalize_value(old_calc.get('vrBcCp13'))
                        new_bc13 = normalize_value(new_calc.vrBcCp13)
                        if old_bc13 != new_bc13:
                            changes.append(f"BC CP 13º ({new_calc.perRef}): '{old_bc13}' → '{new_bc13}'")
                        
                        # Comparar INSS 13º
                        old_inss13 = normalize_value(old_calc.get('vrinss13'))
                        new_inss13 = normalize_value(new_calc.vrinss13)
                        if old_inss13 != new_inss13:
                            changes.append(f"INSS 13º ({new_calc.perRef}): '{old_inss13}' → '{new_inss13}'")
                    else:
                        # Período novo adicionado
                        changes.append(f"Período {new_calc.perRef} adicionado com BC Mensal: {normalize_value(new_calc.vrBcCpMensal)}")
                
                # Verificar períodos removidos
                for old_calc in old_calc_tribs:
                    if not any(c.perRef == old_calc['perRef'] for c in data.calculoTributos):
                        changes.append(f"Período {old_calc['perRef']} removido (tinha BC Mensal: {old_calc.get('vrBcCpMensal', '0')})")
            
            # Comparar deduções
            new_deductions = []
            if data.infoCRIRRF:
                # Converter para lista se não for
                crirrf_list = data.infoCRIRRF if isinstance(data.infoCRIRRF, list) else [data.infoCRIRRF]
                for crirrf_item in crirrf_list:
                    if crirrf_item.dedDepen and crirrf_item.dedDepen.cpfDep:
                        new_deductions.append({
                            'tipo': 'Dedução Dependente',
                            'cpfDep': crirrf_item.dedDepen.cpfDep,
                            'valor': str(crirrf_item.dedDepen.vlrDeducao) if crirrf_item.dedDepen.vlrDeducao else '0'
                        })
                    if crirrf_item.penAlim and crirrf_item.penAlim.cpfDep:
                        new_deductions.append({
                            'tipo': 'Pensão Alimentícia',
                            'cpfDep': crirrf_item.penAlim.cpfDep,
                            'valor': str(crirrf_item.penAlim.vlrPensao) if crirrf_item.penAlim.vlrPensao else '0'
                        })
            
            # Sempre detalhar mudanças nas deduções
            deduc_changes = []
            
            # Verificar deduções removidas
            for old_ded in old_deductions:
                found = False
                for new_ded in new_deductions:
                    if old_ded['cpfDep'] == new_ded['cpfDep'] and old_ded['tipo'] == new_ded['tipo']:
                        found = True
                        # Verificar se o valor mudou
                        if old_ded['valor'] != new_ded['valor']:
                            deduc_changes.append(f"{new_ded['tipo']} CPF {new_ded['cpfDep']}: R$ {old_ded['valor']} → R$ {new_ded['valor']}")
                        break
                if not found:
                    deduc_changes.append(f"{old_ded['tipo']} CPF {old_ded['cpfDep']} (R$ {old_ded['valor']}): removida")
            
            # Verificar deduções adicionadas
            for new_ded in new_deductions:
                found = any(old_ded['cpfDep'] == new_ded['cpfDep'] and old_ded['tipo'] == new_ded['tipo'] for old_ded in old_deductions)
                if not found:
                    deduc_changes.append(f"{new_ded['tipo']} CPF {new_ded['cpfDep']} (R$ {new_ded['valor']}): adicionada")
            
            if deduc_changes:
                changes.extend(deduc_changes)
            
            # Se não houver mudanças específicas detectadas, indicar atualização de outros dados
            if not changes:
                changes.append("cálculos e/ou outros dados atualizados")
            
            changes_desc = "; ".join(changes)
            log_entry = models.UserLog(
                username=current_user.username,
                action="edit",
                description=f"Cadastro atualizado para CPF: {cleaned_cpf}. Alterações: {changes_desc}"
            )
        
        db.add(log_entry)
        db.commit()
        
        # Agendar cálculo de correções monetárias em background (não bloqueia a resposta)
        evt_cont_proc_id = db_ide_trab.evtContProc.id if db_ide_trab.evtContProc else None
        nr_proc_trab = db_ide_trab.evtContProc.nrProcTrab if db_ide_trab.evtContProc else None
        
        if evt_cont_proc_id:
            background_tasks.add_task(
                _calcular_correcoes_background,
                evt_cont_proc_id=evt_cont_proc_id,
                cleaned_cpf=cleaned_cpf,
                nr_proc_trab=nr_proc_trab
            )
            logging.info(f"📋 Cálculo de correção agendado em background para CPF: {cleaned_cpf}")

    except Exception as e:
        db.rollback()
        logging.error(f"Database transaction failed during create_evtcontproc: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Database transaction failed: {e}")

    return db_ide_trab

@app.post("/calculate-preview/{cpf}", response_model=schemas.CalculationPreviewResult)
def calculate_preview_endpoint(
    cpf: str,
    request_data: schemas.CalculationPreviewRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Calculates contributions and installments based on form data without persisting the results.
    Returns the calculated data for preview with detailed logs.
    """
    try:
        import calculation_logic
        from io import StringIO
        
        # Captura logs durante o cálculo
        log_stream = StringIO()
        log_handler = logging.StreamHandler(log_stream)
        log_handler.setLevel(logging.INFO)
        formatter = logging.Formatter('%(message)s')
        log_handler.setFormatter(formatter)
        
        # Adiciona handler temporário ao logger root
        root_logger = logging.getLogger()
        root_logger.addHandler(log_handler)
        
        try:
            # Ensure the form data is passed correctly to the logic function
            results = calculation_logic.calculate_preview(data=request_data.form_data, params=request_data.calc_params, db=db)
            
            # Adiciona logs capturados ao resultado
            logs_capturados = log_stream.getvalue()
            if logs_capturados:
                # Divide logs em linhas para facilitar renderização no frontend
                results['calculation_logs'] = logs_capturados.split('\n')
            else:
                results['calculation_logs'] = []
            
            return results
        finally:
            # Remove handler temporário
            root_logger.removeHandler(log_handler)
            
    except Exception as e:
        logging.error(f"Error during preview calculation for CPF {cpf}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/calculate-preview-export/{cpf}")
def calculate_preview_export_txt(
    cpf: str,
    request_data: schemas.CalculationPreviewRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Calcula e exporta os logs detalhados do cálculo preview em formato TXT.
    """
    try:
        import calculation_logic
        from io import StringIO
        
        # Captura logs durante o cálculo
        log_stream = StringIO()
        log_handler = logging.StreamHandler(log_stream)
        log_handler.setLevel(logging.INFO)
        formatter = logging.Formatter('%(message)s')  # Formato simplificado para TXT
        log_handler.setFormatter(formatter)
        
        # Adiciona handler temporário ao logger root
        root_logger = logging.getLogger()
        root_logger.addHandler(log_handler)
        
        try:
            results = calculation_logic.calculate_preview(
                data=request_data.form_data, 
                params=request_data.calc_params, 
                db=db
            )
            
            # Formata resultado em TXT
            txt_content = f"""{'='*80}
RELATÓRIO DE CÁLCULO TRIBUTÁRIO - PREVIEW
Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
CPF: {cpf}
Usuário: {current_user.username}
{'='*80}

"""
            
            # Adiciona informações do empregador
            emp = request_data.form_data.ideEmpregador
            txt_content += f"""DADOS DO EMPREGADOR:
{'-'*80}
CNPJ/CPF: {emp.nrInsc}
CNAE: {emp.codCNAE}
Natureza Jurídica: {getattr(emp, 'natJur', 'N/A')}
Optante MEI: {'SIM' if getattr(emp, 'optante_mei', False) else 'NÃO'}
Optante Simples: {'SIM' if getattr(emp, 'optante_simples', False) else 'NÃO'}

"""
            
            # Adiciona resultados calculados
            txt_content += f"""RESULTADO DOS CÁLCULOS:
{'-'*80}

"""
            
            if results.get('calculation_results'):
                for idx, calc in enumerate(results['calculation_results'], 1):
                    periodo = calc.get('periodo', 'N/A')
                    if isinstance(periodo, date):
                        periodo = periodo.strftime('%m/%Y')
                    
                    txt_content += f"""PERÍODO {idx}: {periodo}
{'~'*40}
FPAS: {calc.get('codfpas', 'N/A')}
Cód. Terceiros: {calc.get('cod_terc', 'N/A')}

BASES DE CÁLCULO:
  Mensal: R$ {calc.get('basecal', 0):,.2f}
  13º Salário: R$ {calc.get('basecaldec', 0):,.2f}

INSS SEGURADO:
  Mensal: R$ {calc.get('insscal', 0):,.2f}
  13º: R$ {calc.get('inssdec', 0):,.2f}
  Total: R$ {calc.get('insstotal', 0):,.2f}
  Código Receita: {calc.get('codreceitainss', 'N/A')}

GILRAT:
  Valor: R$ {calc.get('gilrat', 0):,.2f}
  Código Receita: {calc.get('codreceitagilrat', 'N/A')}

CONTRIBUIÇÕES PATRONAIS:
  Previdência Social: R$ {calc.get('contribpatronal', 0):,.2f}
  Código Receita: {calc.get('contribpatrondecreceita', 'N/A')}
  Salário-Educação: R$ {calc.get('saleduc', 0):,.2f}
  INCRA: R$ {calc.get('incra', 0):,.2f}
  SENAI: R$ {calc.get('senai', 0):,.2f}
  SESI: R$ {calc.get('sesi', 0):,.2f}
  SEBRAE: R$ {calc.get('sebrae', 0):,.2f}
  SENAC: R$ {calc.get('senac', 0):,.2f}
  SESC: R$ {calc.get('sesc', 0):,.2f}
  SENAR: R$ {calc.get('senar', 0):,.2f}
  SESCOOP: R$ {calc.get('sescoop', 0):,.2f}

"""
            
            # Adiciona parcelamento se houver
            if request_data.calc_params.has_installment and results.get('installments'):
                txt_content += f"""\n{'='*80}
PARCELAMENTO ({request_data.calc_params.installment_type.upper()})
{'-'*80}
Número de Parcelas: {request_data.calc_params.num_installments}
Período Apuração/Pagamento: {request_data.calc_params.per_apur_pgto}

"""
                
                for inst in results['installments']:
                    parcela = inst.get('parcela', 'N/A')
                    mesano = inst.get('mesano_pagto', 'N/A')
                    if isinstance(mesano, date):
                        mesano = mesano.strftime('%m/%Y')
                    
                    txt_content += f"""Parcela {parcela} - Pagamento: {mesano}
  Contrib. Patronal: R$ {inst.get('contribpatronal', 0):,.2f}
  GILRAT: R$ {inst.get('gilrat', 0):,.2f}
  Salário-Educação: R$ {inst.get('saleduc', 0):,.2f}
  INCRA: R$ {inst.get('incra', 0):,.2f}
  Total Terceiros: R$ {(inst.get('senai', 0) + inst.get('sesi', 0) + inst.get('sebrae', 0) + inst.get('senac', 0) + inst.get('sesc', 0) + inst.get('senar', 0) + inst.get('sescoop', 0)):,.2f}

"""
            
            # Adiciona logs capturados
            txt_content += f"""\n{'='*80}
LOGS DETALHADOS DO CÁLCULO
{'-'*80}
"""
            txt_content += log_stream.getvalue()
            
            txt_content += f"\n{'='*80}\nFIM DO RELATÓRIO\n{'='*80}\n"
            
            return Response(
                content=txt_content,
                media_type="text/plain; charset=utf-8",
                headers={
                    "Content-Disposition": f"attachment; filename=calculo_preview_{cpf}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                }
            )
        
        finally:
            # Remove handler temporário
            root_logger.removeHandler(log_handler)
            
    except Exception as e:
        logging.error(f"Erro ao exportar cálculo preview para CPF {cpf}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/calculate/{cpf}")
def calculate(
    cpf: str,
    calculation_params: schemas.CalculationParameters, # New parameter for installment options
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Triggers the calculation of contributions for a given CPF, with optional installment parameters.
    """
    try:
        import calculation_logic
        calculation_logic.calculate_and_store(
            cpf,
            db,
            has_installment=calculation_params.has_installment,
            installment_type=calculation_params.installment_type,
            num_installments=calculation_params.num_installments,
            per_apur_pgto=calculation_params.per_apur_pgto
        )
        
        # Log de auditoria
        log_entry = models.UserLog(
            username=current_user.username,
            action="calculate",
            description=f"Cálculo de tributos realizado para CPF: {cpf}"
        )
        db.add(log_entry)
        db.commit()
        
        return {"message": f"Calculation triggered for CPF {cpf}. See server logs for progress."}
    except Exception as e:
        logging.error(f"Error during calculation for CPF {cpf}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/calculation/{cpf}")
def delete_calculation(cpf: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))):
    cleaned_cpf = "".join(filter(str.isdigit, cpf))
    if not cleaned_cpf:
        raise HTTPException(status_code=400, detail="Invalid CPF provided")

    try:
        # Eagerly load the entire object graph to ensure cascades work correctly
        ide_trab = (
            db.query(models.IdeTrab)
            .filter(models.IdeTrab.cpfTrab == cleaned_cpf)
            .options(
                subqueryload(models.IdeTrab.calcTribs).subqueryload(models.CalcTrib.infoCRContrib),
                subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.infoIR).subqueryload(models.InfoIR.rendIsen0561),
                subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.infoRRA).subqueryload(models.InfoRRA.despProcJud),
                subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.infoRRA).subqueryload(models.InfoRRA.ideAdv),
                subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.dedDepen),
                subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.penAlim),
                subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.infoProcRet).subqueryload(models.InfoProcRet.infoValores).subqueryload(models.InfoValores.dedSusp).subqueryload(models.DedSusp.benefPen),
                subqueryload(models.IdeTrab.infoIRComplem).subqueryload(models.InfoIRComplem.infoDep),
                joinedload(models.IdeTrab.evtContProc).joinedload(models.EvtContProc.ideEmpregador),
                joinedload(models.IdeTrab.evtContProc).joinedload(models.EvtContProc.ideProc),
                joinedload(models.IdeTrab.evtContProc).joinedload(models.EvtContProc.ideEvento),
                subqueryload(models.IdeTrab.ajuste_gilrat),
                subqueryload(models.IdeTrab.result_calcs),
                subqueryload(models.IdeTrab.parcelamentos),
                subqueryload(models.IdeTrab.parcelamentos_crirrf),  # info_crirfs_p
                subqueryload(models.IdeTrab.parcelamentos_ir),      # info_irs_p
            )
            .first()
        )
        
        if not ide_trab:
            logging.warning(f"Deletion requested for CPF {cpf}, but no worker was found. No action taken.")
            return {"message": f"Nenhum trabalhador encontrado com o CPF {cpf}. Nada foi excluído."}

        logging.info(f"Found worker with CPF {cpf}. Deleting worker and all associated data.")
        
        evt_cont_proc = ide_trab.evtContProc
        
        # Excluir tabelas de parcelamento IRRF (info_crirfs_p e info_irs_p)
        parcelamentos_crirrf_count = db.query(models.ParcelamentoCRIRRF).filter(
            models.ParcelamentoCRIRRF.ide_trab_id == ide_trab.id
        ).delete(synchronize_session=False)
        if parcelamentos_crirrf_count > 0:
            logging.info(f"Deleted {parcelamentos_crirrf_count} records from info_crirfs_p")
        
        parcelamentos_ir_count = db.query(models.ParcelamentoIR).filter(
            models.ParcelamentoIR.ide_trab_id == ide_trab.id
        ).delete(synchronize_session=False)
        if parcelamentos_ir_count > 0:
            logging.info(f"Deleted {parcelamentos_ir_count} records from info_irs_p")
        
        db.delete(ide_trab)
        
        if evt_cont_proc:
            evt_cont_proc_id = evt_cont_proc.id  # Salvar ID antes de deletar
            db.flush() 
            other_workers_count = db.query(models.IdeTrab).filter(models.IdeTrab.evt_cont_proc_id == evt_cont_proc_id).count()
            
            if other_workers_count == 0:
                logging.info(f"No other workers are using EvtContProc {evt_cont_proc_id}. Deleting process-related records.")
                ide_proc = evt_cont_proc.ideProc
                ide_evento = evt_cont_proc.ideEvento
                ide_empregador = evt_cont_proc.ideEmpregador
                ide_empregador_id = ide_empregador.id if ide_empregador else None
                
                logging.info(f"IdeEmpregador: {ide_empregador_id} (nrinsc: {ide_empregador.nrinsc if ide_empregador else 'N/A'})")
                
                db.delete(evt_cont_proc)
                db.flush()  # Flush para garantir que o EvtContProc foi deletado
                
                if ide_proc:
                    db.delete(ide_proc)
                if ide_evento:
                    db.delete(ide_evento)
                
                # Limpar processos órfãos (EvtContProc sem IdeTrab) do mesmo empregador
                if ide_empregador:
                    orphan_processes = db.query(models.EvtContProc).outerjoin(
                        models.IdeTrab, models.EvtContProc.id == models.IdeTrab.evt_cont_proc_id
                    ).filter(
                        models.EvtContProc.ide_empregador_id == ide_empregador_id,
                        models.IdeTrab.id == None  # Processos sem IdeTrab
                    ).all()
                    
                    if orphan_processes:
                        logging.warning(f"Found {len(orphan_processes)} orphan processes for IdeEmpregador {ide_empregador_id}. Deleting them.")
                        for orphan in orphan_processes:
                            logging.info(f"Deleting orphan EvtContProc ID: {orphan.id}")
                            if orphan.ideProc:
                                db.delete(orphan.ideProc)
                            if orphan.ideEvento:
                                db.delete(orphan.ideEvento)
                            db.delete(orphan)
                        db.flush()
                    
                    # Agora verificar se há outros processos válidos usando o mesmo empregador
                    other_processes_count = db.query(models.EvtContProc).filter(
                        models.EvtContProc.ide_empregador_id == ide_empregador_id
                    ).count()
                    logging.info(f"Checking IdeEmpregador {ide_empregador_id}: found {other_processes_count} other processes using it after cleanup")
                    
                    if other_processes_count == 0:
                        logging.info(f"No other processes are using IdeEmpregador {ide_empregador_id}. Deleting employer record.")
                        db.delete(ide_empregador)
                    else:
                        logging.warning(f"IdeEmpregador {ide_empregador_id} is still in use by {other_processes_count} other process(es). Not deleting.")
                        other_processes = db.query(models.EvtContProc.id).filter(
                            models.EvtContProc.ide_empregador_id == ide_empregador_id
                        ).all()
                        logging.warning(f"Other processes: {[p[0] for p in other_processes]}")
            else:
                logging.warning(f"EvtContProc {evt_cont_proc_id} is still in use by {other_workers_count} other worker(s). Not deleting.")

        # Limpar ide_eventos órfãos (sem evt_cont_procs associado)
        orphan_eventos = db.query(models.IdeEvento).outerjoin(
            models.EvtContProc, models.IdeEvento.id == models.EvtContProc.ide_evento_id
        ).filter(
            models.EvtContProc.id == None
        ).all()
        
        if orphan_eventos:
            logging.info(f"Found {len(orphan_eventos)} orphan IdeEvento records. Deleting them.")
            for orphan in orphan_eventos:
                logging.info(f"Deleting orphan IdeEvento ID: {orphan.id}")
                db.delete(orphan)
        
        # Limpar ide_procs órfãos (sem evt_cont_procs associado)
        orphan_procs = db.query(models.IdeProc).outerjoin(
            models.EvtContProc, models.IdeProc.id == models.EvtContProc.ide_proc_id
        ).filter(
            models.EvtContProc.id == None
        ).all()
        
        if orphan_procs:
            logging.info(f"Found {len(orphan_procs)} orphan IdeProc records. Deleting them.")
            for orphan in orphan_procs:
                logging.info(f"Deleting orphan IdeProc ID: {orphan.id}")
                db.delete(orphan)
        
        # Limpar registros da tabela repos_web_service para o CPF
        repos_records = db.query(models.ReposWebService).filter(
            models.ReposWebService.cpfTrab == cleaned_cpf
        ).all()
        
        if repos_records:
            for repo in repos_records:
                # Se houver retorno S-5501 associado, excluir primeiro
                if repo.retorno_s5501:
                    logging.info(f"Deleting RetornoS5501 ID: {repo.retorno_s5501.id} for ReposWebService ID: {repo.id}")
                    db.delete(repo.retorno_s5501)
                logging.info(f"Deleting ReposWebService ID: {repo.id} for CPF: {cleaned_cpf}")
                db.delete(repo)
            logging.info(f"Deleted {len(repos_records)} records from repos_web_service for CPF: {cleaned_cpf}")
        
        # Marcar todos os logs anteriores deste CPF como permanentes (não podem ser excluídos)
        db.query(models.UserLog).filter(
            models.UserLog.description.like(f"%{cleaned_cpf}%")
        ).update({"is_permanent": True}, synchronize_session=False)
        
        db.commit()
        
        # Log de auditoria PERMANENTE para exclusão
        log_entry = models.UserLog(
            username=current_user.username,
            action="delete",
            description=f"Todos os dados excluídos para CPF: {cpf}",
            is_permanent=True  # Log de exclusão é permanente
        )
        db.add(log_entry)
        db.commit()
        
        return {"message": f"Todos os dados para o CPF {cpf} foram excluídos com sucesso."}

    except Exception as e:
        db.rollback()
        logging.error(f"Error during deletion for CPF {cpf}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/ideevento/{cpf}")
def update_ide_evento_indretif(
    cpf: str,
    update_data: schemas.IdeEventoUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Atualiza o campo indRetif na tabela ide_eventos para o trabalhador com o CPF informado.
    Cria estruturas mínimas se necessário.
    """
    cleaned_cpf = "".join(filter(str.isdigit, cpf))
    if not cleaned_cpf:
        raise HTTPException(status_code=400, detail="CPF inválido")
    
    try:
        ide_trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cleaned_cpf).first()
        if not ide_trab:
            raise HTTPException(status_code=404, detail="CPF não encontrado")
        
        if not ide_trab.evtContProc:
            raise HTTPException(status_code=404, detail="Nenhum evento encontrado para este CPF")
        
        evt_cont_proc = ide_trab.evtContProc
        if not evt_cont_proc.ideEvento:
            evt_cont_proc.ideEvento = models.IdeEvento()
            db.flush()
        
        old_value = evt_cont_proc.ideEvento.indRetif
        evt_cont_proc.ideEvento.indRetif = update_data.indRetif
        db.commit()
        
        # Log de auditoria
        log_entry = models.UserLog(
            username=current_user.username,
            action="edit",
            description=f"IndRetif atualizado para CPF {cleaned_cpf}. Alterações: indRetif: '{old_value}' → '{update_data.indRetif}'"
        )
        db.add(log_entry)
        db.commit()
        
        return {"message": "IndRetif atualizado com sucesso", "indRetif": update_data.indRetif}
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logging.error(f"Erro ao atualizar indRetif para CPF {cpf}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/evtcontproc/{cpf_trab}", response_model=schemas.IdeTrab)
def read_evtcontproc_by_cpf(cpf_trab: str, db: Session = Depends(get_db)):
    cleaned_cpf = "".join(filter(str.isdigit, cpf_trab))
    db_ide_trab = (
        db.query(models.IdeTrab)
        .filter(models.IdeTrab.cpfTrab == cleaned_cpf)
        .options(
            subqueryload(models.IdeTrab.calcTribs).subqueryload(models.CalcTrib.infoCRContrib),
            subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.infoIR).subqueryload(models.InfoIR.rendIsen0561),
            subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.infoRRA).subqueryload(models.InfoRRA.despProcJud),
            subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.infoRRA).subqueryload(models.InfoRRA.ideAdv),
            subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.dedDepen),
            subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.penAlim),
            subqueryload(models.IdeTrab.infoCRIRRFs).subqueryload(models.InfoCRIRRF.infoProcRet).subqueryload(models.InfoProcRet.infoValores).subqueryload(models.InfoValores.dedSusp).subqueryload(models.DedSusp.benefPen),
            subqueryload(models.IdeTrab.infoIRComplem).subqueryload(models.InfoIRComplem.infoDep),
            joinedload(models.IdeTrab.evtContProc).joinedload(models.EvtContProc.ideEmpregador),
            joinedload(models.IdeTrab.evtContProc).joinedload(models.EvtContProc.ideProc),
            joinedload(models.IdeTrab.evtContProc).joinedload(models.EvtContProc.ideEvento),
            subqueryload(models.IdeTrab.ajuste_gilrat),
            subqueryload(models.IdeTrab.result_calcs),
            subqueryload(models.IdeTrab.parcelamentos), # Load associated parcelamento records
        )
        .first()
    )
    if db_ide_trab is None:
        raise HTTPException(status_code=404, detail="CPF não encontrado")
    return db_ide_trab
# --- Repositório WebService Endpoints ---

@app.post("/repos-webservice/", response_model=schemas.ReposWebService)
def create_repos_webservice(data: schemas.ReposWebServiceCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_repos = models.ReposWebService(**data.model_dump())
    db.add(db_repos)
    db.commit()
    db.refresh(db_repos)
    return db_repos

@app.get("/repos-webservice/")
def list_repos_webservice(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    from sqlalchemy.orm import joinedload
    from sqlalchemy import and_
    
    # Query com JOIN para buscar perApurPgto da tabela evt_cont_procs
    repos_query = db.query(
        models.ReposWebService,
        models.EvtContProc.perApurPgto
    ).outerjoin(
        models.EvtContProc,
        and_(
            models.EvtContProc.nrProcTrab == models.ReposWebService.processo,
            models.ReposWebService.cpfTrab.in_(
                db.query(models.IdeTrab.cpfTrab).filter(
                    models.IdeTrab.evt_cont_proc_id == models.EvtContProc.id
                )
            )
        )
    ).options(joinedload(models.ReposWebService.retorno_s5501)).offset(skip).limit(limit).all()
    
    # Adicionar informação sobre existência de retorno S-5501 e período
    result = []
    for repo, per_apur_pgto in repos_query:
        repo_dict = schemas.ReposWebService.model_validate(repo).model_dump()
        repo_dict['tem_retorno_s5501'] = repo.retorno_s5501 is not None
        repo_dict['per_apur_pgto'] = per_apur_pgto  # Adicionar período de apuração
        result.append(repo_dict)
    
    return result

@app.get("/repos-webservice/{cpf}")
def get_repos_by_cpf(cpf: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    from sqlalchemy.orm import joinedload
    from sqlalchemy import and_
    
    # Query com JOIN para buscar perApurPgto da tabela evt_cont_procs
    repos_query = db.query(
        models.ReposWebService,
        models.EvtContProc.perApurPgto
    ).outerjoin(
        models.EvtContProc,
        and_(
            models.EvtContProc.nrProcTrab == models.ReposWebService.processo,
            models.ReposWebService.cpfTrab.in_(
                db.query(models.IdeTrab.cpfTrab).filter(
                    models.IdeTrab.evt_cont_proc_id == models.EvtContProc.id
                )
            )
        )
    ).options(joinedload(models.ReposWebService.retorno_s5501)).filter(models.ReposWebService.cpfTrab == cpf).all()
    
    # Adicionar informação sobre existência de retorno S-5501 e período
    result = []
    for repo, per_apur_pgto in repos_query:
        repo_dict = schemas.ReposWebService.model_validate(repo).model_dump()
        repo_dict['tem_retorno_s5501'] = repo.retorno_s5501 is not None
        repo_dict['per_apur_pgto'] = per_apur_pgto  # Adicionar período de apuração
        result.append(repo_dict)
    
    return result

@app.put("/repos-webservice/{id}", response_model=schemas.ReposWebService)
def update_repos_webservice(id: int, data: schemas.ReposWebServiceCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_repos = db.query(models.ReposWebService).filter(models.ReposWebService.id == id).first()
    if not db_repos:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    
    # Capturar alterações
    changes = get_changes_description(db_repos, data.model_dump())
    
    for key, value in data.model_dump().items():
        setattr(db_repos, key, value)
    db.commit()
    db.refresh(db_repos)
    
    # Log de auditoria
    log_entry = models.UserLog(
        username=current_user.username,
        action="edit",
        description=f"Repositório ID {id} atualizado. Alterações: {changes}"
    )
    db.add(log_entry)
    db.commit()
    
    return db_repos

@app.delete("/repos-webservice/{id}")
def delete_repos_webservice(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_repos = db.query(models.ReposWebService).filter(models.ReposWebService.id == id).first()
    if not db_repos:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    db.delete(db_repos)
    db.commit()
    return {"message": "Registro excluído com sucesso"}

# --- eSocial XML Endpoints ---

@app.post("/api/esocial/s2501/generate")
def generate_s2501_xml_endpoint(
    cpf_trab: str = Form(...),
    processo: str = Form(...),
    tpInsc: str = Form(None),
    nrInsc: str = Form(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Gera XML S-2501 a partir dos dados do banco de dados e salva no repositório.
    
    PARCELAMENTO:
    - Se o trabalhador tem parcelamento (has_installment=True), gera um XML por parcela
    - Usa tabelas info_crirfs_p e info_irs_p para dados parcelados
    - 1ª parcela: inclui todos os grupos
    - 2ª parcela em diante: inclui apenas grupos básicos e valores parcelados
    
    Se já existe envio com sucesso para o mesmo trabalhador/processo, gera como retificação (IndRetif=2)
    e verifica se há alterações nos dados.
    
    Args:
        cpf_trab: CPF do trabalhador
        processo: Número do processo
        tpInsc: Tipo de inscrição do transmissor (1=CNPJ, 2=CPF) - opcional
        nrInsc: Número de inscrição do transmissor - opcional
    """
    from esocial.xml_generator import generate_s2501_xml_parcelado
    from esocial.xml_validator import validate_xml_structure, validate_s2501_xml
    from esocial.comparador_dados import comparar_dados_s2501
    import os
    
    try:
        # Verificar se já existe envio com sucesso para este trabalhador/processo
        # Buscar último XML gerado (independente do status) para comparação
        ultimo_xml = db.query(models.ReposWebService).filter(
            models.ReposWebService.cpfTrab == cpf_trab,
            models.ReposWebService.processo == processo
        ).order_by(models.ReposWebService.dtenvio.desc()).first()
        
        # Buscar último envio bem-sucedido para o nrRecibo
        envio_sucesso = db.query(models.ReposWebService).filter(
            models.ReposWebService.cpfTrab == cpf_trab,
            models.ReposWebService.processo == processo,
            models.ReposWebService.status == 'S'  # S = Enviado com sucesso
        ).order_by(models.ReposWebService.dtenvio.desc()).first()
        
        # Definir indicador de retificação e número do recibo
        comparacao = None
        if envio_sucesso:
            ind_retif = "2"  # Retificação
            nr_recibo = envio_sucesso.nrorecibo or ""
            msg_tipo_base = f"XML de RETIFICAÇÃO"
        else:
            ind_retif = "1"  # Original
            nr_recibo = ""
            msg_tipo_base = "XML ORIGINAL"
        
        # Comparar dados com o último XML gerado (se existir) - apenas para 1ª parcela
        if ultimo_xml and ultimo_xml.xml_path:
            xml_anterior_path = os.path.join(
                os.path.dirname(__file__),
                "Repositorio_XML",
                ultimo_xml.xml_path
            )
            
            comparacao = comparar_dados_s2501(cpf_trab, processo, db, xml_anterior_path)
            
            # BLOQUEAR geração se não houver alterações (XML válido já existe)
            if not comparacao.get('tem_alteracoes', True):
                raise HTTPException(
                    status_code=409,
                    detail={
                        "erro": "XML válido já existe e nenhuma alteração foi detectada",
                        "mensagem": "⚠️ Já existe um XML gerado para este registro e nenhum campo foi alterado. "
                                    "Para regenerar, altere pelo menos um campo nos dados do evento.",
                        "resumo": comparacao.get('resumo', ''),
                        "detalhes": comparacao.get('detalhes', {}),
                        "ultimo_xml": ultimo_xml.dtenvio.strftime('%d/%m/%Y %H:%M') if ultimo_xml.dtenvio else 'N/A'
                    }
                )
        
        # Gerar XML(s) - pode ser um único ou múltiplos se houver parcelamento
        # Montar ideTransmissor se fornecido
        ide_transmissor = None
        if tpInsc and nrInsc:
            ide_transmissor = {
                "tpInsc": tpInsc,
                "nrInsc": nrInsc
            }
        
        xmls_gerados = generate_s2501_xml_parcelado(
            cpf_trab, 
            processo, 
            db, 
            ind_retif, 
            nr_recibo,
            ide_transmissor=ide_transmissor
        )
        
        # Extrair CNPJ do empregador correto dos dados gerados (usa lookup hierárquico)
        primeiro_xml_temp, primeiro_dados_temp = xmls_gerados[0]
        cnpj = primeiro_dados_temp.get('nrinsc_empregador_full', '')
        if not cnpj:
            # Fallback: buscar pelo company_id do trabalhador
            cpf_limpo = ''.join(filter(str.isdigit, cpf_trab))
            trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_limpo).first()
            if trab and hasattr(trab, 'company_id') and trab.company_id:
                emp = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.id == trab.company_id).first()
                cnpj = emp.nrinsc if emp else ""
            else:
                empregador = db.query(models.IdeEmpregador).first()
                cnpj = empregador.nrinsc if empregador else ""
        
        logging.info(f"[S2501-GENERATE] CNPJ empregador para registro: {cnpj}")
        
        # Processar cada XML gerado
        registros_criados = []
        arquivos_salvos = []
        
        for xml_string, dados_dict in xmls_gerados:
            # Validar estrutura básica
            validacao = validate_xml_structure(xml_string)
            
            if not validacao.get('valido'):
                raise HTTPException(
                    status_code=400,
                    detail=f"XML gerado é inválido: {validacao.get('erro')}"
                )
            
            # Validar contra XSD (evita rejeição de schema pelo eSocial)
            xsd_valido, xsd_erros = validate_s2501_xml(xml_string)
            if not xsd_valido:
                logging.warning(f"[S2501-GENERATE] Validação XSD falhou: {xsd_erros}")
                # Por enquanto, apenas logar avisos - não bloquear geração
                # raise HTTPException(
                #     status_code=400,
                #     detail=f"XML não passou na validação XSD: {'; '.join(xsd_erros)}"
                # )
            else:
                logging.info("[S2501-GENERATE] Validação XSD passou com sucesso")
            
            # Criar nome do arquivo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S%f')  # Incluir microsegundos para diferenciar
            cpf_limpo = ''.join(filter(str.isdigit, cpf_trab))
            tipo_sufixo = "_RETIF" if ind_retif == "2" else ""
            
            # Adicionar número da parcela ao nome do arquivo se houver parcelamento
            parcela_info = ""
            if dados_dict.get('has_parcelamento') and dados_dict.get('nro_parcela'):
                parcela_info = f"_P{dados_dict['nro_parcela']:02d}"
            
            filename = f"S2501_{cpf_limpo}_{processo.replace('/', '-')}{tipo_sufixo}{parcela_info}_{timestamp}.xml"
            
            # Caminho completo do arquivo
            repo_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
            os.makedirs(repo_dir, exist_ok=True)
            file_path = os.path.join(repo_dir, filename)
            
            # Salvar arquivo XML
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(xml_string)
            
            arquivos_salvos.append(filename)
            
            # Definir mensagem específica para parcela
            if dados_dict.get('has_parcelamento') and dados_dict.get('nro_parcela'):
                msg_tipo = f"{msg_tipo_base} - Parcela {dados_dict['nro_parcela']} (Período: {dados_dict.get('per_apur_pgto', 'N/A')})"
            else:
                msg_tipo = f"{msg_tipo_base} gerado com sucesso"
            
            # Criar registro no banco
            db_repos = models.ReposWebService(
                cnpjEmpr=cnpj,
                cpfTrab=cpf_trab,
                processo=processo,
                tipo='E',  # E = Envio
                nrorecibo='',  # Será preenchido após envio
                dtenvio=datetime.now(),
                dtrecep=None,
                status='G',  # G = Gerado, aguardando envio
                ocorr=msg_tipo,
                xml_path=filename,  # Nome do arquivo apenas
                evento_id=dados_dict.get('evento_id')
            )
            db.add(db_repos)
            db.flush()  # Para obter o ID
            
            registros_criados.append({
                "id": db_repos.id,
                "filename": filename,
                "evento_id": dados_dict.get('evento_id'),
                "nro_parcela": dados_dict.get('nro_parcela'),
                "per_apur_pgto": dados_dict.get('per_apur_pgto'),
                "message": msg_tipo
            })
        
        db.commit()
        
        # Preparar resposta
        primeiro_xml, primeiro_dados = xmls_gerados[0]
        
        response = {
            "success": True,
            "message": f"{msg_tipo_base} - {len(xmls_gerados)} arquivo(s) gerado(s)",
            "ind_retif": ind_retif,
            "tipo": "Retificação" if ind_retif == "2" else "Original",
            "total_arquivos": len(xmls_gerados),
            "has_parcelamento": primeiro_dados.get('has_parcelamento', False),
            "arquivos": registros_criados,
            "xml_preview": primeiro_xml[:500] + "..." if len(primeiro_xml) > 500 else primeiro_xml,
            "validacao": validacao
        }
        
        # Incluir informações de comparação se for retificação
        if comparacao:
            response["comparacao"] = {
                "tem_alteracoes": comparacao.get('tem_alteracoes', True),
                "resumo": comparacao.get('resumo', ''),
                "diferencas": comparacao.get('diferencas', []),
                "detalhes": comparacao.get('detalhes', {}),
                "ultimo_envio": comparacao.get('detalhes', {}).get('ultimo_envio', 'N/A'),
                "aviso": "⚠️ ATENÇÃO: Nenhuma alteração detectada nos dados!" if not comparacao.get('tem_alteracoes') else None
            }
        
        return response
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logging.error(f"Erro ao gerar XML S-2501: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao gerar XML: {str(e)}")


@app.post("/api/esocial/s3500/generate")
def generate_s3500_xml_endpoint(
    tp_evento: str = Form(...),
    nr_rec_evt: str = Form(...),
    nr_proc_trab: str = Form(...),
    cpf_trab: str = Form(None),
    per_apur_pgto: str = Form(None),
    ide_seq_proc: str = Form(None),
    assinante_tipo: str = Form(None),
    assinante_tpInsc: str = Form(None),
    assinante_nrInsc: str = Form(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Gera XML S-3500 - Exclusão de Eventos - Processo Trabalhista
    
    Parâmetros:
    - tp_evento: Tipo de evento a excluir (S-2500, S-2501 ou S-2555)
    - nr_rec_evt: Número do recibo do evento a ser excluído
    - nr_proc_trab: Número do processo trabalhista
    - cpf_trab: CPF do trabalhador (obrigatório para S-2500)
    - per_apur_pgto: Período de apuração YYYY-MM (obrigatório para S-2501 e S-2555)
    - ide_seq_proc: Identificador sequencial (opcional para S-2501)
    """
    from esocial.xml_generator import generate_s3500_xml
    from esocial.xml_validator import validate_xml_structure, validate_s3500_xml
    import os
    from datetime import datetime
    
    try:
        # Gerar XML S-3500
        xml_string, dados = generate_s3500_xml(
            tp_evento=tp_evento,
            nr_rec_evt=nr_rec_evt,
            nr_proc_trab=nr_proc_trab,
            cpf_trab=cpf_trab,
            per_apur_pgto=per_apur_pgto,
            ide_seq_proc=ide_seq_proc,
            db=db,
            assinante_nrInsc=assinante_nrInsc
        )
        
        # Validar estrutura do XML
        validation_result = validate_xml_structure(xml_string)
        
        # Validar contra XSD (evita rejeição de schema pelo eSocial)
        xsd_valido, xsd_erros = validate_s3500_xml(xml_string)
        if not xsd_valido:
            logging.warning(f"[S3500-GENERATE] Validação XSD falhou: {xsd_erros}")
            # Por enquanto, apenas logar avisos - não bloquear geração
        else:
            logging.info("[S3500-GENERATE] Validação XSD passou com sucesso")
        
        # Criar diretório para repositório de XMLs se não existir
        repo_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
        os.makedirs(repo_dir, exist_ok=True)
        
        # Nome do arquivo XML
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"s3500_exclusao_{tp_evento.replace('-', '')}_{nr_proc_trab}_{timestamp}.xml"
        file_path = os.path.join(repo_dir, filename)
        
        # Salvar XML em arquivo
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(xml_string)
        
        # Buscar CNPJ do empregador correto dos dados gerados (usa lookup hierárquico)
        cnpj_empregador = dados.get('nrinsc_empregador_full', '')
        
        # Se assinante é procuração, usar o CNPJ da empresa outorgante
        if not cnpj_empregador and assinante_tipo == 'procuracao' and assinante_nrInsc:
            assinante_nr_limpo = ''.join(filter(str.isdigit, assinante_nrInsc))
            emp = db.query(models.IdeEmpregador).filter(
                models.IdeEmpregador.nrinsc == assinante_nr_limpo
            ).first()
            if not emp:
                # Tentar com formato formatado
                emp = db.query(models.IdeEmpregador).filter(
                    models.IdeEmpregador.nrinsc == assinante_nrInsc
                ).first()
            cnpj_empregador = emp.nrinsc if emp else assinante_nrInsc
            logging.info(f"[S3500-GENERATE] Empregador via procuração: {cnpj_empregador}")
        
        if not cnpj_empregador:
            # Fallback: buscar pelo company_id do trabalhador se CPF disponível
            if cpf_trab:
                cpf_limpo = ''.join(filter(str.isdigit, cpf_trab))
                trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_limpo).first()
                if trab and hasattr(trab, 'company_id') and trab.company_id:
                    emp = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.id == trab.company_id).first()
                    cnpj_empregador = emp.nrinsc if emp else None
            if not cnpj_empregador:
                empregador = db.query(models.IdeEmpregador).first()
                cnpj_empregador = empregador.nrinsc if empregador else None
        
        logging.info(f"[S3500-GENERATE] CNPJ empregador para registro: {cnpj_empregador}")
        
        # Registrar no banco de dados
        db_repos = models.ReposWebService(
            cnpjEmpr=cnpj_empregador,
            cpfTrab=cpf_trab if cpf_trab else "",
            processo=nr_proc_trab,
            dtenvio=datetime.now(),
            tipo="D",  # D = Exclusão (Deletion)
            xml_path=filename,
            status="G",  # G = Gerado, aguardando envio
            ocorr=f"Exclusão de evento {tp_evento} - Recibo: {nr_rec_evt}"
        )
        db.add(db_repos)
        db.commit()
        db.refresh(db_repos)
        
        # Preparar resposta
        response = {
            "success": True,
            "message": f"XML S-3500 gerado com sucesso para exclusão do evento {tp_evento}",
            "record_id": db_repos.id,
            "evento_id": dados.get("evento_id"),
            "xml_path": filename,
            "validacao": validation_result,
            "dados": {
                "tp_evento": tp_evento,
                "nr_rec_evt": nr_rec_evt,
                "nr_proc_trab": nr_proc_trab,
                "cpf_trab": cpf_trab,
                "per_apur_pgto": per_apur_pgto,
                "ide_seq_proc": ide_seq_proc
            }
        }
        
        return response
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logging.error(f"Erro ao gerar XML S-3500: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao gerar XML: {str(e)}")


@app.post("/api/esocial/s2555/generate")
def generate_s2555_xml_endpoint(
    cpf_trab: str = Form(...),
    processo: str = Form(...),
    per_apur_pgto: str = Form(...),
    tp_insc: str = Form(...),
    nr_insc: str = Form(...),
    tp_amb: str = Form('2'),  # Padrão: Homologação
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Gera XML S-2555 - Solicitação de Consolidação das Informações 
    de Tributos Decorrentes de Processo Trabalhista
    
    Parâmetros:
    - cpf_trab: CPF do trabalhador
    - processo: Número do processo trabalhista
    - per_apur_pgto: Período de apuração do pagamento (AAAA-MM)
    - tp_insc: Tipo de inscrição do empregador (1=CNPJ, 2=CPF)
    - nr_insc: Número de inscrição do empregador
    - tp_amb: Tipo de ambiente (1=Produção, 2=Homologação)
    """
    from esocial.s2555_generator import S2555Generator
    from esocial.certificate_manager import CertificateManager
    from esocial.xml_validator import validate_s2555_xml
    import os
    from datetime import datetime
    
    try:
        # Criar gerador
        generator = S2555Generator()
        
        # Preparar dados
        dados = {
            'cpf_trab': cpf_trab,
            'processo': processo,
            'per_apur_pgto': per_apur_pgto,
            'tp_insc': tp_insc,
            'nr_insc': nr_insc,
            'tp_amb': tp_amb
        }
        
        # Validar dados
        valido, erro = generator.validar_dados(dados)
        if not valido:
            raise HTTPException(status_code=400, detail=erro)
        
        # Gerar XML
        xml_content = generator.gerar_xml(dados)
        
        # Validar contra XSD (evita rejeição de schema pelo eSocial)
        xsd_valido, xsd_erros = validate_s2555_xml(xml_content)
        if not xsd_valido:
            logging.warning(f"[S2555-GENERATE] Validação XSD falhou: {xsd_erros}")
            # Por enquanto, apenas logar avisos - não bloquear geração
        else:
            logging.info("[S2555-GENERATE] Validação XSD passou com sucesso")
        
        # Salvar XML
        xml_path = generator.salvar_xml(xml_content, cpf_trab, processo)
        
        # Buscar certificado ativo para assinatura
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        xml_assinado_path = None
        if certificado:
            try:
                # Assinar XML
                cert_manager = CertificateManager()
                senha_certificado = cert_manager.decrypt_password(certificado.senha_encrypted)
                
                xml_assinado_path = cert_manager.assinar_xml(
                    xml_path,
                    certificado.arquivo_path,
                    senha_certificado
                )
                
                logging.info(f"XML S-2555 assinado com sucesso: {xml_assinado_path}")
            except Exception as e:
                logging.warning(f"Erro ao assinar XML S-2555: {e}")
        
        # Registrar no banco de dados
        db_repos = models.ReposWebService(
            cnpjEmpr=nr_insc if tp_insc == '1' else None,
            cpfTrab=cpf_trab,
            processo=processo,
            dtenvio=datetime.now(),
            tipo="C",  # C = Consolidação
            xml_path=os.path.basename(xml_assinado_path if xml_assinado_path else xml_path),
            status="G",  # G = Gerado, aguardando envio
            ocorr=f"Solicitação de consolidação S-2555 - Período: {per_apur_pgto}"
        )
        db.add(db_repos)
        db.commit()
        db.refresh(db_repos)
        
        # Preparar resposta
        response = {
            "success": True,
            "message": "XML S-2555 gerado com sucesso",
            "record_id": db_repos.id,
            "xml_path": os.path.basename(xml_path),
            "xml_assinado_path": os.path.basename(xml_assinado_path) if xml_assinado_path else None,
            "assinado": xml_assinado_path is not None,
            "dados": {
                "cpf_trab": cpf_trab,
                "processo": processo,
                "per_apur_pgto": per_apur_pgto,
                "tp_insc": tp_insc,
                "nr_insc": nr_insc,
                "tp_amb": tp_amb
            }
        }
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao gerar XML S-2555: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao gerar XML: {str(e)}")


@app.get("/api/esocial/download/{record_id}")
def download_xml_file(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Faz download do arquivo XML associado a um registro
    """
    from fastapi.responses import FileResponse
    import os
    
    # Buscar registro
    db_repos = db.query(models.ReposWebService).filter(
        models.ReposWebService.id == record_id
    ).first()
    
    if not db_repos:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    
    if not db_repos.xml_path:
        raise HTTPException(status_code=404, detail="Arquivo XML não encontrado para este registro")
    
    # Caminho completo do arquivo
    repo_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
    file_path = os.path.join(repo_dir, db_repos.xml_path)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Arquivo XML não existe no disco")
    
    return FileResponse(
        path=file_path,
        filename=db_repos.xml_path,
        media_type='application/xml'
    )


@app.get("/api/esocial/preview/{record_id}")
def preview_xml_file(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retorna o conteúdo do arquivo XML para preview
    """
    from fastapi.responses import Response
    import os
    
    # Buscar registro
    db_repos = db.query(models.ReposWebService).filter(
        models.ReposWebService.id == record_id
    ).first()
    
    if not db_repos:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    
    if not db_repos.xml_path:
        raise HTTPException(status_code=404, detail="Arquivo XML não encontrado para este registro")
    
    # Caminho completo do arquivo
    repo_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
    file_path = os.path.join(repo_dir, db_repos.xml_path)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Arquivo XML não existe no disco")
    
    # Ler conteúdo do arquivo
    with open(file_path, 'r', encoding='utf-8') as f:
        xml_content = f.read()
    
    return Response(content=xml_content, media_type="application/xml")


@app.get("/api/workers")
def get_workers(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Lista todos os trabalhadores disponíveis para geração de XML.
    Busca nome em observacao (IdeTrab) → nmTrab (S2500IdeTrab) como fallback.
    """
    try:
        workers = db.query(models.IdeTrab).all()
        
        # Coletar CPFs sem nome para buscar fallback no S-2500
        cpfs_sem_nome = [w.cpfTrab for w in workers if not w.observacao]
        nome_fallback = {}
        if cpfs_sem_nome:
            s2500_trabs = db.query(models.S2500IdeTrab).filter(
                models.S2500IdeTrab.cpfTrab.in_(cpfs_sem_nome)
            ).all()
            for t in s2500_trabs:
                if t.nmTrab and t.cpfTrab not in nome_fallback:
                    nome_fallback[t.cpfTrab] = t.nmTrab
        
        result = []
        for w in workers:
            nome = w.observacao or nome_fallback.get(w.cpfTrab, '')
            result.append({"cpfTrab": w.cpfTrab, "observacao": nome})
        return result
    except Exception as e:
        logging.error(f"Erro ao buscar trabalhadores: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar trabalhadores: {str(e)}")


# ============================================================================
# ROTAS DE EMPRESAS (Companies/IdeEmpregador)
# ============================================================================

@app.get("/api/companies")
def get_companies(
    page: int = 1, 
    per_page: int = 10, 
    search: str = None,
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(get_current_user)
):
    """
    Lista empresas do usuário logado (filtrado por user_id)
    """
    try:
        # FILTRAR POR USUÁRIO LOGADO!
        query = db.query(models.IdeEmpregador).filter(
            models.IdeEmpregador.user_id == current_user.id
        )
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                (models.IdeEmpregador.nrinsc.like(search_term)) |
                (models.IdeEmpregador.razao_social.like(search_term)) |
                (models.IdeEmpregador.nome_fantasia.like(search_term))
            )
        
        total = query.count()
        companies = query.offset((page - 1) * per_page).limit(per_page).all()
        
        return {
            "items": [
                {
                    "id": c.id,
                    "tp_insc": c.tplnsc or 1,  # 1=CNPJ, 2=CPF
                    "cnpj": c.nrinsc,  # campo legado (CNPJ ou CPF)
                    "nrinsc": c.nrinsc,  # campo canônico
                    "nome": c.nome or c.nome_fantasia or c.razao_social or '',
                    "razao_social": c.razao_social or '',
                    "nome_fantasia": c.nome_fantasia or '',
                    "cod_cnae": c.codCNAE or '',
                    "nat_jur": c.natJur or '',
                    "coop": c.coop or 'N',
                    "ccp": c.ccp or 'N',
                    "agro": c.agro or 'N',
                    "optante_simples": c.optante_simples,
                    "optante_mei": c.optante_mei,
                    "data_opcao_simples": c.data_opcao_simples,
                    "data_opcao_mei": c.data_opcao_mei
                } for c in companies
            ],
            "total": total,
            "page": page,
            "per_page": per_page
        }
    except Exception as e:
        logging.error(f"Erro ao buscar empresas: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar empresas: {str(e)}")


@app.post("/api/companies")
def create_company(
    company: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Cria uma nova empresa
    """
    try:
        # Determinar tipo de inscrição: 1=CNPJ (PJ), 2=CPF (PF/doméstico)
        tp_insc = int(company.get('tp_insc', 1))
        
        # Limpar número de inscrição
        nrinsc = ''.join(filter(str.isdigit, company.get('cnpj', '') or company.get('nrinsc', '')))
        
        if tp_insc == 2 and len(nrinsc) != 11:
            raise HTTPException(status_code=400, detail="CPF deve ter 11 dígitos")
        elif tp_insc == 1 and len(nrinsc) not in (8, 14):
            raise HTTPException(status_code=400, detail="CNPJ deve ter 14 dígitos")
        
        # Verificar se já existe
        existing = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.nrinsc == nrinsc).first()
        if existing:
            tipo_label = 'CPF' if tp_insc == 2 else 'CNPJ'
            raise HTTPException(status_code=400, detail=f"{tipo_label} já cadastrado")
        
        # Nome para frontend: prioridade nome > nome_fantasia > razao_social
        nome = company.get('nome', '') or company.get('nome_fantasia', '') or company.get('razao_social', '')
        
        # Manter compatibilidade: variável cnpj usada abaixo
        cnpj = nrinsc
        
        new_company = models.IdeEmpregador(
            tplnsc=tp_insc,  # 1=CNPJ, 2=CPF
            nrinsc=nrinsc,
            nome=nome,
            razao_social=company.get('razao_social', ''),
            nome_fantasia=company.get('nome_fantasia', ''),
            codCNAE=company.get('cod_cnae', ''),
            natJur=company.get('nat_jur', ''),
            coop=company.get('coop', 'N'),
            ccp=company.get('ccp', 'N'),
            agro=company.get('agro', 'N'),
            user_id=current_user.id,  # SALVAR USUARIO CRIADOR
            # Dados do Simples Nacional (se enviados)
            optante_simples=company.get('optante_simples'),
            optante_mei=company.get('optante_mei'),
            data_opcao_simples=company.get('data_opcao_simples'),
            data_opcao_mei=company.get('data_opcao_mei')
        )
        db.add(new_company)
        db.commit()
        db.refresh(new_company)
        
        return {"message": "Empresa criada com sucesso", "id": new_company.id}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao criar empresa: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao criar empresa: {str(e)}")


@app.put("/api/companies/{company_id}")
def update_company(
    company_id: int,
    company: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Atualiza uma empresa existente
    """
    try:
        db_company = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.id == company_id).first()
        if not db_company:
            raise HTTPException(status_code=404, detail="Empresa não encontrada")
        
        if 'nome' in company:
            db_company.nome = company['nome']
        if 'razao_social' in company:
            db_company.razao_social = company['razao_social']
        if 'nome_fantasia' in company:
            db_company.nome_fantasia = company['nome_fantasia']
        if 'cod_cnae' in company:
            db_company.codCNAE = company['cod_cnae']
        if 'nat_jur' in company:
            db_company.natJur = company['nat_jur']
        if 'coop' in company:
            db_company.coop = company['coop']
        if 'ccp' in company:
            db_company.ccp = company['ccp']
        if 'agro' in company:
            db_company.agro = company['agro']
        # Dados do Simples Nacional
        if 'optante_simples' in company and company['optante_simples'] is not None:
            db_company.optante_simples = company['optante_simples']
        if 'optante_mei' in company and company['optante_mei'] is not None:
            db_company.optante_mei = company['optante_mei']
        if 'data_opcao_simples' in company:
            db_company.data_opcao_simples = company['data_opcao_simples']
        if 'data_opcao_mei' in company:
            db_company.data_opcao_mei = company['data_opcao_mei']
        
        db.commit()
        return {"message": "Empresa atualizada com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao atualizar empresa: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao atualizar empresa: {str(e)}")


@app.delete("/api/companies/{company_id}")
def delete_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """
    Remove uma empresa
    """
    try:
        db_company = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.id == company_id).first()
        if not db_company:
            raise HTTPException(status_code=404, detail="Empresa não encontrada")
        
        db.delete(db_company)
        db.commit()
        return {"message": "Empresa removida com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao remover empresa: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao remover empresa: {str(e)}")


# ==================== EMPLOYEES ====================

@app.get("/api/employees")
def get_employees(
    company_id: int = None,
    page: int = 1,
    per_page: int = 100,
    search: str = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Lista funcionários do usuário logado (filtrado por user_id)
    """
    try:
        # FILTRAR POR USUÁRIO LOGADO!
        query = db.query(models.IdeTrab).filter(
            models.IdeTrab.user_id == current_user.id
        )
        
        # FILTRAR POR EMPRESA!
        if company_id:
            query = query.filter(models.IdeTrab.company_id == company_id)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(models.IdeTrab.cpfTrab.like(search_term))
        
        total = query.count()
        employees = query.offset((page - 1) * per_page).limit(per_page).all()
        
        return {
            "items": [
                {
                    "id": e.id,
                    "cpf": e.cpfTrab,
                    "nome": e.observacao or '',
                    "data_nascimento": e.data_nascimento or '',
                    "has_installment": e.has_installment or False,
                    "installment_type": e.installment_type or '',
                    "num_installments": e.num_installments or 0,
                    "tem_caepf": e.tem_caepf,
                    "caepf_numero": e.caepf_numero or '',
                    "caepf_tipo": e.caepf_tipo or ''
                } for e in employees
            ],
            "total": total,
            "page": page,
            "per_page": per_page
        }
    except Exception as e:
        logging.error(f"Erro ao buscar funcionários: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar funcionários: {str(e)}")


@app.post("/api/employees")
def create_employee(
    employee: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Cria um novo funcionário NA EMPRESA
    """
    try:
        cpf = employee.get('cpf', '').replace('.', '').replace('-', '')
        company_id = employee.get('company_id')
        
        if not company_id:
            raise HTTPException(status_code=400, detail="company_id é obrigatório")
        
        # Verificar se CPF já existe NESTA EMPRESA
        existing = db.query(models.IdeTrab).filter(
            models.IdeTrab.cpfTrab == cpf,
            models.IdeTrab.company_id == company_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="CPF já cadastrado nesta empresa")
        
        new_employee = models.IdeTrab(
            cpfTrab=cpf,
            observacao=employee.get('nome', ''),
            company_id=company_id,
            data_nascimento=employee.get('data_nascimento', ''),
            user_id=current_user.id,  # SALVAR USUARIO CRIADOR
            # Dados do CAEPF (se enviados)
            tem_caepf=employee.get('tem_caepf'),
            caepf_numero=employee.get('caepf_numero'),
            caepf_tipo=employee.get('caepf_tipo')
        )
        db.add(new_employee)
        db.commit()
        db.refresh(new_employee)
        
        return {"message": "Funcionário criado com sucesso", "id": new_employee.id}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao criar funcionário: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao criar funcionário: {str(e)}")


@app.put("/api/employees/{employee_id}")
def update_employee(
    employee_id: int,
    employee: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Atualiza um funcionário existente
    """
    try:
        db_employee = db.query(models.IdeTrab).filter(models.IdeTrab.id == employee_id).first()
        if not db_employee:
            raise HTTPException(status_code=404, detail="Funcionário não encontrado")
        
        if 'nome' in employee:
            db_employee.observacao = employee['nome']
        if 'data_nascimento' in employee:
            db_employee.data_nascimento = employee['data_nascimento']
        # Dados do CAEPF
        if 'tem_caepf' in employee and employee['tem_caepf'] is not None:
            db_employee.tem_caepf = employee['tem_caepf']
        if 'caepf_numero' in employee:
            db_employee.caepf_numero = employee['caepf_numero']
        if 'caepf_tipo' in employee:
            db_employee.caepf_tipo = employee['caepf_tipo']
        
        db.commit()
        return {"message": "Funcionário atualizado com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao atualizar funcionário: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao atualizar funcionário: {str(e)}")


@app.delete("/api/employees/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """
    Remove um funcionário
    """
    try:
        db_employee = db.query(models.IdeTrab).filter(models.IdeTrab.id == employee_id).first()
        if not db_employee:
            raise HTTPException(status_code=404, detail="Funcionário não encontrado")
        
        db.delete(db_employee)
        db.commit()
        return {"message": "Funcionário removido com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao remover funcionário: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao remover funcionário: {str(e)}")


@app.get("/api/employees/{employee_id}")
def get_employee_by_id(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Busca um funcionário por ID
    """
    try:
        employee = db.query(models.IdeTrab).filter(models.IdeTrab.id == employee_id).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Funcionário não encontrado")
        
        return {
            "id": employee.id,
            "cpf": employee.cpfTrab,
            "nome": employee.observacao or '',
            "data_nascimento": employee.data_nascimento or '',
            "has_installment": employee.has_installment or False,
            "installment_type": employee.installment_type or '',
            "num_installments": employee.num_installments or 0
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao buscar funcionário: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar funcionário: {str(e)}")


@app.get("/api/companies/{company_id}")
def get_company_by_id(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Busca uma empresa por ID
    """
    try:
        company = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.id == company_id).first()
        if not company:
            raise HTTPException(status_code=404, detail="Empresa não encontrada")
        
        return {
            "id": company.id,
            "cnpj": company.nrinsc,
            "tp_insc": company.tplnsc or 1,  # 1=CNPJ, 2=CPF
            "nome": company.nome or company.nome_fantasia or company.razao_social or '',
            "razao_social": company.razao_social or '',
            "nome_fantasia": company.nome_fantasia or '',
            "cod_cnae": company.codCNAE or '',
            "nat_jur": company.natJur or ''
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao buscar empresa: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar empresa: {str(e)}")


# ==================== RASCUNHOS S-2500 (SQLite) ====================

def _processo_to_dict(p):
    """Converte S2500Processo ORM para dict — table-centric.
    Dados de envio vêm de S2500ReposWebService (se houver).
    """
    import json as json_lib

    # Buscar dados de S2500InfoProcesso (via backref)
    info_proc = p.info_processo_s2500[0] if p.info_processo_s2500 else None

    # Buscar dados de assinatura (ideResp) do S2500IdeEmpregador
    ide_emp = p.ide_empregador_s2500[0] if p.ide_empregador_s2500 else None

    # Buscar nmTrab das tabelas normalizadas
    ide_trab = p.ide_trab_s2500[0] if p.ide_trab_s2500 else None

    # Buscar último registro de envio (se houver)
    repo = p.repos_envios[-1] if p.repos_envios else None

    result = {
        "id": str(p.id),
        "company_id": p.company_id,
        "employee_id": p.employee_id,
        "cpfTrab": p.cpf_trab,
        "nmTrab": p.nm_trab or (ide_trab.nmTrab if ide_trab else None),
        "nrProcTrab": p.nr_proc_trab,
        "cnpj": p.nr_insc or (ide_emp.nrInsc if ide_emp else None),
        "origem": info_proc.origem if info_proc else None,
        "dtSentenca": info_proc.dtSent if info_proc else None,
        "status": p.status,
        "createdAt": p.created_at.isoformat() if p.created_at else None,
        "updatedAt": p.updated_at.isoformat() if p.updated_at else None,
        "createdBy": p.username,
        "periodos": p.periodos,
        # Dados de assinatura (ideResp) para herança S-2501
        "ideResp_tpInsc": ide_emp.ideResp_tpInsc if ide_emp else None,
        "ideResp_nrInsc": ide_emp.ideResp_nrInsc if ide_emp else None,
    }

    # Campos de envio — vêm do repositório (S2500ReposWebService)
    if repo:
        result.update({
            "xmlContent": repo.xml_gerado,
            "xml_path": repo.xml_path,
            "xml_raw_path": repo.xml_raw_path,
            "signed_at": repo.signed_at.isoformat() if repo.signed_at else None,
            "signed_by": repo.signed_by,
            "certificado_usado": repo.certificado_usado,
            "sent_at": repo.sent_at.isoformat() if repo.sent_at else None,
            "sent_by": repo.sent_by,
            "ambiente": repo.ambiente,
            "protocolo": repo.protocolo,
            "nr_recibo": repo.nrorecibo,
            "dh_recepcao": repo.dh_recepcao,
            "descricao_resposta": repo.descricao_resposta,
            "ocorrencias": repo.ocorrencias,
            "retorno_completo": repo.retorno_completo,
            "s5501_xml": repo.s5501_xml,
            "s5501_path": repo.s5501_path,
            "s5501_baixado_em": repo.s5501_baixado_em.isoformat() if repo.s5501_baixado_em else None,
            "recibos": json_lib.loads(repo.recibos) if repo.recibos else None,
            "nrRecArqBase": repo.nr_rec_arq_base,
            "consulta_status": repo.consulta_status,
            "consulta_erro": repo.consulta_erro,
            "esocial_response": repo.esocial_response,
            "esocial_protocol": repo.esocial_protocol,
            "send_error": repo.send_error,
            "error_message": repo.error_message,
        })
    else:
        result.update({
            "xmlContent": None, "xml_path": None, "xml_raw_path": None,
            "signed_at": None, "signed_by": None, "certificado_usado": None,
            "sent_at": None, "sent_by": None, "ambiente": None,
            "protocolo": None, "nr_recibo": None, "dh_recepcao": None,
            "descricao_resposta": None, "ocorrencias": None, "retorno_completo": None,
            "s5501_xml": None, "s5501_path": None, "s5501_baixado_em": None,
            "recibos": None, "nrRecArqBase": None, "consulta_status": None,
            "consulta_erro": None, "esocial_response": None, "esocial_protocol": None,
            "send_error": None, "error_message": None,
        })

    return result


def _reconstruct_form_data_from_tables(db: Session, processo_id: int) -> dict:
    """
    Reconstrói o formData completo a partir das tabelas normalizadas S-2500.
    Inverso de _sync_s2500_processo_to_tables().
    
    Retorna o mesmo dict que o frontend espera (compatível com INITIAL_FORM_DATA do WizardContext).
    Não usa fallback para JSON blob — dados vêm exclusivamente das tabelas normalizadas.
    """
    import json as json_lib

    # Buscar o processo
    processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
    if not processo:
        return {}

    # 1. ideEvento
    ide_evento_row = db.query(models.S2500IdeEvento).filter(
        models.S2500IdeEvento.processo_id == processo_id
    ).first()

    # Se não tem dados normalizados, retornar estrutura vazia
    if not ide_evento_row:
        logging.info(f"[Reconstruct] Processo {processo_id}: sem dados normalizados — retornando estrutura vazia")
        return {}

    ide_evento = {
        "indRetif": ide_evento_row.indRetif or "1",
        "tpAmb": ide_evento_row.tpAmb or "2",
        "procEmi": ide_evento_row.procEmi or "1",
        "verProc": ide_evento_row.verProc or "1.0",
        "nrRecibo": ide_evento_row.nrRecibo or ""
    }

    # 2. ideEmpregador
    ide_emp_row = db.query(models.S2500IdeEmpregador).filter(
        models.S2500IdeEmpregador.processo_id == processo_id
    ).first()
    ide_empregador = {
        "tpInsc": ide_emp_row.tpInsc or "1" if ide_emp_row else "1",
        "nrInsc": ide_emp_row.nrInsc or "" if ide_emp_row else "",
        "ideResp": None
    }
    if ide_emp_row and (ide_emp_row.ideResp_tpInsc or ide_emp_row.ideResp_nrInsc):
        ide_empregador["ideResp"] = {
            "tpInsc": ide_emp_row.ideResp_tpInsc or "",
            "nrInsc": ide_emp_row.ideResp_nrInsc or "",
            "dtAdmRespDir": ide_emp_row.ideResp_dtAdmRespDir or "",
            "matRespDir": ide_emp_row.ideResp_matRespDir or ""
        }

    # 3. infoProcesso + dadosCompl
    info_proc_row = db.query(models.S2500InfoProcesso).filter(
        models.S2500InfoProcesso.processo_id == processo_id
    ).first()
    info_processo = {
        "origem": info_proc_row.origem or "" if info_proc_row else "",
        "nrProcTrab": info_proc_row.nrProcTrab or "" if info_proc_row else "",
        "obsProcTrab": info_proc_row.obsProcTrab or "" if info_proc_row else "",
        "dadosCompl": {
            "infoProcJud": {
                "dtSent": info_proc_row.dtSent or "" if info_proc_row else "",
                "ufVara": info_proc_row.ufVara or "" if info_proc_row else "",
                "codMunic": info_proc_row.codMunic or "" if info_proc_row else "",
                "idVara": info_proc_row.idVara or "" if info_proc_row else ""
            },
            "infoCCP": {
                "dtCCP": info_proc_row.dtCCP or "" if info_proc_row else "",
                "tpCCP": info_proc_row.tpCCP or "" if info_proc_row else "",
                "cnpjCCP": info_proc_row.cnpjCCP or "" if info_proc_row else ""
            }
        }
    }

    # 4. ideTrab
    ide_trab_row = db.query(models.S2500IdeTrab).filter(
        models.S2500IdeTrab.processo_id == processo_id
    ).first()
    ide_trab = {
        "cpfTrab": ide_trab_row.cpfTrab or "" if ide_trab_row else "",
        "nmTrab": ide_trab_row.nmTrab or "" if ide_trab_row else "",
        "dtNascto": ide_trab_row.dtNascto or "" if ide_trab_row else "",
        "ideSeqTrab": "1"
    }

    # 5. infoContr (pode ter múltiplos, mas wizard atual usa 1)
    info_contr_rows = db.query(models.S2500InfoContr).filter(
        models.S2500InfoContr.processo_id == processo_id
    ).all()

    # Se tem contratos, reconstruir o primeiro (wizard atual sempre usa 1)
    if info_contr_rows:
        contr = info_contr_rows[0]

        # 5a. ideEstab
        estab_row = db.query(models.S2500IdeEstab).filter(
            models.S2500IdeEstab.info_contr_id == contr.id
        ).first()

        # 5b. idePeriodo
        periodo_rows = db.query(models.S2500IdePeriodo).filter(
            models.S2500IdePeriodo.info_contr_id == contr.id
        ).order_by(models.S2500IdePeriodo.perRef).all()

        # Reconstruir periodos
        periodos_list = []
        for per in periodo_rows:
            periodo_dict = {
                "perRef": per.perRef or "",
                "baseCalculo": {
                    "vrBcCpMensal": per.vrBcCpMensal or "",
                    "vrInss": per.vrInss or "",
                    "vrBcCp13": per.vrBcCp13 or "",
                    "vrInss13": per.vrInss13 or "",
                    "infoAgNocivo": {"grauExp": per.infoAgNocivo} if per.infoAgNocivo else None
                },
                "infoFGTS": {
                    "vrBcFGTSProcTrab": per.vrBcFGTSProcTrab or "",
                    "vrBcFGTSSefip": per.vrBcFGTSSefip or "",
                    "vrBcFGTSDecAnt": per.vrBcFGTSDecAnt or ""
                } if (per.vrBcFGTSProcTrab or per.vrBcFGTSSefip or per.vrBcFGTSDecAnt) else None,
                "baseMudCateg": {
                    "vrBcCPrev": per.vrBcCPrev or ""
                } if per.vrBcCPrev else {},
                "infoInterm": [{"dia": ii.dia, "hrsTrab": ii.hrsTrab or ""} for ii in per.info_interm]
            }
            periodos_list.append(periodo_dict)

        # Reconstruir ideEstab
        ide_estab = {
            "tpInsc": estab_row.tpInsc or "1" if estab_row else "1",
            "nrInsc": estab_row.nrInsc or "" if estab_row else "",
            "infoVlr": {
                "compIni": estab_row.compIni or "" if estab_row else "",
                "compFim": estab_row.compFim or "" if estab_row else "",
                "indReperc": estab_row.indReperc or "" if estab_row else "",
                "indenSD": estab_row.indenSD or "" if estab_row else "",
                "indenAbono": estab_row.indenAbono or "" if estab_row else "",
                "abono": [{"anoBase": a.anoBase} for a in estab_row.abonos] if estab_row else [],
                "idePeriodo": periodos_list
            }
        }

        # 5c. remuneracao (da tabela s2500_remuneracao)
        remun_rows = db.query(models.S2500Remuneracao).filter(
            models.S2500Remuneracao.info_contr_id == contr.id
        ).order_by(models.S2500Remuneracao.dtRemun).all()
        remun_list = []
        for remun in remun_rows:
            remun_dict = {
                "id": remun.id,
                "dtRemun": remun.dtRemun or "",
                "vrSalFx": remun.vrSalFx or "",
                "undSalFixo": remun.undSalFixo or "5",
                "dscSalVar": remun.dscSalVar or ""
            }
            remun_list.append(remun_dict)

        # Reconstruir infoContr completo
        info_contr = {
            "tpContr": contr.tpContr or "",
            "indContr": contr.indContr or "",
            "dtAdmOrig": contr.dtAdmOrig or "",
            "indReint": contr.indReint or "",
            "indCateg": contr.indCateg or "",
            "indNatAtiv": contr.indNatAtiv or "",
            "indMotDeslig": contr.indMotDeslig or "",
            "matricula": contr.matricula or "",
            "codCateg": contr.codCateg or "",
            "dtInicio": contr.dtInicio or "",
            "indUnic": contr.indUnic or "",
            "infoCompl": {
                "codCBO": contr.codCBO or "",
                "natAtividade": contr.natAtividade or "",
                "remuneracao": remun_list,
                "infoVinc": {
                    "tpRegTrab": contr.tpRegTrab or "",
                    "tpRegPrev": contr.tpRegPrev or "",
                    "dtAdm": contr.dtAdm or "",
                    "tmpParc": contr.tmpParc or "",
                    "duracao": {
                        "tpContr": contr.dur_tpContr or "",
                        "dtTerm": contr.dur_dtTerm or "",
                        "clauAssec": contr.dur_clauAssec or "",
                        "objDet": contr.dur_objDet or ""
                    },
                    "observacoes": [{"observacao": o.observacao} for o in contr.observacoes],
                    "sucessaoVinc": {
                        "tpInsc": contr.sucessaoVinc_tpInsc or "",
                        "nrInsc": contr.sucessaoVinc_nrInsc or "",
                        "matricAnt": contr.sucessaoVinc_matricAnt or "",
                        "dtAdm": contr.sucessaoVinc_dtAdm or ""
                    } if (contr.sucessaoVinc_tpInsc or contr.sucessaoVinc_nrInsc) else None,
                    "infoDeslig": {
                        "dtDeslig": contr.dtDeslig or "",
                        "mtvDeslig": contr.mtvDeslig or "",
                        "mtvDesligTSV": contr.mtvDesligTSV or "",
                        "dtProjFimAPI": contr.dtProjFimAPI or "",
                        "pensAlim": contr.pensAlim or "",
                        "percAliment": contr.percAliment or "",
                        "vrAlim": contr.vrAlim or ""
                    },
                    "infoTerm": {
                        "dtTerm": contr.infoTerm_dtTerm or "",
                        "mtvDesligTSV": contr.infoTerm_mtvDesligTSV or ""
                    } if contr.infoTerm_dtTerm else None
                }
            },
            "mudCategAtiv": [{"codCateg": m.codCateg, "natAtividade": m.natAtividade or "", "dtMudCategAtiv": m.dtMudCategAtiv} for m in contr.mud_categ_ativ],
            "unicContr": [{"matUnic": u.matUnic, "codCateg": u.codCateg, "dtInicio": u.dtInicio} for u in contr.unic_contr],
            "ideEstab": ide_estab
        }
    else:
        # Sem contratos — estrutura vazia
        info_contr = {
            "tpContr": "", "indContr": "", "dtAdmOrig": "", "indReint": "",
            "indCateg": "", "indNatAtiv": "", "indMotDeslig": "",
            "matricula": "", "codCateg": "", "dtInicio": "", "indUnic": "",
            "infoCompl": {
                "codCBO": "", "natAtividade": "", "remuneracao": [],
                "infoVinc": {
                    "tpRegTrab": "", "tpRegPrev": "", "dtAdm": "", "tmpParc": "",
                    "duracao": {"tpContr": "", "dtTerm": "", "clauAssec": "", "objDet": ""},
                    "observacoes": [], "sucessaoVinc": None,
                    "infoDeslig": {"dtDeslig": "", "mtvDeslig": "", "mtvDesligTSV": "",
                                   "dtProjFimAPI": "", "pensAlim": "", "percAliment": "", "vrAlim": ""},
                    "infoTerm": None
                }
            },
            "mudCategAtiv": [], "unicContr": [],
            "ideEstab": {
                "tpInsc": "1", "nrInsc": "",
                "infoVlr": {"compIni": "", "compFim": "", "indReperc": "",
                             "indenSD": "", "indenAbono": "", "abono": [], "idePeriodo": []}
            }
        }

    # 6. infoBaseTrib (legado — reconstruir a partir dos periodos se existirem)
    info_base_trib = {
        "periodos": periodos_list if info_contr_rows else []
    }

    # 7. xmlGerado e validacao — do repositório de envio (se houver)
    repo = processo.repos_envios[-1] if processo.repos_envios else None
    xml_gerado = repo.xml_gerado if repo else None
    validacao = {"errors": [], "warnings": [], "isValid": False}

    form_data = {
        "ideEvento": ide_evento,
        "ideEmpregador": ide_empregador,
        "infoProcesso": info_processo,
        "ideTrab": ide_trab,
        "infoContr": info_contr,
        "infoBaseTrib": info_base_trib,
        "validacao": validacao,
        "xmlGerado": xml_gerado
    }

    logging.info(f"[Reconstruct] Processo {processo_id}: formData reconstruído com sucesso das tabelas normalizadas "
                 f"({len(periodos_list) if info_contr_rows else 0} períodos)")

    return form_data

@app.get("/api/s2500/processos")
def get_s2500_processos(
    company_id: int = None,
    employee_id: int = None,
    cpf: str = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Lista processos S-2500 do SQLite.
    Filtra por company_id E/OU cpf para garantir isolamento por empresa.
    """
    try:
        query = db.query(models.S2500Processo)
        
        if company_id:
            query = query.filter(models.S2500Processo.company_id == str(company_id))
        if employee_id:
            query = query.filter(models.S2500Processo.employee_id == str(employee_id))
        if cpf:
            cpf_clean = cpf.replace(".", "").replace("-", "")
            query = query.filter(models.S2500Processo.cpf_trab == cpf_clean)
        
        processos = query.order_by(models.S2500Processo.created_at.desc()).limit(100).all()
        
        result = [_processo_to_dict(p) for p in processos]
        
        return {"processos": result, "total": len(result)}
    except Exception as e:
        logging.error(f"Erro ao buscar processos: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar processos: {str(e)}")


@app.get("/api/s2500/drafts")
def get_s2500_drafts_compat(
    company_id: int = None,
    employee_id: int = None,
    cpf: str = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Alias legado — redireciona para /api/s2500/processos."""
    return get_s2500_processos(company_id=company_id, employee_id=employee_id, cpf=cpf, db=db, current_user=current_user)


@app.post("/api/s2500/draft")
def save_s2500_draft(
    draft_data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    DEPRECATED — Endpoint legado que salva via JSON payload.
    Use POST /api/s2500/processos + POST /api/s2500/{id}/save-all para salvar via tabelas normalizadas.
    
    Mantido temporariamente para compatibilidade — agora grava em S2500Processo + tabelas normalizadas.
    """
    logging.warning("⚠️ POST /api/s2500/draft CHAMADO — endpoint DEPRECATED! "
                    f"Caller: user={current_user.username}. "
                    "Use POST /api/s2500/processos + POST /api/s2500/{{id}}/save-all.")
    try:
        import json as json_lib
        from datetime import datetime, timedelta
        
        company_id = draft_data.get("company_id")
        employee_id = draft_data.get("employee_id")
        form_data = draft_data.get("formData", {})
        
        # Extrair CPF do trabalhador do formData
        cpf_trab = form_data.get("ideTrab", {}).get("cpfTrab", "").replace(".", "").replace("-", "")
        nr_proc_trab = form_data.get("infoProcesso", {}).get("nrProcTrab", "")
        
        # Determinar STATUS: se tem XML gerado, status = "generated"
        has_xml = bool(form_data.get("xmlGerado"))
        status_to_save = "generated" if has_xml else draft_data.get("status", "rascunho")
        
        periodos = len(form_data.get("infoBaseTrib", {}).get("periodos", []))
        
        # Se já existe processo para esta empresa+funcionário+processo, atualizar
        query = db.query(models.S2500Processo).filter(
            models.S2500Processo.company_id == str(company_id),
            models.S2500Processo.employee_id == str(employee_id)
        )
        if nr_proc_trab:
            query = query.filter(models.S2500Processo.nr_proc_trab == nr_proc_trab)
        
        existing = query.first()
        
        if existing:
            processo_id = str(existing.id)
            
            # LIMPAR HISTÓRICO se XML foi modificado
            repos = db.query(models.S2500ReposWebService).filter(
                models.S2500ReposWebService.processo_id == existing.id
            ).first()
            
            if repos and repos.xml_gerado:
                new_xml = form_data.get("xmlGerado", "")
                if new_xml and repos.xml_gerado != new_xml:
                    status_to_save = "rascunho"
                    repos.xml_path = None
                    repos.xml_raw_path = None
                    repos.signed_at = None
                    repos.signed_by = None
                    repos.certificado_usado = None
                    repos.sent_at = None
                    repos.sent_by = None
                    repos.descricao_resposta = None
                    repos.protocolo = None
                    repos.error_message = None
                    repos.error_at = None
                    logging.info(f"XML modificado - historico de assinatura/envio limpo: {processo_id}")
            
            existing.cpf_trab = cpf_trab
            existing.nr_proc_trab = nr_proc_trab
            existing.nm_trab = form_data.get("ideTrab", {}).get("nmTrab") or existing.nm_trab
            existing.nr_insc = form_data.get("ideEmpregador", {}).get("nrInsc") or existing.nr_insc
            existing.status = status_to_save
            existing.periodos = periodos
            existing.updated_at = datetime.utcnow()
            db.commit()
            logging.info(f"Processo S-2500 atualizado (via legado): {processo_id}")
        else:
            new_processo = models.S2500Processo(
                company_id=str(company_id),
                employee_id=str(employee_id),
                cpf_trab=cpf_trab,
                nr_proc_trab=nr_proc_trab,
                nm_trab=form_data.get("ideTrab", {}).get("nmTrab", ""),
                nr_insc=form_data.get("ideEmpregador", {}).get("nrInsc", ""),
                status=status_to_save,
                username=current_user.username,
                periodos=periodos,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(new_processo)
            db.commit()
            db.refresh(new_processo)
            processo_id = str(new_processo.id)
            logging.info(f"Processo S-2500 criado (via legado): {processo_id}")
        
        # ATUALIZAR CACHE S-2500 -> S-2501
        if cpf_trab and company_id:
            try:
                info_contr = form_data.get("infoContr", {})
                ide_trab = form_data.get("ideTrab", {})
                info_processo = form_data.get("infoProcesso", {})
                ide_empregador = form_data.get("ideEmpregador", {})
                
                cache_entry = db.query(models.S2500WorkerCache).filter(
                    models.S2500WorkerCache.cpf == cpf_trab,
                    models.S2500WorkerCache.company_id == str(company_id)
                ).first()
                
                if cache_entry:
                    cache_entry.cod_categ = info_contr.get("codCateg", "")
                    cache_entry.tp_contr = info_contr.get("tpContr", "")
                    cache_entry.ind_contr = info_contr.get("indContr", "")
                    cache_entry.matricula = info_contr.get("matricula", "")
                    cache_entry.dt_inicio = info_contr.get("dtInicio", "")
                    cache_entry.nm_trab = ide_trab.get("nmTrab", "")
                    cache_entry.dt_nascto = ide_trab.get("dtNascto", "")
                    cache_entry.nr_proc_trab = info_processo.get("nrProcTrab", "")
                    cache_entry.tp_trib = info_processo.get("tpTrib", "")
                    cache_entry.origem = info_processo.get("origem", "")
                    cache_entry.nr_insc_empregador = ide_empregador.get("nrInsc", "")
                    cache_entry.source = "S-2500"
                    cache_entry.processo_id = processo_id
                    cache_entry.cached_at = datetime.utcnow()
                    cache_entry.expires_at = datetime.utcnow() + timedelta(days=90)
                    cache_entry.cached_by = current_user.username
                else:
                    cache_entry = models.S2500WorkerCache(
                        cpf=cpf_trab,
                        company_id=str(company_id),
                        cod_categ=info_contr.get("codCateg", ""),
                        tp_contr=info_contr.get("tpContr", ""),
                        ind_contr=info_contr.get("indContr", ""),
                        matricula=info_contr.get("matricula", ""),
                        dt_inicio=info_contr.get("dtInicio", ""),
                        nm_trab=ide_trab.get("nmTrab", ""),
                        dt_nascto=ide_trab.get("dtNascto", ""),
                        nr_proc_trab=info_processo.get("nrProcTrab", ""),
                        tp_trib=info_processo.get("tpTrib", ""),
                        origem=info_processo.get("origem", ""),
                        nr_insc_empregador=ide_empregador.get("nrInsc", ""),
                        source="S-2500",
                        processo_id=processo_id,
                        cached_at=datetime.utcnow(),
                        expires_at=datetime.utcnow() + timedelta(days=90),
                        cached_by=current_user.username
                    )
                    db.add(cache_entry)
                
                db.commit()
                logging.info(f"Cache S-2500->S-2501 atualizado para CPF {cpf_trab[:3]}***")
                
            except Exception as cache_err:
                logging.warning(f"Erro ao atualizar cache S-2500->S-2501: {cache_err}")
        
        # SINCRONIZAR para tabelas normalizadas S-2500
        try:
            _sync_s2500_processo_to_tables(db, int(processo_id), form_data)
            logging.info(f"Tabelas normalizadas S-2500 atualizadas para processo {processo_id}")
        except Exception as sync_err:
            logging.warning(f"Erro ao sincronizar tabelas S-2500: {sync_err}", exc_info=True)
        
        return {"success": True, "id": processo_id, "draft_id": processo_id, "message": "Rascunho salvo com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao salvar rascunho: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao salvar rascunho: {str(e)}")


def _extract_grau_exp(info_ag_nocivo):
    """Extrai grauExp de infoAgNocivo (pode ser string, dict ou None)."""
    if not info_ag_nocivo:
        return None
    if isinstance(info_ag_nocivo, dict):
        return str(info_ag_nocivo.get("grauExp", "")) or None
    return str(info_ag_nocivo)


def _sync_s2500_processo_to_tables(db: Session, processo_id: int, form_data: dict):
    """
    Sincroniza os dados do formData dict para tabelas normalizadas S-2500.
    Estratégia DELETE ALL + INSERT (aceitável para save-all bulk).
    Chamado por: POST /save-all.
    Os endpoints granulares (/ide-evento, /ide-empregador, etc.) já fazem upsert individual.
    """
    from sqlalchemy import delete

    # 1. Limpar dados anteriores deste processo
    # IMPORTANTE: IdeEstab NÃO tem processo_id (tem info_contr_id FK) — deletar via subquery ANTES de InfoContr
    info_contr_ids = [c.id for c in db.query(models.S2500InfoContr.id).filter(
        models.S2500InfoContr.processo_id == processo_id
    ).all()]
    if info_contr_ids:
        db.query(models.S2500Remuneracao).filter(
            models.S2500Remuneracao.info_contr_id.in_(info_contr_ids)
        ).delete(synchronize_session=False)
        db.query(models.S2500IdeEstab).filter(
            models.S2500IdeEstab.info_contr_id.in_(info_contr_ids)
        ).delete(synchronize_session=False)
        # Normalização: limpar tabelas filhas de info_contr
        db.query(models.S2500Observacao).filter(
            models.S2500Observacao.info_contr_id.in_(info_contr_ids)
        ).delete(synchronize_session=False)
        db.query(models.S2500MudCategAtiv).filter(
            models.S2500MudCategAtiv.info_contr_id.in_(info_contr_ids)
        ).delete(synchronize_session=False)
        db.query(models.S2500UnicContr).filter(
            models.S2500UnicContr.info_contr_id.in_(info_contr_ids)
        ).delete(synchronize_session=False)
    db.query(models.S2500IdePeriodo).filter(models.S2500IdePeriodo.processo_id == processo_id).delete()
    db.query(models.S2500InfoContr).filter(models.S2500InfoContr.processo_id == processo_id).delete()
    db.query(models.S2500IdeTrab).filter(models.S2500IdeTrab.processo_id == processo_id).delete()
    db.query(models.S2500InfoProcesso).filter(models.S2500InfoProcesso.processo_id == processo_id).delete()
    db.query(models.S2500IdeEmpregador).filter(models.S2500IdeEmpregador.processo_id == processo_id).delete()
    db.query(models.S2500IdeEvento).filter(models.S2500IdeEvento.processo_id == processo_id).delete()
    db.flush()

    # 2. ideEvento
    ide_evento = form_data.get("ideEvento", {})
    db_ide_evento = models.S2500IdeEvento(
        processo_id=processo_id,
        indRetif=ide_evento.get("indRetif"),
        nrRecibo=ide_evento.get("nrRecibo") or None,
        tpAmb=ide_evento.get("tpAmb"),
        procEmi=ide_evento.get("procEmi"),
        verProc=ide_evento.get("verProc"),
    )
    db.add(db_ide_evento)

    # 3. ideEmpregador
    ide_empregador = form_data.get("ideEmpregador", {})
    ide_resp = ide_empregador.get("ideResp") or {}
    db_ide_empregador = models.S2500IdeEmpregador(
        processo_id=processo_id,
        tpInsc=ide_empregador.get("tpInsc"),
        nrInsc=ide_empregador.get("nrInsc"),
        ideResp_tpInsc=ide_resp.get("tpInsc") if ide_resp else None,
        ideResp_nrInsc=ide_resp.get("nrInsc") if ide_resp else None,
        ideResp_dtAdmRespDir=ide_resp.get("dtAdmRespDir") if ide_resp else None,
        ideResp_matRespDir=ide_resp.get("matRespDir") if ide_resp else None,
    )
    db.add(db_ide_empregador)

    # 4. infoProcesso + dadosCompl
    info_processo = form_data.get("infoProcesso", {})
    dados_compl = info_processo.get("dadosCompl", {})
    info_proc_jud = dados_compl.get("infoProcJud", {}) if dados_compl else {}
    info_ccp = dados_compl.get("infoCCP", {}) if dados_compl else {}
    db_info_processo = models.S2500InfoProcesso(
        processo_id=processo_id,
        origem=info_processo.get("origem"),
        nrProcTrab=info_processo.get("nrProcTrab"),
        obsProcTrab=info_processo.get("obsProcTrab") or None,
        dtSent=info_proc_jud.get("dtSent") if info_proc_jud else None,
        ufVara=info_proc_jud.get("ufVara") if info_proc_jud else None,
        codMunic=info_proc_jud.get("codMunic") if info_proc_jud else None,
        idVara=info_proc_jud.get("idVara") if info_proc_jud else None,
        dtCCP=info_ccp.get("dtCCP") if info_ccp else None,
        tpCCP=info_ccp.get("tpCCP") if info_ccp else None,
        cnpjCCP=info_ccp.get("cnpjCCP") if info_ccp else None,
    )
    db.add(db_info_processo)

    # 5. ideTrab
    ide_trab = form_data.get("ideTrab", {})
    db_ide_trab = models.S2500IdeTrab(
        processo_id=processo_id,
        cpfTrab=(ide_trab.get("cpfTrab") or "").replace(".", "").replace("-", ""),
        nmTrab=ide_trab.get("nmTrab"),
        dtNascto=ide_trab.get("dtNascto"),
    )
    db.add(db_ide_trab)
    db.flush()  # Gera db_ide_trab.id

    # 6. infoContr (pode ter até 99 contratos, mas normalmente 1)
    info_contr = form_data.get("infoContr", {})
    # Se for dict único (Wizard atual), tratar como lista de 1
    contratos_list = [info_contr] if isinstance(info_contr, dict) else (info_contr or [])

    for contr in contratos_list:
        if not contr:
            continue
        info_compl = contr.get("infoCompl", {}) or {}
        info_vinc = info_compl.get("infoVinc", {}) or {}
        duracao = info_vinc.get("duracao", {}) or {}
        info_deslig = info_vinc.get("infoDeslig", {}) or {}
        suces = info_vinc.get("sucessaoVinc") or {}
        info_term = info_compl.get("infoTerm") or {}
        import json as _json_contr

        # Preservar matrícula existente se frontend não enviou
        # (tpContr=5 com indContr=S precisa de matrícula do S-2200 no RET)
        matricula_form = contr.get("matricula") or None
        if not matricula_form:
            # Tentar recuperar do XML anterior aceito (repos_web_service)
            repos_existing = db.query(models.S2500ReposWebService).filter(
                models.S2500ReposWebService.processo_id == processo_id
            ).first()
            if repos_existing and repos_existing.xml_gerado:
                import re as _re_matr
                m = _re_matr.search(r'<matricula>([^<]+)</matricula>', repos_existing.xml_gerado)
                if m:
                    matricula_form = m.group(1)
                    logging.info(f"[SAVE-ALL] Matrícula preservada do XML anterior: {matricula_form}")

        db_contr = models.S2500InfoContr(
            processo_id=processo_id,
            ide_trab_id=db_ide_trab.id,
            tpContr=contr.get("tpContr"),
            indContr=contr.get("indContr"),
            indUnic=contr.get("indUnic") or None,
            dtAdmOrig=contr.get("dtAdmOrig") or None,
            indReint=contr.get("indReint") or None,
            indCateg=contr.get("indCateg") or None,
            indNatAtiv=contr.get("indNatAtiv") or None,
            indMotDeslig=contr.get("indMotDeslig") or None,
            matricula=matricula_form,
            codCateg=contr.get("codCateg") or None,
            dtInicio=contr.get("dtInicio") or None,
            codCBO=info_compl.get("codCBO") or None,
            natAtividade=info_compl.get("natAtividade") or None,
            tpRegTrab=info_vinc.get("tpRegTrab") or None,
            tpRegPrev=info_vinc.get("tpRegPrev") or None,
            dtAdm=info_vinc.get("dtAdm") or None,
            tmpParc=info_vinc.get("tmpParc") or None,
            dur_tpContr=duracao.get("tpContr") or None,
            dur_dtTerm=duracao.get("dtTerm") or None,
            dur_clauAssec=duracao.get("clauAssec") or None,
            dur_objDet=duracao.get("objDet") or None,
            dtDeslig=info_deslig.get("dtDeslig") or None,
            mtvDeslig=info_deslig.get("mtvDeslig") or None,
            mtvDesligTSV=info_deslig.get("mtvDesligTSV") or None,
            dtProjFimAPI=info_deslig.get("dtProjFimAPI") or None,
            pensAlim=info_deslig.get("pensAlim") or None,
            percAliment=info_deslig.get("percAliment") or None,
            vrAlim=info_deslig.get("vrAlim") or None,
            # sucessaoVinc
            sucessaoVinc_tpInsc=suces.get("tpInsc") or None,
            sucessaoVinc_nrInsc=suces.get("nrInsc") or None,
            sucessaoVinc_matricAnt=suces.get("matricAnt") or None,
            sucessaoVinc_dtAdm=suces.get("dtAdm") or None,
            # infoTerm
            infoTerm_dtTerm=info_term.get("dtTerm") or None,
            infoTerm_mtvDesligTSV=info_term.get("mtvDesligTSV") or None,
        )
        db.add(db_contr)
        db.flush()  # Gera db_contr.id

        # 6a. Observações normalizadas (0-99)
        for obs in (info_vinc.get("observacoes") or []):
            obs_text = obs.get("observacao") if isinstance(obs, dict) else str(obs)
            if obs_text:
                db.add(models.S2500Observacao(info_contr_id=db_contr.id, observacao=obs_text))

        # 6a. mudCategAtiv normalizadas (0-99)
        for mud in (contr.get("mudCategAtiv") or []):
            if isinstance(mud, dict) and mud.get("codCateg"):
                db.add(models.S2500MudCategAtiv(
                    info_contr_id=db_contr.id,
                    codCateg=mud.get("codCateg"),
                    natAtividade=mud.get("natAtividade") or None,
                    dtMudCategAtiv=mud.get("dtMudCategAtiv") or "",
                ))

        # 6a. unicContr normalizadas (0-99)
        for unic in (contr.get("unicContr") or []):
            if isinstance(unic, dict) and unic.get("matUnic"):
                db.add(models.S2500UnicContr(
                    info_contr_id=db_contr.id,
                    matUnic=unic.get("matUnic"),
                    codCateg=unic.get("codCateg") or "",
                    dtInicio=unic.get("dtInicio") or "",
                ))

        # 6b. remuneracao (0-99) — dentro de infoCompl
        remun_list = info_compl.get("remuneracao", []) or []
        for remun in remun_list:
            if not remun or not remun.get("dtRemun"):
                continue
            db_remun = models.S2500Remuneracao(
                info_contr_id=db_contr.id,
                dtRemun=remun.get("dtRemun") or "",
                vrSalFx=remun.get("vrSalFx") or "0",
                undSalFixo=remun.get("undSalFixo") or "5",
                dscSalVar=remun.get("dscSalVar") or None,
            )
            db.add(db_remun)
        if remun_list:
            logging.info(f"S-2500 sync: {len(remun_list)} remuneracao(s) salvas para contrato {db_contr.id}")

        # 7. ideEstab + infoVlr
        ide_estab = contr.get("ideEstab", {}) or {}
        info_vlr = ide_estab.get("infoVlr", {}) or {}
        if ide_estab:
            abono_data = info_vlr.get("abono", [])
            # BUG4 FIX: Se nrInsc do ideEstab vazio, usar nrInsc do ideEmpregador
            estab_nr_insc = (ide_estab.get("nrInsc") or "").replace(".", "").replace("/", "").replace("-", "")
            if not estab_nr_insc:
                estab_nr_insc = (ide_empregador.get("nrInsc") or "").replace(".", "").replace("/", "").replace("-", "")
                logging.info(f"ideEstab.nrInsc vazio — usando ideEmpregador.nrInsc: {estab_nr_insc[:6]}***")
            # XSD: ideEstab.tpInsc só aceita 1(CNPJ), 3(CAEPF), 4(CNO)
            # Se empregador PF (tpInsc=2), converter para 3 (CAEPF)
            estab_tp_insc = ide_estab.get("tpInsc") or ide_empregador.get("tpInsc")
            if estab_tp_insc == "2":
                estab_tp_insc = "3"  # CAEPF
                # Converter CPF (11dig) para formato CAEPF (14dig): CPF[:9] + "00000"
                if len(estab_nr_insc) == 11:
                    estab_nr_insc = estab_nr_insc[:9] + "00000"
                logging.info(f"ideEstab sync: tpInsc 2→3 (CAEPF), nrInsc={estab_nr_insc[:6]}***")
            db_estab = models.S2500IdeEstab(
                info_contr_id=db_contr.id,
                tpInsc=estab_tp_insc,
                nrInsc=estab_nr_insc,
                compIni=info_vlr.get("compIni"),
                compFim=info_vlr.get("compFim"),
                indReperc=info_vlr.get("indReperc"),
                indenSD=info_vlr.get("indenSD"),
                indenAbono=info_vlr.get("indenAbono"),
            )
            db.add(db_estab)
            db.flush()

            # Abonos normalizados (0-99)
            for ab in (abono_data or []):
                ano = ab.get("anoBase") if isinstance(ab, dict) else str(ab)
                if ano:
                    db.add(models.S2500Abono(ide_estab_id=db_estab.id, anoBase=ano))

        # 8. idePeriodo (até 999 períodos)
        periodos = info_vlr.get("idePeriodo", []) or []
        for per in periodos:
            if not per:
                continue
            base_calc = per.get("baseCalculo", {}) or {}
            info_fgts = per.get("infoFGTS", {}) or {}
            base_mud = per.get("baseMudCateg", {}) or {}

            db_periodo = models.S2500IdePeriodo(
                processo_id=processo_id,
                info_contr_id=db_contr.id,
                perRef=per.get("perRef"),
                vrBcCpMensal=base_calc.get("vrBcCpMensal") or None,
                vrInss=base_calc.get("vrInss") or None,
                vrBcCp13=base_calc.get("vrBcCp13") or None,
                vrInss13=base_calc.get("vrInss13") or None,
                infoAgNocivo=_extract_grau_exp(base_calc.get("infoAgNocivo")),
                vrBcFGTSProcTrab=info_fgts.get("vrBcFGTSProcTrab") or None,
                vrBcFGTSSefip=info_fgts.get("vrBcFGTSSefip") or None,
                vrBcFGTSDecAnt=info_fgts.get("vrBcFGTSDecAnt") or None,
                vrBcCPrev=base_mud.get("vrBcCPrev") or None,
            )
            db.add(db_periodo)
            db.flush()

            # infoInterm normalizados (0-31)
            for ii in (per.get("infoInterm") or []):
                if isinstance(ii, dict) and ii.get("dia"):
                    db.add(models.S2500InfoInterm(
                        ide_periodo_id=db_periodo.id,
                        dia=int(ii["dia"]),
                        hrsTrab=ii.get("hrsTrab") or None,
                    ))

    db.commit()
    logging.info(f"S-2500 tabelas normalizadas sincronizadas para processo {processo_id}: "
                 f"{len(periodos)} períodos")


# ==================== ENDPOINTS GRANULARES S-2500 (SEM DRAFT / TABLE-CENTRIC) ====================
# Fase 1: Endpoints granulares que salvam direto nas tabelas normalizadas
# Cada step do wizard tem seu endpoint — não precisa mais do JSON blob intermediário.
# O endpoint legado POST /api/s2500/draft continua funcionando em paralelo.

@app.post("/api/s2500/processos")
def criar_s2500_processo(
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Cria um processo S-2500 vazio (sem dados) e retorna o ID.
    O frontend deve chamar isso ao abrir o wizard pela primeira vez.
    """
    try:
        novo = models.S2500Processo(
            company_id=str(data.get("company_id", "")),
            employee_id=str(data.get("employee_id", "")),
            status="rascunho",
            username=current_user.username,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(novo)
        db.commit()
        db.refresh(novo)
        logging.info(f"[S2500-GRANULAR] Processo criado: id={novo.id}")
        return {"success": True, "id": novo.id, "processo_id": novo.id}
    except Exception as e:
        logging.error(f"Erro ao criar processo S-2500: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/s2500/{processo_id}/ide-evento")
def save_s2500_ide_evento(
    processo_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Step 1 — Salva ideEvento direto na tabela normalizada.
    Upsert: se já existe para este processo_id, atualiza. Senão, cria.
    """
    try:
        # Validar que o processo existe
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")

        existing = db.query(models.S2500IdeEvento).filter(
            models.S2500IdeEvento.processo_id == processo_id
        ).first()

        if existing:
            existing.indRetif = data.get("indRetif")
            existing.nrRecibo = data.get("nrRecibo") or None
            existing.tpAmb = data.get("tpAmb")
            existing.procEmi = data.get("procEmi")
            existing.verProc = data.get("verProc")
        else:
            new_row = models.S2500IdeEvento(
                processo_id=processo_id,
                indRetif=data.get("indRetif"),
                nrRecibo=data.get("nrRecibo") or None,
                tpAmb=data.get("tpAmb"),
                procEmi=data.get("procEmi"),
                verProc=data.get("verProc"),
            )
            db.add(new_row)

        processo.updated_at = datetime.utcnow()
        db.commit()
        logging.info(f"[S2500-GRANULAR] ideEvento salvo para processo {processo_id}")
        return {"success": True, "processo_id": processo_id, "step": "ideEvento"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao salvar ideEvento: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/s2500/{processo_id}/ide-empregador")
def save_s2500_ide_empregador(
    processo_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Step 2 — Salva ideEmpregador direto na tabela normalizada.
    """
    try:
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")

        ide_resp = data.get("ideResp") or {}

        existing = db.query(models.S2500IdeEmpregador).filter(
            models.S2500IdeEmpregador.processo_id == processo_id
        ).first()

        if existing:
            existing.tpInsc = data.get("tpInsc")
            existing.nrInsc = data.get("nrInsc")
            existing.ideResp_tpInsc = ide_resp.get("tpInsc") if ide_resp else None
            existing.ideResp_nrInsc = ide_resp.get("nrInsc") if ide_resp else None
            existing.ideResp_dtAdmRespDir = ide_resp.get("dtAdmRespDir") if ide_resp else None
            existing.ideResp_matRespDir = ide_resp.get("matRespDir") if ide_resp else None
        else:
            new_row = models.S2500IdeEmpregador(
                processo_id=processo_id,
                tpInsc=data.get("tpInsc"),
                nrInsc=data.get("nrInsc"),
                ideResp_tpInsc=ide_resp.get("tpInsc") if ide_resp else None,
                ideResp_nrInsc=ide_resp.get("nrInsc") if ide_resp else None,
                ideResp_dtAdmRespDir=ide_resp.get("dtAdmRespDir") if ide_resp else None,
                ideResp_matRespDir=ide_resp.get("matRespDir") if ide_resp else None,
            )
            db.add(new_row)

        # Atualizar campo indexado na tabela mestre
        nr_insc = (data.get("nrInsc") or "").replace(".", "").replace("/", "").replace("-", "")
        if nr_insc:
            processo.nr_insc = nr_insc
        processo.updated_at = datetime.utcnow()
        db.commit()
        logging.info(f"[S2500-GRANULAR] ideEmpregador salvo para processo {processo_id}")
        return {"success": True, "processo_id": processo_id, "step": "ideEmpregador"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao salvar ideEmpregador: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/s2500/{processo_id}/info-processo")
def save_s2500_info_processo(
    processo_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Step 3 — Salva infoProcesso + dadosCompl direto na tabela normalizada.
    """
    try:
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")

        dados_compl = data.get("dadosCompl", {}) or {}
        info_proc_jud = dados_compl.get("infoProcJud", {}) or {}
        info_ccp = dados_compl.get("infoCCP", {}) or {}

        existing = db.query(models.S2500InfoProcesso).filter(
            models.S2500InfoProcesso.processo_id == processo_id
        ).first()

        fields = {
            "origem": data.get("origem"),
            "nrProcTrab": data.get("nrProcTrab"),
            "obsProcTrab": data.get("obsProcTrab") or None,
            "dtSent": info_proc_jud.get("dtSent") if info_proc_jud else None,
            "ufVara": info_proc_jud.get("ufVara") if info_proc_jud else None,
            "codMunic": info_proc_jud.get("codMunic") if info_proc_jud else None,
            "idVara": info_proc_jud.get("idVara") if info_proc_jud else None,
            "dtCCP": info_ccp.get("dtCCP") if info_ccp else None,
            "tpCCP": info_ccp.get("tpCCP") if info_ccp else None,
            "cnpjCCP": info_ccp.get("cnpjCCP") if info_ccp else None,
        }

        if existing:
            for key, value in fields.items():
                setattr(existing, key, value)
        else:
            new_row = models.S2500InfoProcesso(processo_id=processo_id, **fields)
            db.add(new_row)

        # Atualizar campo indexado na tabela mestre
        if data.get("nrProcTrab"):
            processo.nr_proc_trab = data.get("nrProcTrab")
        processo.updated_at = datetime.utcnow()
        db.commit()
        logging.info(f"[S2500-GRANULAR] infoProcesso salvo para processo {processo_id}")
        return {"success": True, "processo_id": processo_id, "step": "infoProcesso"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao salvar infoProcesso: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/s2500/{processo_id}/ide-trab")
def save_s2500_ide_trab(
    processo_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Step 4 — Salva ideTrab direto na tabela normalizada.
    Também atualiza o cache s2500_worker_cache para compartilhar com S-2501.
    """
    try:
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")

        cpf_clean = (data.get("cpfTrab") or "").replace(".", "").replace("-", "")

        existing = db.query(models.S2500IdeTrab).filter(
            models.S2500IdeTrab.processo_id == processo_id
        ).first()

        if existing:
            existing.cpfTrab = cpf_clean
            existing.nmTrab = data.get("nmTrab")
            existing.dtNascto = data.get("dtNascto")
        else:
            new_row = models.S2500IdeTrab(
                processo_id=processo_id,
                cpfTrab=cpf_clean,
                nmTrab=data.get("nmTrab"),
                dtNascto=data.get("dtNascto"),
            )
            db.add(new_row)

        # Atualizar campos indexados na tabela mestre
        if cpf_clean:
            processo.cpf_trab = cpf_clean
        if data.get("nmTrab"):
            processo.nm_trab = data.get("nmTrab")
        processo.updated_at = datetime.utcnow()
        db.commit()

        # Atualizar cache worker S-2500 → S-2501
        if cpf_clean and processo.company_id:
            try:
                cache_entry = db.query(models.S2500WorkerCache).filter(
                    models.S2500WorkerCache.cpf == cpf_clean,
                    models.S2500WorkerCache.company_id == str(processo.company_id)
                ).first()
                if cache_entry:
                    cache_entry.nm_trab = data.get("nmTrab", "")
                    cache_entry.dt_nascto = data.get("dtNascto", "")
                    cache_entry.source = "S-2500"
                    cache_entry.processo_id = str(processo_id)
                    cache_entry.cached_at = datetime.utcnow()
                    cache_entry.cached_by = current_user.username
                else:
                    cache_entry = models.S2500WorkerCache(
                        cpf=cpf_clean,
                        company_id=str(processo.company_id),
                        nm_trab=data.get("nmTrab", ""),
                        dt_nascto=data.get("dtNascto", ""),
                        source="S-2500",
                        processo_id=str(processo_id),
                        cached_at=datetime.utcnow(),
                        expires_at=datetime.utcnow() + timedelta(days=90),
                        cached_by=current_user.username
                    )
                    db.add(cache_entry)
                db.commit()
            except Exception as cache_err:
                logging.warning(f"Erro ao atualizar worker cache: {cache_err}")

        logging.info(f"[S2500-GRANULAR] ideTrab salvo para processo {processo_id}")
        return {"success": True, "processo_id": processo_id, "step": "ideTrab"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao salvar ideTrab: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/s2500/{processo_id}/info-contr")
def save_s2500_info_contr(
    processo_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Step 5 — Salva infoContr + ideEstab + remuneracao direto nas tabelas normalizadas.
    Este é o step mais complexo: trata subtabelas (ideEstab, remuneração).
    Dados de periodos NÃO são salvos aqui (step 6 separado).
    """
    try:
        import json as _json_contr

        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")

        # Buscar ideTrab (necessário para FK)
        ide_trab = db.query(models.S2500IdeTrab).filter(
            models.S2500IdeTrab.processo_id == processo_id
        ).first()
        if not ide_trab:
            raise HTTPException(status_code=400, detail="Salve o trabalhador (Step 4) antes do contrato")

        # Limpar contrato antigo e subtabelas (ideEstab, remuneração vinculados via info_contr_id)
        old_contrs = db.query(models.S2500InfoContr).filter(
            models.S2500InfoContr.processo_id == processo_id
        ).all()
        old_contr_ids = [c.id for c in old_contrs]
        if old_contr_ids:
            db.query(models.S2500Remuneracao).filter(
                models.S2500Remuneracao.info_contr_id.in_(old_contr_ids)
            ).delete(synchronize_session=False)
            db.query(models.S2500IdeEstab).filter(
                models.S2500IdeEstab.info_contr_id.in_(old_contr_ids)
            ).delete(synchronize_session=False)
            # Períodos NÃO são deletados aqui — step 6 gerencia os periodos
        db.query(models.S2500InfoContr).filter(
            models.S2500InfoContr.processo_id == processo_id
        ).delete(synchronize_session=False)
        db.flush()

        # Tratar infoContr como lista (wizard atual envia dict único)
        contratos_list = [data] if isinstance(data, dict) else (data or [])

        for contr in contratos_list:
            if not contr:
                continue
            info_compl = contr.get("infoCompl", {}) or {}
            info_vinc = info_compl.get("infoVinc", {}) or {}
            duracao = info_vinc.get("duracao", {}) or {}
            info_deslig = info_vinc.get("infoDeslig", {}) or {}
            suces = info_vinc.get("sucessaoVinc") or {}
            info_term = info_compl.get("infoTerm") or {}

            db_contr = models.S2500InfoContr(
                processo_id=processo_id,
                ide_trab_id=ide_trab.id,
                tpContr=contr.get("tpContr"),
                indContr=contr.get("indContr"),
                indUnic=contr.get("indUnic") or None,
                dtAdmOrig=contr.get("dtAdmOrig") or None,
                indReint=contr.get("indReint") or None,
                indCateg=contr.get("indCateg") or None,
                indNatAtiv=contr.get("indNatAtiv") or None,
                indMotDeslig=contr.get("indMotDeslig") or None,
                matricula=contr.get("matricula") or None,
                codCateg=contr.get("codCateg") or None,
                dtInicio=contr.get("dtInicio") or None,
                codCBO=info_compl.get("codCBO") or None,
                natAtividade=info_compl.get("natAtividade") or None,
                tpRegTrab=info_vinc.get("tpRegTrab") or None,
                tpRegPrev=info_vinc.get("tpRegPrev") or None,
                dtAdm=info_vinc.get("dtAdm") or None,
                tmpParc=info_vinc.get("tmpParc") or None,
                dur_tpContr=duracao.get("tpContr") or None,
                dur_dtTerm=duracao.get("dtTerm") or None,
                dur_clauAssec=duracao.get("clauAssec") or None,
                dur_objDet=duracao.get("objDet") or None,
                dtDeslig=info_deslig.get("dtDeslig") or None,
                mtvDeslig=info_deslig.get("mtvDeslig") or None,
                mtvDesligTSV=info_deslig.get("mtvDesligTSV") or None,
                dtProjFimAPI=info_deslig.get("dtProjFimAPI") or None,
                pensAlim=info_deslig.get("pensAlim") or None,
                percAliment=info_deslig.get("percAliment") or None,
                vrAlim=info_deslig.get("vrAlim") or None,
                sucessaoVinc_tpInsc=suces.get("tpInsc") or None,
                sucessaoVinc_nrInsc=suces.get("nrInsc") or None,
                sucessaoVinc_matricAnt=suces.get("matricAnt") or None,
                sucessaoVinc_dtAdm=suces.get("dtAdm") or None,
                infoTerm_dtTerm=info_term.get("dtTerm") or None,
                infoTerm_mtvDesligTSV=info_term.get("mtvDesligTSV") or None,
                observacoes=_json_contr.dumps(info_vinc.get("observacoes") or []) if info_vinc.get("observacoes") else None,
                mudCategAtiv=_json_contr.dumps(contr.get("mudCategAtiv") or []) if contr.get("mudCategAtiv") else None,
                unicContr=_json_contr.dumps(contr.get("unicContr") or []) if contr.get("unicContr") else None,
            )
            db.add(db_contr)
            db.flush()

            # Remunerações (0-99)
            remun_list = info_compl.get("remuneracao", []) or []
            for remun in remun_list:
                if not remun or not remun.get("dtRemun"):
                    continue
                db_remun = models.S2500Remuneracao(
                    info_contr_id=db_contr.id,
                    dtRemun=remun.get("dtRemun") or "",
                    vrSalFx=remun.get("vrSalFx") or "0",
                    undSalFixo=remun.get("undSalFixo") or "5",
                    dscSalVar=remun.get("dscSalVar") or None,
                )
                db.add(db_remun)

            # ideEstab + infoVlr (sem periodos — step 6)
            ide_estab = contr.get("ideEstab", {}) or {}
            info_vlr = ide_estab.get("infoVlr", {}) or {}
            if ide_estab:
                # BUG4 FIX: Se nrInsc do ideEstab vazio, usar nrInsc do ideEmpregador
                ide_emp_row = db.query(models.S2500IdeEmpregador).filter(
                    models.S2500IdeEmpregador.processo_id == processo_id
                ).first()
                estab_nr_insc = (ide_estab.get("nrInsc") or "").replace(".", "").replace("/", "").replace("-", "")
                if not estab_nr_insc and ide_emp_row:
                    estab_nr_insc = (ide_emp_row.nrInsc or "").replace(".", "").replace("/", "").replace("-", "")
                estab_tp_insc = ide_estab.get("tpInsc") or (ide_emp_row.tpInsc if ide_emp_row else "1")
                if estab_tp_insc == "2":
                    estab_tp_insc = "3"
                    if len(estab_nr_insc) == 11:
                        estab_nr_insc = estab_nr_insc[:9] + "00000"

                abono_data = info_vlr.get("abono", [])
                import json as _json_estab
                db_estab = models.S2500IdeEstab(
                    info_contr_id=db_contr.id,
                    tpInsc=estab_tp_insc,
                    nrInsc=estab_nr_insc,
                    compIni=info_vlr.get("compIni"),
                    compFim=info_vlr.get("compFim"),
                    indReperc=info_vlr.get("indReperc"),
                    indenSD=info_vlr.get("indenSD"),
                    indenAbono=info_vlr.get("indenAbono"),
                    abono=_json_estab.dumps(abono_data) if abono_data else None,
                )
                db.add(db_estab)

        # Atualizar cache worker com dados do contrato
        if processo.cpf_trab and processo.company_id and contratos_list:
            try:
                contr0 = contratos_list[0] or {}
                cache_entry = db.query(models.S2500WorkerCache).filter(
                    models.S2500WorkerCache.cpf == processo.cpf_trab,
                    models.S2500WorkerCache.company_id == str(processo.company_id)
                ).first()
                if cache_entry:
                    cache_entry.cod_categ = contr0.get("codCateg", "")
                    cache_entry.tp_contr = contr0.get("tpContr", "")
                    cache_entry.ind_contr = contr0.get("indContr", "")
                    cache_entry.matricula = contr0.get("matricula", "")
                    cache_entry.dt_inicio = contr0.get("dtInicio", "")
                    cache_entry.cached_at = datetime.utcnow()
                    cache_entry.cached_by = current_user.username
                    db.commit()
            except Exception as cache_err:
                logging.warning(f"Erro ao atualizar worker cache (infoContr): {cache_err}")

        processo.updated_at = datetime.utcnow()
        db.commit()
        logging.info(f"[S2500-GRANULAR] infoContr salvo para processo {processo_id} ({len(contratos_list)} contratos)")
        return {"success": True, "processo_id": processo_id, "step": "infoContr", "contratos": len(contratos_list)}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao salvar infoContr: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/s2500/{processo_id}/periodos")
def save_s2500_periodos(
    processo_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Step 6 — Salva idePeriodo (bases de cálculo) direto na tabela normalizada.
    Recebe { periodos: [...] } com array de períodos.
    Delete + insert (períodos são sempre substituídos integralmente).
    """
    try:
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")

        # Buscar contrato (necessário para FK info_contr_id)
        contr = db.query(models.S2500InfoContr).filter(
            models.S2500InfoContr.processo_id == processo_id
        ).first()
        if not contr:
            raise HTTPException(status_code=400, detail="Salve o contrato (Step 5) antes dos períodos")

        # Limpar períodos existentes
        db.query(models.S2500IdePeriodo).filter(
            models.S2500IdePeriodo.processo_id == processo_id
        ).delete()
        db.flush()

        periodos = data.get("periodos", []) or data.get("idePeriodo", []) or []
        if isinstance(data, list):
            periodos = data

        for per in periodos:
            if not per:
                continue
            base_calc = per.get("baseCalculo", {}) or {}
            info_fgts = per.get("infoFGTS", {}) or {}
            base_mud = per.get("baseMudCateg", {}) or {}
            import json as _json_per

            db_periodo = models.S2500IdePeriodo(
                processo_id=processo_id,
                info_contr_id=contr.id,
                perRef=per.get("perRef"),
                vrBcCpMensal=base_calc.get("vrBcCpMensal") or None,
                vrInss=base_calc.get("vrInss") or None,
                vrBcCp13=base_calc.get("vrBcCp13") or None,
                vrInss13=base_calc.get("vrInss13") or None,
                infoAgNocivo=_extract_grau_exp(base_calc.get("infoAgNocivo")),
                vrBcFGTSProcTrab=info_fgts.get("vrBcFGTSProcTrab") or None,
                vrBcFGTSSefip=info_fgts.get("vrBcFGTSSefip") or None,
                vrBcFGTSDecAnt=info_fgts.get("vrBcFGTSDecAnt") or None,
                vrBcCPrev=base_mud.get("vrBcCPrev") or None,
                infoInterm=_json_per.dumps(per.get("infoInterm") or []) if per.get("infoInterm") else None,
            )
            db.add(db_periodo)

        processo.periodos = len(periodos)
        processo.updated_at = datetime.utcnow()
        db.commit()
        logging.info(f"[S2500-GRANULAR] {len(periodos)} períodos salvos para processo {processo_id}")
        return {"success": True, "processo_id": processo_id, "step": "periodos", "count": len(periodos)}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao salvar períodos: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/s2500/processo/{processo_id}")
def get_s2500_processo(
    processo_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Carrega um processo S-2500 completo reconstruído das tabelas normalizadas.
    Substitui o GET /api/s2500/draft/{draft_id} para o novo fluxo.
    """
    try:
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")

        result = _processo_to_dict(processo)
        result["formData"] = _reconstruct_form_data_from_tables(db, processo.id)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao carregar processo: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/s2500/{processo_id}/save-all")
def save_s2500_all_steps(
    processo_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Salva TODOS os steps de uma vez nas tabelas normalizadas (sem JSON blob).
    Útil para compatibilidade com o wizard atual durante a migração.
    Recebe o mesmo formData que o endpoint legado, mas grava direto nas tabelas.
    """
    try:
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == processo_id).first()
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")

        form_data = data.get("formData", data)

        # Usar a função de sync existente (que já grava nas tabelas normalizadas)
        _sync_s2500_processo_to_tables(db, processo_id, form_data)

        # Atualizar campos indexados na tabela mestre
        ide_trab = form_data.get("ideTrab", {})
        cpf_trab = (ide_trab.get("cpfTrab") or "").replace(".", "").replace("-", "")
        nr_proc_trab = form_data.get("infoProcesso", {}).get("nrProcTrab", "")
        nr_insc = form_data.get("ideEmpregador", {}).get("nrInsc", "")

        if cpf_trab:
            processo.cpf_trab = cpf_trab
        if ide_trab.get("nmTrab"):
            processo.nm_trab = ide_trab.get("nmTrab")
        if nr_proc_trab:
            processo.nr_proc_trab = nr_proc_trab
        if nr_insc:
            processo.nr_insc = nr_insc.replace(".", "").replace("/", "").replace("-", "")

        # Determinar status
        has_xml = bool(form_data.get("xmlGerado"))
        processo.status = "generated" if has_xml else data.get("status", "rascunho")
        processo.periodos = len(form_data.get("infoBaseTrib", {}).get("periodos", form_data.get("infoContr", {}).get("ideEstab", {}).get("infoVlr", {}).get("idePeriodo", [])))
        processo.updated_at = datetime.utcnow()

        # NÃO gravar form_data JSON (esse é o ponto — sem blob)
        db.commit()

        logging.info(f"[S2500-GRANULAR] save-all para processo {processo_id}")
        return {"success": True, "id": str(processo_id), "processo_id": processo_id, "draft_id": str(processo_id)}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao salvar todos os steps: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== FIM ENDPOINTS GRANULARES S-2500 ====================


@app.get("/api/s2500/draft/{draft_id}")
def get_s2500_draft(
    draft_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Busca um processo específico de S-2500.
    Mantém rota /draft/{draft_id} para compatibilidade com frontend.
    """
    try:
        try:
            processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == int(draft_id)).first()
        except ValueError:
            raise HTTPException(status_code=400, detail="ID de processo inválido")
        
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")
        
        result = _processo_to_dict(processo)
        result["formData"] = _reconstruct_form_data_from_tables(db, processo.id)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao buscar processo: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar processo: {str(e)}")


@app.get("/api/s2500/draft/by-cpf/{cpf}")
def get_s2500_draft_by_cpf(
    cpf: str,
    company_id: int = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Busca o processo mais recente de S-2500 pelo CPF do trabalhador.
    company_id é opcional — se omitido, busca em todas as empresas.
    """
    try:
        cpf_clean = cpf.replace(".", "").replace("-", "").replace("/", "")
        
        if len(cpf_clean) != 11:
            raise HTTPException(status_code=400, detail="CPF inválido (deve ter 11 dígitos)")
        
        query = db.query(models.S2500Processo).filter(
            models.S2500Processo.cpf_trab == cpf_clean
        )
        if company_id:
            query = query.filter(models.S2500Processo.company_id == str(company_id))
        processo = query.order_by(models.S2500Processo.updated_at.desc()).first()
        
        if not processo:
            return {"found": False, "draft": None}
        
        logging.info(f"Processo encontrado para CPF {cpf_clean}: {processo.id}")
        
        result = _processo_to_dict(processo)
        result["formData"] = _reconstruct_form_data_from_tables(db, processo.id)
        return {"found": True, "draft": result}
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao buscar processo por CPF: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar processo: {str(e)}")


# ==================== API IBGE - MUNICÍPIOS ====================

def normalize_text(text: str) -> str:
    """
    Remove acentos e normaliza texto para busca insensível a acentuação
    """
    import unicodedata
    nfkd = unicodedata.normalize('NFKD', text)
    return ''.join([c for c in nfkd if not unicodedata.combining(c)]).lower()


@app.get("/api/ibge/municipios")
async def get_municipios_ibge(
    q: str = None,
    uf: str = None
):
    """
    Busca municípios na API do IBGE
    
    Query params:
    - q: termo de busca (nome do município)
    - uf: filtrar por UF (sigla, ex: SP)
    """
    # Exigir ao menos um filtro para evitar timeout ao buscar todos os 5570+ municípios
    if not uf and not q:
        raise HTTPException(
            status_code=400,
            detail="Informe ao menos 'uf' ou 'q' para buscar municípios"
        )
    
    try:
        import requests
        
        # URL base da API IBGE
        if uf:
            # Buscar municípios de uma UF específica
            url = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf}/municipios"
        else:
            # Buscar todos os municípios (filtro q obrigatório neste caso)
            url = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
        
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        
        municipios = response.json()
        
        # Filtrar por termo de busca se fornecido (insensível a acentos)
        if q:
            q_normalized = normalize_text(q)
            municipios = [
                m for m in municipios 
                if q_normalized in normalize_text(m.get('nome', ''))
            ]
        
        # Formatar resposta (com proteção contra valores None)
        result = []
        for m in municipios:
            microrregiao = m.get('microrregiao') or {}
            mesorregiao = microrregiao.get('mesorregiao') or {}
            uf_data = mesorregiao.get('UF') or {}
            result.append({
                'codigo': str(m.get('id', '')),
                'nome': m.get('nome', ''),
                'uf': uf_data.get('sigla', ''),
                'microrregiao': microrregiao,
                'mesorregiao': mesorregiao
            })
        
        return result[:100]  # Limitar a 100 resultados
        
    except Exception as e:
        logging.error(f"Erro ao buscar municípios IBGE: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar municípios: {str(e)}")


@app.get("/api/ibge/municipio/{codigo}")
async def get_municipio_by_code(
    codigo: str
):
    """
    Busca município específico pelo código IBGE
    """
    try:
        import requests
        
        url = f"https://servicodados.ibge.gov.br/api/v1/localidades/municipios/{codigo}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        m = response.json()
        
        return {
            'codigo': str(m.get('id', '')),
            'nome': m.get('nome', ''),
            'uf': m.get('microrregiao', {}).get('mesorregiao', {}).get('UF', {}).get('sigla', ''),
            'estado': m.get('microrregiao', {}).get('mesorregiao', {}).get('UF', {}).get('nome', ''),
            'microrregiao': m.get('microrregiao', {}),
            'mesorregiao': m.get('microrregiao', {}).get('mesorregiao', {})
        }
        
    except Exception as e:
        logging.error(f"Erro ao buscar município {codigo}: {e}", exc_info=True)
        raise HTTPException(status_code=404, detail=f"Município não encontrado: {str(e)}")


@app.delete("/api/s2500/draft/{draft_id}")
def delete_s2500_draft(
    draft_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Remove um processo S-2500 e todas as tabelas normalizadas associadas
    """
    try:
        did = int(draft_id)
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == did).first()
        
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")
        
        # Limpar repos_web_service
        db.query(models.S2500ReposWebService).filter(models.S2500ReposWebService.processo_id == did).delete()
        # Limpar tabelas normalizadas S-2500 (ordem: filhas primeiro)
        db.query(models.S2500IdePeriodo).filter(models.S2500IdePeriodo.processo_id == did).delete()
        # Tabelas normalizadas novas
        contr_ids = [c.id for c in db.query(models.S2500InfoContr.id).filter(models.S2500InfoContr.processo_id == did).all()]
        if contr_ids:
            db.query(models.S2500IdeEstab).filter(models.S2500IdeEstab.info_contr_id.in_(contr_ids)).delete(synchronize_session=False)
            db.query(models.S2500Remuneracao).filter(models.S2500Remuneracao.info_contr_id.in_(contr_ids)).delete(synchronize_session=False)
        db.query(models.S2500Observacao).filter(models.S2500Observacao.info_contr_id.in_(contr_ids)).delete(synchronize_session=False) if contr_ids else None
        db.query(models.S2500MudCategAtiv).filter(models.S2500MudCategAtiv.info_contr_id.in_(contr_ids)).delete(synchronize_session=False) if contr_ids else None
        db.query(models.S2500UnicContr).filter(models.S2500UnicContr.info_contr_id.in_(contr_ids)).delete(synchronize_session=False) if contr_ids else None
        db.query(models.S2500InfoContr).filter(models.S2500InfoContr.processo_id == did).delete()
        db.query(models.S2500IdeTrab).filter(models.S2500IdeTrab.processo_id == did).delete()
        db.query(models.S2500InfoProcesso).filter(models.S2500InfoProcesso.processo_id == did).delete()
        db.query(models.S2500IdeEmpregador).filter(models.S2500IdeEmpregador.processo_id == did).delete()
        db.query(models.S2500IdeEvento).filter(models.S2500IdeEvento.processo_id == did).delete()
        # Limpar cache worker
        db.query(models.S2500WorkerCache).filter(models.S2500WorkerCache.processo_id == str(did)).delete()
        
        db.delete(processo)
        db.commit()
        logging.info(f"Processo S-2500 {did} e tabelas normalizadas removidos por {current_user.username}")
        
        return {"success": True, "message": "Processo e dados normalizados removidos com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao remover rascunho: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao remover rascunho: {str(e)}")


@app.post("/api/s2500/reset-status/{draft_id}")
def reset_s2500_status(
    draft_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Reseta o status de um processo S-2500 para permitir nova assinatura/envio.
    Limpa dados de envio no S2500ReposWebService.
    """
    try:
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == int(draft_id)).first()
        
        if not processo:
            raise HTTPException(status_code=404, detail="Processo não encontrado")
        
        processo.status = "rascunho"
        processo.updated_at = datetime.utcnow()
        
        # Limpar dados de envio no ReposWebService
        repos = db.query(models.S2500ReposWebService).filter(
            models.S2500ReposWebService.processo_id == int(draft_id)
        ).first()
        if repos:
            repos.xml_path = None
            repos.xml_raw_path = None
            repos.xml_gerado = None
            repos.xml_assinado = None
            repos.signed_at = None
            repos.signed_by = None
            repos.certificado_usado = None
            repos.sent_at = None
            repos.sent_by = None
            repos.esocial_response = None
            repos.esocial_protocol = None
            repos.error_message = None
            repos.error_at = None
            repos.send_error = None
            repos.ocorrencias = None
            repos.consulta_status = None
            repos.consulta_codigo = None
            repos.consulta_descricao = None
            repos.consulta_at = None
            repos.consulta_erro = None
            repos.updated_at = datetime.utcnow()
        
        db.commit()
        
        logging.info(f"Status resetado: processo_id={draft_id}, user={current_user.username}")
        
        return {
            "success": True,
            "message": "Status resetado com sucesso. Você pode assinar e enviar novamente."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao resetar status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao resetar status: {str(e)}")


# ============================================================================
# S-2500 - GERAÇÃO, ASSINATURA E ENVIO AO ESOCIAL
# ============================================================================

@app.post("/api/s2500/generate/{draft_id}")
def generate_s2500_xml(
    draft_id: str,
    request: dict = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Gera XML S-2500 a partir das tabelas normalizadas (table-centric)
    """
    try:
        from datetime import datetime
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == int(draft_id)).first()
        
        if not processo:
            raise HTTPException(status_code=404, detail="Processo S-2500 não encontrado")
        
        # Buscar ou criar registro de envio
        repos = db.query(models.S2500ReposWebService).filter(
            models.S2500ReposWebService.processo_id == int(draft_id)
        ).first()
        if not repos:
            repos = models.S2500ReposWebService(processo_id=int(draft_id))
            db.add(repos)
            db.flush()
        
        # =============================================================
        # BLOQUEIO: Se já existe XML válido e nenhum dado mudou → não regenerar
        # =============================================================
        if repos.xml_gerado and repos.xml_gerado.strip():
            from esocial.comparador_dados import comparar_dados_s2500
            comparacao_s2500 = comparar_dados_s2500(int(draft_id), db, repos.xml_gerado)
            if not comparacao_s2500.get('tem_alteracoes', True):
                logging.info(
                    f"S2500 BLOQUEIO: XML idêntico, sem alterações (draft_id={draft_id}, hash={comparacao_s2500.get('detalhes',{}).get('hash_atual','?')})"
                )
                raise HTTPException(
                    status_code=409,
                    detail={
                        "erro": "XML válido já existe e nenhuma alteração foi detectada",
                        "mensagem": "⚠️ Já existe um XML gerado para este registro e nenhum campo foi alterado. "
                                    "Para regenerar, altere pelo menos um campo nos dados do evento.",
                        "resumo": comparacao_s2500.get('resumo', ''),
                        "detalhes": comparacao_s2500.get('detalhes', {}),
                    }
                )
            else:
                logging.info(
                    f"S2500 REGENERAÇÃO PERMITIDA: {len(comparacao_s2500.get('diferencas',[]))} alteração(ões) detectada(s) (draft_id={draft_id})"
                )
        
        # Extrair ideTransmissor do request se fornecido
        ide_transmissor = None
        if request and isinstance(request, dict):
            ide_transmissor = request.get("ideTransmissor")
            
            # Se informado ideResp (procuração), salvar na tabela S2500IdeEmpregador
            ide_resp = request.get("ideResp")
            if ide_resp and isinstance(ide_resp, dict):
                ide_emp_db = db.query(models.S2500IdeEmpregador).filter(
                    models.S2500IdeEmpregador.processo_id == int(draft_id)
                ).first()
                if ide_emp_db:
                    ide_emp_db.ideResp_tpInsc = ide_resp.get("tpInsc")
                    ide_emp_db.ideResp_nrInsc = ide_resp.get("nrInsc")
                    db.flush()
                    logging.info(f"ideResp atualizado: tpInsc={ide_resp.get('tpInsc')}, nrInsc={ide_resp.get('nrInsc')}")
        
        # =============================================================
        # VALIDAÇÃO: campos obrigatórios do XSD antes de gerar XML
        # =============================================================
        info_proc_val = db.query(models.S2500InfoProcesso).filter(
            models.S2500InfoProcesso.processo_id == int(draft_id)
        ).first()
        
        campos_faltantes = []
        if info_proc_val:
            if info_proc_val.origem == "1":
                # Processo Judicial: dadosCompl > infoProcJud é obrigatório
                if not info_proc_val.dtSent:
                    campos_faltantes.append("Data da Sentença (dtSent)")
                if not info_proc_val.ufVara:
                    campos_faltantes.append("UF da Vara (ufVara)")
                if not info_proc_val.codMunic:
                    campos_faltantes.append("Código do Município (codMunic)")
                if not info_proc_val.idVara:
                    campos_faltantes.append("Código da Vara (idVara)")
            elif info_proc_val.origem == "2":
                if not info_proc_val.dtCCP:
                    campos_faltantes.append("Data da CCP (dtCCP)")
        
        if campos_faltantes:
            raise HTTPException(
                status_code=422,
                detail=f"Campos obrigatórios faltando no Processo Trabalhista: {', '.join(campos_faltantes)}. "
                       f"Edite o evento no Wizard (Step 3) e preencha os campos."
            )
        
        # =============================================================
        # VALIDAÇÃO: compIni vs dtAdm conforme regra XSD (erro 1762)
        # a) tpContr [1,3,7,8,9]: compIni >= mês/ano da dtAdm
        # b) tpContr [2,4,5]: compIni == mês/ano da dtAdm
        # c) tpContr [6]: compIni >= mês/ano da dtInicio (TSVE)
        # =============================================================
        contratos_val = db.query(models.S2500InfoContr).filter(
            models.S2500InfoContr.processo_id == int(draft_id)
        ).all()
        
        avisos_comp_ini = []
        for contr_val in contratos_val:
            estab_val = contr_val.ide_estab
            if not estab_val or not estab_val.compIni:
                continue
            
            tp_contr = contr_val.tpContr or ""
            comp_ini_str = estab_val.compIni  # YYYY-MM
            
            # Determinar data de referência conforme tpContr
            dt_ref = None
            dt_ref_label = ""
            
            if tp_contr in ["1", "3", "7", "8", "9"]:
                # Usar dtAdm (data de admissão do vínculo)
                if contr_val.dtAdm:
                    dt_ref = contr_val.dtAdm
                    dt_ref_label = f"data de admissão ({contr_val.dtAdm})"
                elif contr_val.dtAdmOrig:
                    dt_ref = contr_val.dtAdmOrig
                    dt_ref_label = f"data de admissão original ({contr_val.dtAdmOrig})"
            elif tp_contr in ["2", "4", "5"]:
                if contr_val.dtAdm:
                    dt_ref = contr_val.dtAdm
                    dt_ref_label = f"data de admissão ({contr_val.dtAdm})"
                elif contr_val.dtAdmOrig:
                    dt_ref = contr_val.dtAdmOrig
                    dt_ref_label = f"data de admissão original ({contr_val.dtAdmOrig})"
            elif tp_contr == "6":
                if contr_val.dtInicio:
                    dt_ref = contr_val.dtInicio
                    dt_ref_label = f"data de início do TSVE ({contr_val.dtInicio})"
            
            if dt_ref:
                try:
                    # Parse compIni (YYYY-MM)
                    comp_parts = comp_ini_str.split("-")
                    comp_ano = int(comp_parts[0])
                    comp_mes = int(comp_parts[1])
                    
                    # Parse dtAdm/dtInicio (pode ser YYYY-MM-DD ou DD/MM/YYYY)
                    dt_clean = dt_ref.replace("/", "-")
                    dt_parts = dt_clean.split("-")
                    if len(dt_parts) == 3:
                        if len(dt_parts[0]) == 4:  # YYYY-MM-DD
                            ref_ano = int(dt_parts[0])
                            ref_mes = int(dt_parts[1])
                        else:  # DD-MM-YYYY ou DD/MM/YYYY
                            ref_ano = int(dt_parts[2])
                            ref_mes = int(dt_parts[1])
                        
                        if tp_contr in ["1", "3", "7", "8", "9"]:
                            # compIni deve ser >= mês/ano da admissão
                            if (comp_ano < ref_ano) or (comp_ano == ref_ano and comp_mes < ref_mes):
                                avisos_comp_ini.append(
                                    f"Contrato tpContr={tp_contr}: compIni ({comp_ini_str}) é anterior ao mês/ano da "
                                    f"{dt_ref_label}. O eSocial exige que compIni seja igual ou posterior (erro 1762)."
                                )
                        elif tp_contr in ["2", "4", "5"]:
                            # compIni deve ser IGUAL ao mês/ano da admissão do S-2200 (RET)
                            # Como dtAdmOrig(S-2500) pode diferir de dtAdm(S-2200), apenas logamos aviso
                            if comp_ano != ref_ano or comp_mes != ref_mes:
                                logging.warning(
                                    f"Contrato tpContr={tp_contr}: compIni ({comp_ini_str}) difere do mês/ano da "
                                    f"{dt_ref_label}. O eSocial valida contra dtAdm do S-2200 no RET (regra 1763)."
                                )
                        elif tp_contr == "6":
                            # compIni deve ser >= mês/ano da dtInicio
                            if (comp_ano < ref_ano) or (comp_ano == ref_ano and comp_mes < ref_mes):
                                avisos_comp_ini.append(
                                    f"Contrato tpContr={tp_contr}: compIni ({comp_ini_str}) é anterior ao mês/ano da "
                                    f"{dt_ref_label}. O eSocial exige que compIni seja igual ou posterior (erro 1762)."
                                )
                except (ValueError, IndexError) as e:
                    logging.warning(f"Erro ao validar compIni vs dtAdm: {e}")
        
        if avisos_comp_ini:
            raise HTTPException(
                status_code=422,
                detail={
                    "erro": "Validação compIni vs Data de Admissão (regra 1762 eSocial)",
                    "mensagem": "⚠️ A competência inicial (compIni) não é compatível com a data de admissão conforme regras do eSocial.",
                    "avisos": avisos_comp_ini,
                    "dica": "Para tpContr [1,3,7,8,9]: compIni deve ser ≥ mês/ano da admissão. "
                            "Para tpContr [2,4,5]: compIni deve ser = mês/ano da admissão. "
                            "Para tpContr [6]: compIni deve ser ≥ mês/ano do início do TSVE. "
                            "NOTA: A data de admissão considerada pelo eSocial é a registrada nos eventos S-2200/S-2300 já enviados. "
                            "Se a admissão real é anterior, verifique se o S-2200 foi enviado com a data correta."
                }
            )
        
        # =============================================================
        # AUTO-RETIFICAÇÃO: Se já houve envio com sucesso, setar indRetif=2
        # Mesma lógica do S-2501 (main.py endpoint gerar_xml)
        # =============================================================
        ide_evento_db = db.query(models.S2500IdeEvento).filter(
            models.S2500IdeEvento.processo_id == int(draft_id)
        ).first()
        
        if processo.status in ("processed", "sent") and repos.nrorecibo:
            # Já teve envio com sucesso - forçar retificação
            nr_recibo_anterior = repos.nrorecibo
            if ide_evento_db:
                old_ind = ide_evento_db.indRetif
                ide_evento_db.indRetif = "2"
                ide_evento_db.nrRecibo = nr_recibo_anterior
                db.flush()
                logging.info(
                    f"S2500 AUTO-RETIFICAÇÃO: indRetif {old_ind}→2, nrRecibo={nr_recibo_anterior[:10]}... (processo_id={draft_id})"
                )
        elif repos.nr_rec_arq_base:
            # Fallback: usar nr_rec_arq_base se disponível
            nr_recibo_anterior = repos.nr_rec_arq_base
            if ide_evento_db:
                old_ind = ide_evento_db.indRetif
                ide_evento_db.indRetif = "2"
                ide_evento_db.nrRecibo = nr_recibo_anterior
                db.flush()
                logging.info(
                    f"S2500 AUTO-RETIFICAÇÃO (via nr_rec_arq_base): indRetif {old_ind}→2, nrRecibo={nr_recibo_anterior[:10]}... (processo_id={draft_id})"
                )
        
        logging.info(f"Gerando XML S-2500 a partir das tabelas normalizadas (processo_id={draft_id})...")
        
        from esocial.xml_generator import generate_s2500_xml_from_tables
        
        try:
            xml_gerado, dados_dict = generate_s2500_xml_from_tables(
                processo_id=int(draft_id),
                db=db,
                ide_transmissor=ide_transmissor
            )
            
            # Salvar XML no repos_web_service
            repos.xml_gerado = xml_gerado
            repos.updated_at = datetime.utcnow()
            processo.status = "generated"
            processo.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(processo)
        except Exception as e:
            logging.error(f"Erro ao gerar XML S-2500: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao gerar XML: {str(e)}"
            )
        
        # Extrair informações para resposta (das tabelas)
        ide_trab_db = db.query(models.S2500IdeTrab).filter(
            models.S2500IdeTrab.processo_id == int(draft_id)
        ).first()
        info_proc_db = db.query(models.S2500InfoProcesso).filter(
            models.S2500InfoProcesso.processo_id == int(draft_id)
        ).first()
        
        cpf_trab = (ide_trab_db.cpfTrab if ide_trab_db else "") or ""
        import re
        cpf_trab = re.sub(r'\D', '', cpf_trab)
        nr_proc_trab = (info_proc_db.nrProcTrab if info_proc_db else "") or ""
        
        evento_id = dados_dict.get("evento_id", "N/A")
        
        logging.info(f"S2500 XML gerado via tabelas: processo_id={draft_id}, cpf={cpf_trab}, user={current_user.username}")
        
        return {
            "success": True,
            "evento_id": evento_id,
            "cpf_trab": cpf_trab,
            "nr_proc_trab": nr_proc_trab,
            "xml_generated": True,
            "draft_id": draft_id,
            "status": processo.status
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao consultar XML S-2500: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao consultar XML: {str(e)}")


@app.post("/api/s2500/sign/{draft_id}")
def sign_s2500_xml(
    draft_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Assina digitalmente o XML de um processo S-2500
    """
    try:
        from esocial.xml_signer import XMLSignatureManager
        from datetime import datetime
        import os
        
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == int(draft_id)).first()
        
        if not processo:
            raise HTTPException(status_code=404, detail="Processo S-2500 não encontrado")
        
        # Buscar repos_web_service
        repos = db.query(models.S2500ReposWebService).filter(
            models.S2500ReposWebService.processo_id == int(draft_id)
        ).first()
        if not repos:
            raise HTTPException(status_code=400, detail="XML não foi gerado. Gere o XML primeiro.")
        
        # Extrair XML do repos
        xml_gerado = repos.xml_gerado
        
        if not xml_gerado:
            raise HTTPException(
                status_code=400, 
                detail="XML não foi gerado para este rascunho. Gere o XML primeiro no Repositório."
            )
        
        # CORREÇÃO: Se xmlGerado é um dict (bug do spread operator em strings)
        if isinstance(xml_gerado, dict):
            try:
                if all(k.isdigit() for k in xml_gerado.keys()):
                    max_index = max(int(k) for k in xml_gerado.keys())
                    chars = [''] * (max_index + 1)
                    for k, v in xml_gerado.items():
                        chars[int(k)] = v
                    xml_gerado = ''.join(chars)
                    logging.warning(f"XML reconstruido de dict com {max_index + 1} caracteres")
                else:
                    raise ValueError("xmlGerado está como dict mas não tem índices numéricos")
            except Exception as e:
                logging.error(f"Erro ao reconstruir XML: {e}")
                raise HTTPException(
                    status_code=500,
                    detail=f"XML corrompido. Gere novamente no Step 8. Erro: {str(e)}"
                )
        
        # Validar estrutura básica do XML
        xml_gerado = xml_gerado.strip()
        if not xml_gerado.startswith('<?xml') or not xml_gerado.endswith('</eSocial>'):
            raise HTTPException(
                status_code=400, 
                detail="XML corrompido detectado. Volte ao Step 8, clique em 'Gerar XML' novamente e salve o rascunho."
            )
        
        if xml_gerado.count('<?xml') > 1 or xml_gerado.count('</eSocial>') > 1:
            raise HTTPException(
                status_code=400, 
                detail="XML contém múltiplos documentos concatenados. Regenere o XML no Step 8."
            )
        
        # Verificar status do processo
        current_status = processo.status
        
        if current_status == "signed":
            logging.warning(f"Re-assinando XML já assinado: processo_id={draft_id}")
        elif current_status == "error":
            logging.info(f"Tentando assinar novamente após erro: processo_id={draft_id}")
        elif current_status == "rejected":
            logging.info(f"Re-assinando XML após rejeição: processo_id={draft_id}")
        elif current_status in ["sent", "success"]:
            logging.warning(f"Re-assinando XML já enviado com sucesso: processo_id={draft_id}")
        
        # Buscar certificado ativo
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            raise HTTPException(status_code=404, detail="Nenhum certificado digital ativo encontrado.")
        
        if certificado.validade < datetime.now():
            raise HTTPException(
                status_code=400, 
                detail=f"Certificado vencido em {certificado.validade.strftime('%d/%m/%Y')}"
            )
        
        if not certificado.senha_encrypted:
            raise HTTPException(status_code=400, detail="Certificado sem senha armazenada.")
        
        try:
            senha_certificado = CertificateManager.decrypt_password(certificado.senha_encrypted)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erro ao recuperar senha do certificado: {str(e)}")
        
        # Criar diretório para XMLs S-2500
        xml_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML", "S2500")
        os.makedirs(xml_dir, exist_ok=True)
        
        # Gerar nome do arquivo usando dados das tabelas normalizadas
        ide_trab_sign = db.query(models.S2500IdeTrab).filter(
            models.S2500IdeTrab.processo_id == int(draft_id)
        ).first()
        info_proc_sign = db.query(models.S2500InfoProcesso).filter(
            models.S2500InfoProcesso.processo_id == int(draft_id)
        ).first()
        
        cpf_trab = (ide_trab_sign.cpfTrab if ide_trab_sign else None) or processo.cpf_trab or "000"
        cpf_trab = cpf_trab.replace(".", "").replace("-", "")
        nr_proc = (info_proc_sign.nrProcTrab if info_proc_sign else None) or processo.nr_proc_trab or "000"
        nr_proc = nr_proc.replace("/", "-").replace(".", "-")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        xml_filename = f"S2500_{cpf_trab}_{nr_proc}_{timestamp}.xml"
        xml_path = os.path.join(xml_dir, xml_filename)
        
        # Limpar e validar XML
        try:
            from lxml import etree
            
            xml_clean = xml_gerado.strip()
            
            xml_declaration_count = xml_clean.count('<?xml')
            esocial_close_count = xml_clean.count('</eSocial>')
            
            if xml_declaration_count > 1:
                raise HTTPException(status_code=400, detail=f"XML duplicado ({xml_declaration_count} declaracoes).")
            
            if esocial_close_count > 1:
                raise HTTPException(status_code=400, detail=f"XML concatenado ({esocial_close_count} fechamentos).")
            
            if '</eSocial>' in xml_clean:
                end_pos = xml_clean.rfind('</eSocial>') + len('</eSocial>')
                xml_clean = xml_clean[:end_pos]
            
            try:
                etree.fromstring(xml_clean.encode('utf-8'))
            except etree.XMLSyntaxError as xml_err:
                raise HTTPException(
                    status_code=400,
                    detail=f"XML malformado: {str(xml_err)}. Linha {xml_err.lineno}, coluna {xml_err.offset}"
                )
            
            VALIDAR_XSD = False
            if VALIDAR_XSD:
                from esocial.xsd_validator import validate_xml_s2500
                xsd_result = validate_xml_s2500(xml_clean)
                if not xsd_result["valid"]:
                    raise HTTPException(status_code=400, detail={"message": f"XML não conforme com XSD: {xsd_result['message']}", "errors": xsd_result["errors"][:10]})
            
            with open(xml_path, 'w', encoding='utf-8') as f:
                f.write(xml_clean)
            
            logging.info(f"XML S-2500 validado e salvo: {xml_filename}")
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erro ao processar XML: {str(e)}")
        
        # Assinar XML
        try:
            cert_path = certificado.arquivo_path
            cert_filename = ntpath.basename(cert_path)
            cert_full_path = os.path.join(os.path.dirname(__file__), "certificados", cert_filename)
            
            if not os.path.exists(cert_full_path):
                raise HTTPException(status_code=404, detail=f"Certificado não encontrado: {cert_filename}.")
            
            signed_xml_path = XMLSignatureManager.sign_xml(xml_path, cert_full_path, senha_certificado)
        except ValueError as e:
            if os.path.exists(xml_path):
                os.remove(xml_path)
            raise HTTPException(status_code=400, detail=f"Erro ao assinar: {str(e)}")
        
        # Atualizar repos_web_service e processo
        signed_filename = os.path.basename(signed_xml_path)
        processo.status = "signed"
        processo.updated_at = datetime.utcnow()
        repos.xml_path = f"S2500/{signed_filename}"
        repos.xml_raw_path = f"S2500/{xml_filename}"
        repos.xml_assinado = open(signed_xml_path, 'r', encoding='utf-8').read() if os.path.exists(signed_xml_path) else None
        repos.signed_at = datetime.utcnow()
        repos.signed_by = current_user.username
        repos.certificado_usado = certificado.nome_titular
        repos.updated_at = datetime.utcnow()
        # Limpar ocorrências e erros de envios anteriores ao re-assinar
        repos.ocorrencias = None
        repos.send_error = None
        repos.error_message = None
        repos.error_at = None
        repos.consulta_status = None
        repos.consulta_codigo = None
        repos.consulta_descricao = None
        repos.consulta_at = None
        repos.consulta_erro = None
        db.commit()
        
        logging.info(f"S2500 XML assinado: processo_id={draft_id}, user={current_user.username}")
        
        return {
            "success": True,
            "message": "XML S-2500 assinado com sucesso",
            "xml_assinado": f"S2500/{signed_filename}",
            "draft_id": draft_id,
            "certificado": certificado.nome_titular
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao assinar S-2500: {e}", exc_info=True)
        
        # Registrar erro no processo
        try:
            processo_err = db.query(models.S2500Processo).filter(models.S2500Processo.id == int(draft_id)).first()
            if processo_err:
                processo_err.status = "error"
                processo_err.updated_at = datetime.utcnow()
                repos_err = db.query(models.S2500ReposWebService).filter(
                    models.S2500ReposWebService.processo_id == int(draft_id)
                ).first()
                if repos_err:
                    repos_err.error_message = str(e)
                    repos_err.error_at = datetime.utcnow()
                db.commit()
                logging.info(f"Status 'error' salvo no processo {draft_id}")
        except Exception as db_err:
            logging.warning(f"Não foi possível salvar status de erro: {db_err}")
        
        raise HTTPException(status_code=500, detail=f"Erro ao assinar XML: {str(e)}")


@app.post("/api/s2500/send/{draft_id}")
def send_s2500_esocial(
    draft_id: str,
    ambiente: str = Form(ESOCIAL_AMBIENTE),  # Padrão via config.py
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Envia XML S-2500 assinado para webservice eSocial
    
    Segue o mesmo padrão do S-2501 (POST /api/esocial/enviar/{record_id})
    
    Args:
        draft_id: ID do draft S-2500
        ambiente: 'homologacao', 'producao_restrita' ou 'producao'
        
    Returns:
        Protocolo de recebimento e status
    """
    try:
        from esocial.esocial_client import ESocialClient
        from datetime import datetime
        import pytz
        import os
        import json as json_lib
        
        # 1. Buscar processo e repos
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == int(draft_id)).first()
        
        if not processo:
            raise HTTPException(status_code=404, detail="Processo S-2500 não encontrado")
        
        repos = db.query(models.S2500ReposWebService).filter(
            models.S2500ReposWebService.processo_id == int(draft_id)
        ).first()
        if not repos:
            raise HTTPException(status_code=400, detail="XML não foi gerado/assinado.")
        
        # 2. Verificar se XML está assinado
        if processo.status != "signed":
            raise HTTPException(
                status_code=400, 
                detail="XML não está assinado. Use /api/s2500/sign/{draft_id} primeiro."
            )
        
        xml_path = repos.xml_path
        if not xml_path or "_ASSINADO" not in xml_path:
            raise HTTPException(status_code=400, detail="XML assinado não encontrado")
        
        # 3. Verificar arquivo físico
        xml_full_path = os.path.join(
            os.path.dirname(__file__),
            "Repositorio_XML",
            xml_path
        )
        
        if not os.path.exists(xml_full_path):
            raise HTTPException(status_code=404, detail="Arquivo XML assinado não encontrado no disco")
        
        # 4. Buscar certificado ativo
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            raise HTTPException(
                status_code=404, 
                detail="Nenhum certificado ativo encontrado. Faça upload de um certificado antes de enviar."
            )
        
        # 5. Recuperar senha do certificado
        if not certificado.senha_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Certificado sem senha armazenada. Faça upload novamente do certificado."
            )
        
        try:
            senha_certificado = CertificateManager.decrypt_password(certificado.senha_encrypted)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao recuperar senha do certificado: {str(e)}"
            )
        
        # 6. Caminho do certificado - normalizar (pode estar salvo com caminho Windows absoluto)
        # Usar ntpath.basename para parsear caminhos Windows em Linux
        cert_filename = ntpath.basename(certificado.arquivo_path)
        cert_full_path = os.path.join(
            os.path.dirname(__file__),
            "certificados",
            cert_filename
        )
        
        if not os.path.exists(cert_full_path):
            raise HTTPException(status_code=404, detail=f"Certificado não encontrado: {cert_filename}. Faça upload novamente.")
        
        # 7. Buscar dados do empregador das tabelas normalizadas
        ide_empregador_db = db.query(models.S2500IdeEmpregador).filter(
            models.S2500IdeEmpregador.processo_id == int(draft_id)
        ).first()
        
        if ide_empregador_db and ide_empregador_db.nrInsc:
            tp_insc_empregador = ide_empregador_db.tpInsc or "1"
            nr_insc_empregador = ''.join(filter(str.isdigit, ide_empregador_db.nrInsc or ""))
        else:
            # Sem dados normalizados — não usa blob, tenta tabela S-2501 como último recurso
            tp_insc_empregador = ""
            nr_insc_empregador = ""
        
        # Se ainda não tem, buscar do banco SQLite (tabela S-2501)
        if not nr_insc_empregador:
            empregador = db.query(models.IdeEmpregador).first()
            if empregador:
                tp_insc_empregador = str(empregador.tplnsc) if empregador.tplnsc else '1'
                nr_insc_empregador = ''.join(filter(str.isdigit, empregador.nrinsc or ''))
        
        if not nr_insc_empregador:
            raise HTTPException(
                status_code=400, 
                detail="Dados do empregador não encontrados. Preencha o formulário corretamente."
            )
        
        # 🔥 CRÍTICO: CNPJ do empregador no lote deve ser RAIZ (8 dígitos) para coincidir com S-1000
        # eSocial regra 646: empregadores não-públicos (natJur != 1XX-X) usam CNPJ raiz
        if tp_insc_empregador == '1':  # CNPJ
            # Extrair raiz (8 dígitos) - DEVE coincidir com S-1000
            nr_insc_empregador = ''.join(filter(str.isdigit, nr_insc_empregador))[:8]
            if len(nr_insc_empregador) < 8:
                nr_insc_empregador = nr_insc_empregador.zfill(8)
            logging.info(f"CNPJ empregador (raiz 8 dig): {nr_insc_empregador}")
        elif tp_insc_empregador == '2':  # CPF
            # CPF completo: 11 dígitos
            if len(nr_insc_empregador) < 11:
                nr_insc_empregador = nr_insc_empregador.zfill(11)
                logging.warning(f"CPF ajustado para 11 digitos: {nr_insc_empregador}")
        
        # 8. Determinar transmissor (certificado)
        if certificado.cnpj:
            tp_insc_transmissor = '1'  # CNPJ
            nr_insc_transmissor = ''.join(filter(str.isdigit, certificado.cnpj))
        else:
            # Certificado é e-CPF
            tp_insc_transmissor = '2'  # CPF
            # Extrair CPF do nome do titular (formato: NOME:CPF)
            nome_titular = certificado.nome_titular or ''
            if ':' in nome_titular:
                nr_insc_transmissor = nome_titular.split(':')[-1].strip()
            else:
                nr_insc_transmissor = ''.join(filter(str.isdigit, nome_titular))
        
        # 9. Criar cliente eSocial e enviar
        client = ESocialClient(ambiente=ambiente)
        
        resultado = client.enviar_lote(
            xml_assinado_path=xml_full_path,
            cert_path=cert_full_path,
            cert_password=senha_certificado,
            grupo='2',  # Grupo 2 = Eventos Não Periódicos (S-2500 Processo Trabalhista)
            tp_insc_empregador=tp_insc_empregador,
            nr_insc_empregador=nr_insc_empregador,
            tp_insc_transmissor=tp_insc_transmissor,
            nr_insc_transmissor=nr_insc_transmissor
        )
        
        # 10. Processar resultado
        now = datetime.utcnow()
        
        if not resultado.get('sucesso'):
            erro_msg = resultado.get('erro') or resultado.get('descricao') or 'Erro desconhecido'
            ocorrencias = resultado.get('ocorrencias')
            ocorrencias_estruturadas = resultado.get('ocorrencias_estruturadas')
            
            if ocorrencias:
                erro_msg += f" - Ocorrencias: {'; '.join(ocorrencias)}"
            
            # Atualizar repos com erro
            processo.status = "error"
            processo.updated_at = datetime.utcnow()
            repos.send_error = erro_msg
            repos.send_attempted_at = now
            repos.ambiente = ambiente
            repos.updated_at = datetime.utcnow()
            
            # Salvar ocorrencias no formato estruturado para o debug panel
            if ocorrencias_estruturadas:
                repos.ocorrencias = json_lib.dumps(ocorrencias_estruturadas, ensure_ascii=False)
            elif ocorrencias:
                repos.ocorrencias = "; ".join(ocorrencias)
            
            db.commit()
            
            # Retornar erro com dados estruturados
            error_detail = {
                "message": erro_msg,
                "ocorrencias": ocorrencias_estruturadas or ocorrencias or [],
                "codigo_resposta": resultado.get('codigo_resposta')
            }
            raise HTTPException(status_code=400, detail=error_detail)
        
        # 11. Sucesso - atualizar processo e repos
        protocolo = resultado.get('protocolo')
        dh_recepcao = resultado.get('dh_recepcao')
        
        processo.status = "sent"
        processo.updated_at = datetime.utcnow()
        repos.protocolo = protocolo
        repos.dh_recepcao = dh_recepcao
        repos.sent_at = now
        repos.sent_by = current_user.username
        repos.ambiente = ambiente
        repos.descricao_resposta = resultado.get('descricao')
        repos.updated_at = datetime.utcnow()
        
        # Salvar caminho do retorno se disponível
        if resultado.get('retorno_path'):
            repos.retorno_path = resultado['retorno_path']
        
        db.commit()
        
        logging.info(
            f"S2500 ENVIADO - processo_id={draft_id}, protocolo={protocolo}, user={current_user.username}, ambiente={ambiente}"
        )
        
        # 12. DOWNLOAD AUTOMATICO DO S-5501 (igual S-2501)
        logging.info(f"[S2500 ENVIO] Iniciando processo de download automatico S-5501...")
        s5501_resultado = None
        try:
            # Aguardar 5 segundos (eSocial pode precisar de tempo para processar)
            import time
            logging.info(f"[S2500 ENVIO] Aguardando 5 segundos antes de consultar S-5501...")
            time.sleep(5)
            logging.info(f"[S2500 ENVIO] Consultando S-5501 no eSocial agora...")
            
            # Reutilizar lógica do endpoint baixar-retorno
            resultado_s5501 = client.consultar_e_baixar_s5501(
                protocolo=protocolo,
                xml_original_path=xml_full_path,
                cert_path=cert_full_path,
                cert_password=senha_certificado,
                tp_insc_empregador=tp_insc_empregador,
                nr_insc_empregador=nr_insc_empregador
            )
            
            logging.info(f"[S2500 ENVIO] Resultado consulta S-5501: {resultado_s5501.get('sucesso')}, processando={resultado_s5501.get('processando')}, rejeitado={resultado_s5501.get('rejeitado')}")
            
            if resultado_s5501.get('sucesso'):
                # S-5501 baixado com sucesso
                s5501_path = resultado_s5501['s5501_path']
                
                with open(s5501_path, 'r', encoding='utf-8') as f:
                    s5501_xml_content = f.read()
                
                # Atualizar repos com S-5501
                repos.s5501_xml = s5501_xml_content
                repos.s5501_path = s5501_path
                repos.s5501_baixado_em = datetime.utcnow()
                processo.status = "processed"
                repos.ocorrencias = "Processado com sucesso"
                repos.updated_at = datetime.utcnow()
                processo.updated_at = datetime.utcnow()
                
                if resultado_s5501.get('recibos'):
                    repos.recibos = json_lib.dumps(resultado_s5501['recibos'], ensure_ascii=False)
                    repos.nr_rec_arq_base = resultado_s5501['recibos'][0] if len(resultado_s5501['recibos']) == 1 else json_lib.dumps(resultado_s5501['recibos'], ensure_ascii=False)
                
                db.commit()
                
                logging.info(f"[S2500 ENVIO] S-5501 baixado automaticamente: {s5501_path}")
                s5501_resultado = {
                    "baixado": True,
                    "mensagem": "Retorno S-5501 baixado automaticamente"
                }
            
            elif resultado_s5501.get('processando'):
                logging.info(f"[S2500 ENVIO] S-5501 ainda em processamento no eSocial")
                
                # Atualizar ocorrencias com status de aguardando
                repos.ocorrencias = "Aguardando retorno S-5501. Clique em Consultar em alguns minutos."
                repos.updated_at = datetime.utcnow()
                db.commit()
                
                s5501_resultado = {
                    "baixado": False,
                    "mensagem": "S-5501 ainda nao disponivel. Use o botao Consultar mais tarde."
                }
            
            elif resultado_s5501.get('rejeitado'):
                logging.warning(f"[S2500 ENVIO] Lote REJEITADO pelo eSocial")
                
                # Atualizar com rejeicao - salvar como JSON estruturado
                processo.status = "rejected"
                repos.ocorrencias = json_lib.dumps(resultado_s5501.get('ocorrencias', []), ensure_ascii=False)
                repos.updated_at = datetime.utcnow()
                processo.updated_at = datetime.utcnow()
                db.commit()
                
                s5501_resultado = {
                    "baixado": False,
                    "rejeitado": True,
                    "mensagem": "Lote rejeitado pelo eSocial",
                    "ocorrencias": resultado_s5501.get('ocorrencias', [])
                }
            
            else:
                logging.warning(f"[S2500 ENVIO] Erro ao baixar S-5501: {resultado_s5501.get('mensagem')}")
                
                # Registrar erro em ocorrencias
                repos.ocorrencias = f"{resultado_s5501.get('mensagem', 'Erro ao baixar retorno')}"
                repos.updated_at = datetime.utcnow()
                db.commit()
                
                s5501_resultado = {
                    "baixado": False,
                    "mensagem": resultado_s5501.get('mensagem', 'S-5501 será baixado automaticamente pelo scheduler.')
                }
        
        except Exception as e:
            logging.error(f"[S2500 ENVIO] Excecao ao baixar S-5501 automaticamente: {e}", exc_info=True)
            
            # Não sobrescrever ocorrencias com erro de S-5501 se o envio foi bem-sucedido
            if processo.status == "sent":
                repos.ocorrencias = "Aguardando retorno S-5501. O scheduler tentará automaticamente."
            else:
                repos.ocorrencias = f"Erro ao baixar S-5501: {str(e)[:200]}"
            repos.updated_at = datetime.utcnow()
            db.commit()
            
            s5501_resultado = {
                "baixado": False,
                "mensagem": "S-5501 será baixado automaticamente pelo scheduler a cada 15 min."
            }
        
        # 13. Retornar sucesso
        response = {
            "success": True,
            "message": "XML S-2500 enviado com sucesso para eSocial",
            "protocolo": protocolo,
            "dh_recepcao": dh_recepcao,
            "descricao": resultado.get('descricao'),
            "draft_id": draft_id,
            "ambiente": ambiente,
            "s5501_automatico": s5501_resultado  # Info sobre download automático
        }
        
        if resultado.get('retorno_path'):
            response["retorno_path"] = os.path.basename(resultado['retorno_path'])
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao enviar S-2500 para eSocial: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao enviar para eSocial: {str(e)}")


@app.get("/api/s2500/consultar/{draft_id}")
def consultar_s2500_esocial(
    draft_id: str,
    ambiente: str = ESOCIAL_AMBIENTE,  # Padrão via config.py
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta protocolo de lote S-2500 enviado para eSocial
    
    Segue o mesmo padrão do S-2501 (GET /api/esocial/consultar/{record_id})
    
    Args:
        draft_id: ID do draft S-2500
        ambiente: 'homologacao', 'producao_restrita' ou 'producao'
        
    Returns:
        Status do processamento e recibos
    """
    try:
        from esocial.esocial_client import ESocialClient
        from datetime import datetime
        import os
        import json as json_lib
        
        # 1. Buscar processo e repos
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == int(draft_id)).first()
        
        if not processo:
            raise HTTPException(status_code=404, detail="Processo S-2500 não encontrado")
        
        repos = db.query(models.S2500ReposWebService).filter(
            models.S2500ReposWebService.processo_id == int(draft_id)
        ).first()
        if not repos:
            raise HTTPException(status_code=400, detail="Nenhum envio registrado para este processo.")
        
        # 2. Verificar se tem protocolo
        protocolo = repos.protocolo
        if not protocolo:
            raise HTTPException(
                status_code=400, 
                detail="Este processo não possui protocolo. Envie primeiro usando /api/s2500/send/{draft_id}"
            )
        
        # 3. Buscar certificado ativo
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            raise HTTPException(
                status_code=404, 
                detail="Nenhum certificado ativo encontrado."
            )
        
        # 4. Recuperar senha do certificado
        if not certificado.senha_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Certificado sem senha armazenada. Faça upload novamente do certificado."
            )
        
        try:
            senha_certificado = CertificateManager.decrypt_password(certificado.senha_encrypted)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao recuperar senha do certificado: {str(e)}"
            )
        
        # 5. Caminho do certificado - normalizar (pode estar salvo com caminho Windows absoluto)
        # Usar ntpath.basename para parsear caminhos Windows em Linux
        cert_filename = ntpath.basename(certificado.arquivo_path)
        cert_full_path = os.path.join(
            os.path.dirname(__file__),
            "certificados",
            cert_filename
        )
        
        if not os.path.exists(cert_full_path):
            raise HTTPException(status_code=404, detail=f"Certificado não encontrado: {cert_filename}. Faça upload novamente.")
        
        # 6. Criar cliente eSocial e consultar
        client = ESocialClient(ambiente=ambiente)
        
        resultado = client.consultar_lote(
            protocolo=protocolo,
            cert_path=cert_full_path,
            cert_password=senha_certificado
        )
        
        # 7. Processar resultado
        if not resultado.get('sucesso'):
            erro_msg = resultado.get('erro') or resultado.get('descricao') or 'Erro desconhecido'
            
            # Atualizar repos com erro de consulta
            repos.consulta_erro = erro_msg
            repos.consulta_at = datetime.utcnow()
            repos.updated_at = datetime.utcnow()
            db.commit()
            
            raise HTTPException(status_code=400, detail=erro_msg)
        
        # 8. Sucesso - atualizar repos com resultado
        recibos = resultado.get('recibos', [])
        
        repos.consulta_status = "success"
        repos.consulta_codigo = resultado.get('codigo_resposta')
        repos.consulta_descricao = resultado.get('descricao')
        repos.recibos = json_lib.dumps(recibos, ensure_ascii=False) if recibos else None
        repos.consulta_at = datetime.utcnow()
        repos.updated_at = datetime.utcnow()
        
        # Se tem recibos, significa que foi processado com sucesso
        if recibos:
            processo.status = "processed"
            repos.nrorecibo = recibos[0] if len(recibos) == 1 else json_lib.dumps(recibos, ensure_ascii=False)
        
        # Ocorrências (erros de validação)
        if resultado.get('ocorrencias'):
            repos.ocorrencias = json_lib.dumps(resultado['ocorrencias'], ensure_ascii=False) if isinstance(resultado['ocorrencias'], (list, dict)) else str(resultado['ocorrencias'])
            processo.status = "rejected"
        
        processo.updated_at = datetime.utcnow()
        db.commit()
        
        # Determinar status final
        final_status = processo.status or "pending"
        
        logging.info(
            f"S2500 CONSULTA - processo_id={draft_id}, protocolo={protocolo}, recibos={recibos}, status={final_status}, user={current_user.username}"
        )
        
        return {
            "success": True,
            "status": final_status,
            "codigo_resposta": resultado.get('codigo_resposta'),
            "descricao": resultado.get('descricao'),
            "protocolo": protocolo,
            "recibos": recibos,
            "ocorrencias": resultado.get('ocorrencias'),
            "draft_id": draft_id,
            "ambiente": ambiente
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao consultar S-2500 no eSocial: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao consultar eSocial: {str(e)}")


@app.post("/api/s2500/baixar-retorno/{draft_id}")
async def baixar_retorno_s5501_s2500(
    draft_id: str,
    ambiente: str = ESOCIAL_AMBIENTE,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta o eSocial e baixa automaticamente o retorno S-5501 para um processo S-2500.
    Equivalente ao /api/esocial/s5501/baixar-automatico/{record_id} do S-2501.
    """
    logging.info(f"[S2500 BAIXAR RETORNO] Iniciando - processo_id={draft_id}, ambiente={ambiente}, user={current_user.username}")
    
    try:
        from esocial.esocial_client import ESocialClient
        from datetime import datetime
        import os
        import json as json_lib
        
        # 1. Buscar processo e repos
        processo = db.query(models.S2500Processo).filter(models.S2500Processo.id == int(draft_id)).first()
        
        if not processo:
            raise HTTPException(status_code=404, detail="Processo S-2500 não encontrado")
        
        repos = db.query(models.S2500ReposWebService).filter(
            models.S2500ReposWebService.processo_id == int(draft_id)
        ).first()
        if not repos:
            raise HTTPException(status_code=400, detail="Nenhum envio registrado para este processo.")
        
        # 2. Verificar se tem protocolo
        protocolo = repos.protocolo
        if not protocolo:
            raise HTTPException(
                status_code=400, 
                detail="Este processo não possui protocolo. Envie primeiro usando /api/s2500/send/{draft_id}"
            )
        
        # 3. Buscar certificado ativo
        logging.info(f"[S2500] Buscando certificado ativo...")
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            logging.error(f"[S2500] Nenhum certificado ativo encontrado")
            raise HTTPException(status_code=404, detail="Nenhum certificado ativo encontrado")
        
        logging.info(f"[S2500] Certificado encontrado: {certificado.arquivo_path}")
        
        # 4. Recuperar senha do certificado
        if not certificado.senha_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Certificado sem senha armazenada. Faça upload novamente."
            )
        
        try:
            senha_certificado = CertificateManager.decrypt_password(certificado.senha_encrypted)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao recuperar senha do certificado: {str(e)}"
            )
        
        # 5. Caminho do certificado
        cert_filename = ntpath.basename(certificado.arquivo_path)
        cert_path = os.path.join(
            os.path.dirname(__file__),
            "certificados",
            cert_filename
        )
        
        if not os.path.exists(cert_path):
            raise HTTPException(status_code=404, detail=f"Certificado não encontrado: {cert_filename}")
        
        # 6. Caminho do XML original (coluna dedicada, com fallback)
        xml_gerado = repos.xml_gerado
        if not xml_gerado:
            raise HTTPException(status_code=400, detail="Processo não possui XML gerado. Gere o XML primeiro no Repositório.")
        
        # Criar arquivo temporário
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False, encoding='utf-8') as tmp:
            tmp.write(xml_gerado)
            xml_temp_path = tmp.name
        
        try:
            # 7. Buscar dados do empregador das tabelas normalizadas
            ide_empregador_ret = db.query(models.S2500IdeEmpregador).filter(
                models.S2500IdeEmpregador.processo_id == int(draft_id)
            ).first()
            
            if ide_empregador_ret and ide_empregador_ret.nrInsc:
                tp_insc = ide_empregador_ret.tpInsc or "1"
                nr_insc = ide_empregador_ret.nrInsc or ""
            else:
                # Sem dados normalizados — tentar tabela S-2501 como fallback
                tp_insc = ""
                nr_insc = ""
            
            if not nr_insc:
                empregador = db.query(models.IdeEmpregador).first()
                if empregador:
                    nr_insc = empregador.nrinsc
                    tp_insc = str(empregador.tpinsc)
                else:
                    raise HTTPException(status_code=400, detail="CNPJ do empregador não encontrado")
            
            # 8. Consultar e baixar S-5501
            logging.info(f"[S2500] Consultando eSocial - protocolo={protocolo}, ambiente={ambiente}, empregador={tp_insc}/{nr_insc}")
            client = ESocialClient(ambiente=ambiente)
            
            resultado = client.consultar_e_baixar_s5501(
                protocolo=protocolo,
                xml_original_path=xml_temp_path,
                cert_path=cert_path,
                cert_password=senha_certificado,
                tp_insc_empregador=tp_insc,
                nr_insc_empregador=nr_insc
            )
            
            logging.info(f"[S2500] Resultado eSocial: sucesso={resultado.get('sucesso')}, rejeitado={resultado.get('rejeitado')}, processando={resultado.get('processando')}")
            
            if not resultado['sucesso']:
                # Verificar se foi rejeitado
                if resultado.get('rejeitado'):
                    # Salvar ocorrencias como JSON estruturado (consistente com send route)
                    ocorrencias_json = json_lib.dumps(resultado.get('ocorrencias', []), ensure_ascii=False)
                    
                    # Atualizar processo com rejeicao
                    processo.status = "rejected"
                    repos.ocorrencias = ocorrencias_json
                    processo.updated_at = datetime.utcnow()
                    db.commit()
                    
                    return {
                        "success": False,
                        "message": "Lote rejeitado pelo eSocial",
                        "detalhes": resultado.get('detalhes'),
                        "ocorrencias": resultado.get('ocorrencias', []),
                        "rejeitado": True
                    }
                
                # Verificar se está processando
                if resultado.get('processando') == '201':
                    avisos_texto = ""
                    if resultado.get('avisos'):
                        avisos_texto = "\nAVISOS:\n" + "\n".join([
                            f"Codigo {av['codigo']}: {av['descricao'][:200]}"
                            for av in resultado['avisos']
                        ])
                    
                    # Atualizar com status de aguardando
                    repos.ocorrencias = f"Aguardando retorno S-5501{avisos_texto}"
                    processo.updated_at = datetime.utcnow()
                    db.commit()
                    
                    return {
                        "success": False,
                        "message": "Lote processado com sucesso, mas S-5501 ainda nao esta disponivel",
                        "detalhes": "O eSocial pode demorar alguns minutos. Tente novamente mais tarde.",
                        "avisos": resultado.get('avisos', []),
                        "processando": True
                    }
                else:
                    return {
                        "success": False,
                        "message": resultado.get('mensagem', resultado.get('erro', 'Erro ao baixar S-5501')),
                        "detalhes": resultado.get('detalhes')
                    }
            
            # 9. S-5501 baixado com sucesso - atualizar processo/repos
            s5501_path = resultado['s5501_path']
            
            # Ler XML S-5501
            with open(s5501_path, 'r', encoding='utf-8') as f:
                s5501_xml_content = f.read()
            
            # Atualizar repos com S-5501
            processo.status = "processed"
            repos.s5501_xml = s5501_xml_content
            repos.s5501_path = s5501_path
            repos.s5501_baixado_em = datetime.utcnow()
            processo.updated_at = datetime.utcnow()
            
            # Extrair recibos se houver
            if resultado.get('recibos'):
                repos.recibos = json_lib.dumps(resultado['recibos'], ensure_ascii=False)
                repos.nr_rec_arq_base = resultado['recibos'][0] if len(resultado['recibos']) == 1 else json_lib.dumps(resultado['recibos'], ensure_ascii=False)
            
            db.commit()
            
            logging.info(
                f"S2500 RETORNO BAIXADO - processo_id={draft_id}, protocolo={protocolo}, s5501_path={s5501_path}, user={current_user.username}"
            )
            
            return {
                "success": True,
                "message": "Retorno S-5501 baixado e processado com sucesso!",
                "s5501_path": s5501_path,
                "recibos": resultado.get('recibos', []),
                "processo_id": draft_id
            }
            
        finally:
            # Limpar arquivo temporário
            if os.path.exists(xml_temp_path):
                os.unlink(xml_temp_path)
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao baixar retorno S-5501 do S-2500: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao baixar retorno: {str(e)}")


# ============================================================================
# CACHE S-2500 → S-2501
# Endpoints para compartilhar dados do S-2500 com o S-2501
# ============================================================================

@app.get("/api/s2500/cache/{cpf}")
def get_s2500_worker_cache(
    cpf: str,
    company_id: int = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Busca dados em cache do trabalhador do S-2500
    Usado pelo S-2501 para auto-preencher campos (especialmente codCateg)
    
    Args:
        cpf: CPF do trabalhador (11 dígitos)
        company_id: ID da empresa (opcional, filtra por empresa)
    
    Returns:
        Dados em cache ou {"found": false}
    """
    try:
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        if len(cpf_clean) != 11:
            raise HTTPException(status_code=400, detail="CPF deve ter 11 dígitos")
        
        query = db.query(models.S2500WorkerCache).filter(
            models.S2500WorkerCache.cpf == cpf_clean
        )
        if company_id:
            query = query.filter(models.S2500WorkerCache.company_id == str(company_id))
        
        cache = query.order_by(models.S2500WorkerCache.cached_at.desc()).first()
        
        if not cache:
            return {
                "found": False,
                "message": f"Nenhum cache encontrado para CPF {cpf_clean[:3]}***"
            }
        
        return {
            "found": True,
            "data": {
                "cpf": cache.cpf,
                "company_id": cache.company_id,
                "codCateg": cache.cod_categ or "",
                "tpContr": cache.tp_contr or "",
                "indContr": cache.ind_contr or "",
                "matricula": cache.matricula or "",
                "dtInicio": cache.dt_inicio or "",
                "nmTrab": cache.nm_trab or "",
                "dtNascto": cache.dt_nascto or "",
                "nrProcTrab": cache.nr_proc_trab or "",
                "tpTrib": cache.tp_trib or "",
                "origem": cache.origem or "",
                "nrInscEmpregador": cache.nr_insc_empregador or "",
                "source": cache.source or "S-2500",
                "cached_at": cache.cached_at.isoformat() if cache.cached_at else None,
                "expires_at": cache.expires_at.isoformat() if cache.expires_at else None,
                "processo_id": cache.processo_id or ""
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao buscar cache S-2500: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar cache: {str(e)}")


@app.get("/api/s2500/cache")
def list_s2500_worker_cache(
    company_id: int = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Lista todos os trabalhadores em cache de uma empresa
    """
    try:
        query = db.query(models.S2500WorkerCache)
        if company_id:
            query = query.filter(models.S2500WorkerCache.company_id == str(company_id))
        
        caches = query.order_by(models.S2500WorkerCache.cached_at.desc()).limit(limit).all()
        
        workers = []
        for doc in caches:
            workers.append({
                "cpf": doc.cpf,
                "nmTrab": doc.nm_trab or "",
                "codCateg": doc.cod_categ or "",
                "nrProcTrab": doc.nr_proc_trab or "",
                "cached_at": doc.cached_at.isoformat() if doc.cached_at else None
            })
        
        return {
            "workers": workers,
            "total": len(workers),
            "company_id": company_id
        }
    except Exception as e:
        logging.error(f"Erro ao listar cache S-2500: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao listar cache: {str(e)}")


@app.delete("/api/s2500/cache/{cpf}")
def delete_s2500_worker_cache(
    cpf: str,
    company_id: int = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Remove um trabalhador do cache S-2500
    """
    try:
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        
        query = db.query(models.S2500WorkerCache).filter(
            models.S2500WorkerCache.cpf == cpf_clean
        )
        if company_id:
            query = query.filter(models.S2500WorkerCache.company_id == str(company_id))
        
        deleted_count = query.delete()
        db.commit()
        
        return {
            "success": True,
            "deleted_count": deleted_count,
            "message": f"Cache removido para CPF {cpf_clean[:3]}***"
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao remover cache S-2500: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao remover cache: {str(e)}")


# ═══════════════════════════════════════════════════════════════════════════════
# DATAJUD CNJ - Consulta de Processos Trabalhistas (API Pública Gratuita)
# ═══════════════════════════════════════════════════════════════════════════════

@app.post("/api/datajud/consulta-processo")
async def consultar_processo_datajud(
    payload: dict,
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta processo trabalhista na API Pública do Datajud (CNJ).
    Retorna dados para auto-preenchimento do Step 3 do S-2500.

    Input: { "nrProcTrab": "NNNNNNN-DD.AAAA.J.TT.OOOO" }
    Output: { success, dados: { ufVara, codMunic, idVara, nomeVara, ... } }
    """
    try:
        from datajud_service import consultar_processo

        nr_proc = payload.get("nrProcTrab", "").strip()
        if not nr_proc:
            raise HTTPException(status_code=400, detail="Campo nrProcTrab é obrigatório")

        resultado = consultar_processo(nr_proc)

        if resultado is None:
            return JSONResponse(
                content={
                    "success": False,
                    "message": "Processo não encontrado na base do Datajud/CNJ. "
                               "Verifique o número e tente novamente.",
                    "dados": None
                },
                media_type="application/json; charset=utf-8"
            )

        return JSONResponse(
            content={
                "success": True,
                "message": "Processo encontrado com sucesso!",
                "dados": resultado
            },
            media_type="application/json; charset=utf-8"
        )

    except ValueError as ve:
        logger.warning(f"Datajud - Validação: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Datajud - Erro ao consultar processo: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao consultar processo no Datajud: {str(e)}"
        )


@app.get("/api/serpro/cpf/{cpf}")
async def consultar_cpf_serpro(
    cpf: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta CPF no SERPRO - RETORNA NOME REAL
    """
    try:
        from services.serpro_service import SerpoCPFService
        from datetime import datetime, timedelta
        import json as _json
        
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        
        # Tentar cache SQLite primeiro
        try:
            cached = db.query(models.SerproCacheCPF).filter(
                models.SerproCacheCPF.cpf == cpf_clean,
                models.SerproCacheCPF.expires_at > datetime.utcnow()
            ).first()
            if cached and cached.data:
                logging.info(f"SERPRO CPF {cpf_clean}: CACHE HIT")
                data = _json.loads(cached.data)
                return {
                    "cpf": data.get("ni", cpf_clean),
                    "nome": data.get("nome", ""),
                    "data_nascimento": data.get("nascimento", ""),
                    "situacao": data.get("situacao", {}).get("descricao", ""),
                    "from_cache": True
                }
        except Exception as cache_err:
            logging.warning(f"Cache error: {cache_err}")
        
        # Consulta SERPRO
        logging.info(f"SERPRO CPF {cpf_clean}: CONSULTANDO API...")
        service = SerpoCPFService()
        data = await service.query(cpf)
        
        # Salvar no cache SQLite (90 dias)
        try:
            existing = db.query(models.SerproCacheCPF).filter(
                models.SerproCacheCPF.cpf == cpf_clean
            ).first()
            if existing:
                existing.data = _json.dumps(data)
                existing.cached_at = datetime.utcnow()
                existing.expires_at = datetime.utcnow() + timedelta(days=90)
                existing.cached_by = current_user.username
            else:
                new_cache = models.SerproCacheCPF(
                    cpf=cpf_clean,
                    data=_json.dumps(data),
                    cached_at=datetime.utcnow(),
                    expires_at=datetime.utcnow() + timedelta(days=90),
                    cached_by=current_user.username
                )
                db.add(new_cache)
            db.commit()
            logging.info(f"SERPRO CPF {cpf_clean}: SALVO NO CACHE")
        except Exception as cache_err:
            logging.warning(f"Erro ao salvar cache: {cache_err}")
        
        return {
            "cpf": data.get("ni", cpf),
            "nome": data.get("nome", ""),
            "data_nascimento": data.get("nascimento", ""),
            "situacao": data.get("situacao", {}).get("descricao", ""),
            "from_cache": False
        }
    except Exception as e:
        error_msg = str(e)
        logging.error(f"Erro ao consultar CPF no SERPRO: {error_msg}", exc_info=True)
        if "inválido" in error_msg.lower() or "invalido" in error_msg.lower():
            raise HTTPException(status_code=400, detail="CPF inválido. Verifique os dígitos e tente novamente.")
        elif "não encontrado" in error_msg.lower():
            raise HTTPException(status_code=404, detail="CPF não encontrado no SERPRO.")
        raise HTTPException(status_code=500, detail=f"Erro SERPRO: {error_msg}")


@app.get("/api/serpro/cnpj/{cnpj}")
async def consultar_cnpj_serpro(
    cnpj: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta CNPJ no SERPRO com cache SQLite
    """
    try:
        from services.serpro_service import SerpoCNPJService
        from datetime import datetime, timedelta
        import json as _json
        
        cnpj_clean = "".join(c for c in cnpj if c.isdigit())
        
        # Helper para formatar dados do cache
        def _format_cache_data(data, is_cache=True, is_expired=False):
            endereco = data.get("endereco", {})
            result = {
                "cnpj": data.get("ni", ""),
                "razao_social": data.get("nomeEmpresarial", ""),
                "nome_fantasia": data.get("nomeFantasia", ""),
                "cod_cnae": data.get("cnaePrincipal", {}).get("codigo", ""),
                "nat_jur": data.get("naturezaJuridica", {}).get("codigo", ""),
                "situacao": data.get("situacaoCadastral", {}).get("descricao", ""),
                "logradouro": (endereco.get("tipoLogradouro", "") + " " + endereco.get("logradouro", "")).strip(),
                "numero": endereco.get("numero", ""),
                "complemento": endereco.get("complemento", ""),
                "bairro": endereco.get("bairro", ""),
                "cidade": endereco.get("municipio", {}).get("descricao", ""),
                "uf": endereco.get("uf", ""),
                "cep": endereco.get("cep", ""),
                "from_cache": is_cache
            }
            if is_expired:
                result["cache_expired"] = True
            return result

        # Tentar buscar do cache SQLite primeiro (válido)
        cached = None
        try:
            cached = db.query(models.SerproCacheCNPJ).filter(
                models.SerproCacheCNPJ.cnpj == cnpj_clean
            ).first()
            if cached and cached.data:
                is_valid = cached.expires_at and cached.expires_at > datetime.utcnow()
                if is_valid:
                    logging.info(f"SERPRO CNPJ {cnpj_clean}: CACHE HIT (válido)")
                    data = _json.loads(cached.data)
                    return _format_cache_data(data, is_cache=True)
                else:
                    logging.info(f"SERPRO CNPJ {cnpj_clean}: CACHE EXPIRADO, tentando API...")
        except Exception as cache_err:
            logging.warning(f"Cache error: {cache_err}")
        
        # Tentar consultar SERPRO (pode falhar se não tiver credenciais)
        try:
            import os
            serpro_key = os.getenv("SERPRO_CONSUMER_KEY", "")
            serpro_secret = os.getenv("SERPRO_CONSUMER_SECRET", "")
            
            if not serpro_key or not serpro_secret:
                logging.warning(f"SERPRO CNPJ {cnpj_clean}: Credenciais SERPRO não configuradas")
                # Se tem cache expirado, usa ele como fallback
                if cached and cached.data:
                    logging.info(f"SERPRO CNPJ {cnpj_clean}: Usando CACHE EXPIRADO como fallback")
                    data = _json.loads(cached.data)
                    return _format_cache_data(data, is_cache=True, is_expired=True)
                # Sem cache e sem credenciais
                raise HTTPException(
                    status_code=503,
                    detail="Credenciais SERPRO não configuradas (SERPRO_CONSUMER_KEY/SERPRO_CONSUMER_SECRET). "
                           "Configure o arquivo .env ou preencha os dados manualmente."
                )
            
            logging.info(f"SERPRO CNPJ {cnpj_clean}: CONSULTANDO API...")
            service = SerpoCNPJService()
            data = await service.query_basica(cnpj)
        except HTTPException:
            raise
        except Exception as api_err:
            logging.warning(f"SERPRO API falhou: {api_err}")
            # Se a API falhou mas tem cache (mesmo expirado), usa como fallback
            if cached and cached.data:
                logging.info(f"SERPRO CNPJ {cnpj_clean}: API falhou, usando CACHE EXPIRADO como fallback")
                data = _json.loads(cached.data)
                return _format_cache_data(data, is_cache=True, is_expired=True)
            raise HTTPException(
                status_code=503,
                detail=f"SERPRO indisponível e não há cache para este CNPJ. Erro: {str(api_err)}. "
                       "Preencha os dados manualmente."
            )
        
        # Sucesso na API - Salvar no cache SQLite (90 dias)
        try:
            existing = db.query(models.SerproCacheCNPJ).filter(
                models.SerproCacheCNPJ.cnpj == cnpj_clean
            ).first()
            if existing:
                existing.data = _json.dumps(data)
                existing.cached_at = datetime.utcnow()
                existing.expires_at = datetime.utcnow() + timedelta(days=90)
                existing.cached_by = current_user.username
            else:
                new_cache = models.SerproCacheCNPJ(
                    cnpj=cnpj_clean,
                    data=_json.dumps(data),
                    cached_at=datetime.utcnow(),
                    expires_at=datetime.utcnow() + timedelta(days=90),
                    cached_by=current_user.username
                )
                db.add(new_cache)
            db.commit()
            logging.info(f"SERPRO CNPJ {cnpj_clean}: SALVO NO CACHE")
        except Exception as cache_err:
            logging.warning(f"Erro ao salvar cache: {cache_err}")
        
        return _format_cache_data(data, is_cache=False)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao consultar SERPRO: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao consultar SERPRO: {str(e)}")


@app.get("/api/serpro/simples/{cnpj}")
async def consultar_simples_nacional(
    cnpj: str,
    salvar_empresa: bool = True,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta Simples Nacional por CNPJ no SERPRO com cache SQLite
    
    Retorna:
    - optante_simples: se é optante do Simples Nacional
    - optante_mei: se é MEI (SIMEI)
    - data_opcao_simples: data de opção pelo Simples
    - situacao_simples: situação atual (OPTANTE, NAO_OPTANTE, etc)
    """
    try:
        from services.serpro_service import SerproSimplesCAEPFService
        from datetime import datetime, timedelta
        import json as _json
        
        cnpj_clean = "".join(c for c in cnpj if c.isdigit())
        
        # Tentar buscar do cache SQLite primeiro (90 dias)
        try:
            cached = db.query(models.SerproCacheSimples).filter(
                models.SerproCacheSimples.cnpj == cnpj_clean,
                models.SerproCacheSimples.expires_at > datetime.utcnow()
            ).first()
            if cached and cached.data:
                logging.info(f"SERPRO Simples {cnpj_clean}: CACHE HIT")
                data = _json.loads(cached.data)
                data["from_cache"] = True
                
                # GARANTIR que optante_simples e optante_mei estejam no retorno
                if "optante_simples" not in data:
                    data["optante_simples"] = data.get("situacao_simples") == "OPTANTE"
                if "optante_mei" not in data:
                    data["optante_mei"] = data.get("situacao_mei") == "ENQUADRADO"
                
                # SALVAR NA TABELA SQL QUANDO VIER DO CACHE
                if salvar_empresa:
                    try:
                        empresa = db.query(models.IdeEmpregador).filter(
                            models.IdeEmpregador.nrinsc.like(f"%{cnpj_clean}%")
                        ).first()
                        if empresa and empresa.optante_simples is None:
                            empresa.optante_simples = data.get("optante_simples", False)
                            empresa.optante_mei = data.get("optante_mei", False)
                            empresa.data_opcao_simples = data.get("data_opcao_simples")
                            empresa.data_opcao_mei = data.get("data_opcao_mei")
                            empresa.simples_consultado_em = datetime.utcnow()
                            db.commit()
                            logging.info(f"SERPRO Simples {cnpj_clean}: CACHE -> SALVO NA TABELA ide_empregadors")
                    except Exception as sql_err:
                        logging.warning(f"Erro ao salvar Simples do cache na empresa: {sql_err}")
                
                return data
        except Exception as cache_err:
            logging.warning(f"Cache error: {cache_err}")
        
        # Nao tem cache, consulta SERPRO
        logging.info(f"SERPRO Simples {cnpj_clean}: CONSULTANDO API...")
        service = SerproSimplesCAEPFService()
        data = await service.consultar_simples(cnpj)
        
        # Verificar erros
        if data.get("erro") and data.get("status", 0) >= 400:
            if data.get("erro") == "nao_encontrado":
                data = {
                    "cnpj": cnpj_clean,
                    "optante_simples": False,
                    "optante_mei": False,
                    "situacao_simples": "NAO_OPTANTE",
                    "situacao_mei": "NAO_ENQUADRADO",
                    "from_cache": False
                }
            else:
                raise HTTPException(status_code=data.get("status", 500), detail=data.get("erro", "Erro desconhecido"))
        
        # Salvar no cache SQLite (90 dias)
        try:
            existing = db.query(models.SerproCacheSimples).filter(
                models.SerproCacheSimples.cnpj == cnpj_clean
            ).first()
            if existing:
                existing.data = _json.dumps(data)
                existing.cached_at = datetime.utcnow()
                existing.expires_at = datetime.utcnow() + timedelta(days=90)
                existing.cached_by = current_user.username
            else:
                new_cache = models.SerproCacheSimples(
                    cnpj=cnpj_clean,
                    data=_json.dumps(data),
                    cached_at=datetime.utcnow(),
                    expires_at=datetime.utcnow() + timedelta(days=90),
                    cached_by=current_user.username
                )
                db.add(new_cache)
            db.commit()
            logging.info(f"SERPRO Simples {cnpj_clean}: SALVO NO CACHE SQLite")
        except Exception as cache_err:
            logging.warning(f"Erro ao salvar cache: {cache_err}")
        
        # TAMBÉM SALVAR NA TABELA DE EMPRESAS (SQL)
        if salvar_empresa:
            try:
                empresa = db.query(models.IdeEmpregador).filter(
                    models.IdeEmpregador.nrinsc.like(f"%{cnpj_clean}%")
                ).first()
                if empresa:
                    empresa.optante_simples = data.get("optante_simples", False)
                    empresa.optante_mei = data.get("optante_mei", False)
                    empresa.data_opcao_simples = data.get("data_opcao_simples")
                    empresa.data_opcao_mei = data.get("data_opcao_mei")
                    empresa.simples_consultado_em = datetime.utcnow()
                    db.commit()
                    logging.info(f"SERPRO Simples {cnpj_clean}: SALVO NA TABELA ide_empregadors")
            except Exception as sql_err:
                logging.warning(f"Erro ao salvar Simples na empresa: {sql_err}")
        
        data["from_cache"] = False
        return data
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao consultar Simples Nacional: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao consultar Simples Nacional: {str(e)}")


@app.get("/api/serpro/caepf/{cpf}")
async def consultar_caepf(
    cpf: str,
    salvar_funcionario: bool = True,
    company_id: int = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta CAEPF por CPF no SERPRO
    
    CAEPF = Cadastro de Atividade Econômica da Pessoa Física
    (substitui o antigo CEI para produtores rurais, etc)
    """
    try:
        from services.serpro_service import SerproSimplesCAEPFService
        from datetime import datetime, timedelta
        import json as _json
        
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        
        # Tentar cache SQLite
        try:
            cached = db.query(models.SerproCacheCAEPF).filter(
                models.SerproCacheCAEPF.cpf == cpf_clean,
                models.SerproCacheCAEPF.expires_at > datetime.utcnow()
            ).first()
            if cached and cached.data:
                logging.info(f"SERPRO CAEPF {cpf_clean[:3]}***: CACHE HIT")
                data = _json.loads(cached.data)
                data["from_cache"] = True
                
                # SALVAR NA TABELA SQL QUANDO VIER DO CACHE
                if salvar_funcionario:
                    try:
                        query = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_clean)
                        if company_id:
                            query = query.filter(models.IdeTrab.company_id == company_id)
                        funcionarios = query.all()
                        
                        for func in funcionarios:
                            if func.tem_caepf is None:
                                func.tem_caepf = data.get("tem_inscricao", False)
                                if data.get("inscricoes") and len(data["inscricoes"]) > 0:
                                    primeira = data["inscricoes"][0]
                                    func.caepf_numero = primeira.get("numeroInscricao", "")
                                    func.caepf_tipo = primeira.get("tipoInscricao", "")
                                func.caepf_consultado_em = datetime.utcnow()
                        
                        if funcionarios:
                            db.commit()
                            logging.info(f"SERPRO CAEPF {cpf_clean[:3]}***: CACHE -> SALVO EM {len(funcionarios)} funcionario(s)")
                    except Exception as sql_err:
                        logging.warning(f"Erro ao salvar CAEPF do cache no funcionario: {sql_err}")
                
                return data
        except Exception as cache_err:
            logging.warning(f"Cache error: {cache_err}")
        
        # Consultar SERPRO
        logging.info(f"SERPRO CAEPF {cpf_clean[:3]}***: CONSULTANDO API...")
        service = SerproSimplesCAEPFService()
        data = await service.consultar_caepf(cpf)
        
        if data.get("erro") and data.get("status", 0) >= 400:
            if data.get("erro") == "nao_encontrado":
                data = {
                    "cpf": cpf_clean,
                    "tem_inscricao": False,
                    "inscricoes": [],
                    "from_cache": False
                }
            else:
                raise HTTPException(status_code=data.get("status", 500), detail=data.get("erro"))
        
        # Salvar cache SQLite
        try:
            existing = db.query(models.SerproCacheCAEPF).filter(
                models.SerproCacheCAEPF.cpf == cpf_clean
            ).first()
            if existing:
                existing.data = _json.dumps(data)
                existing.cached_at = datetime.utcnow()
                existing.expires_at = datetime.utcnow() + timedelta(days=90)
                existing.cached_by = current_user.username
            else:
                new_cache = models.SerproCacheCAEPF(
                    cpf=cpf_clean,
                    data=_json.dumps(data),
                    cached_at=datetime.utcnow(),
                    expires_at=datetime.utcnow() + timedelta(days=90),
                    cached_by=current_user.username
                )
                db.add(new_cache)
            db.commit()
            logging.info(f"SERPRO CAEPF {cpf_clean[:3]}***: SALVO NO CACHE SQLite")
        except Exception as cache_err:
            logging.warning(f"Erro ao salvar cache CAEPF: {cache_err}")
        
        # TAMBÉM SALVAR NA TABELA DE FUNCIONÁRIOS (SQL)
        if salvar_funcionario:
            try:
                # Buscar funcionário(s) com esse CPF
                query = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_clean)
                if company_id:
                    query = query.filter(models.IdeTrab.company_id == company_id)
                funcionarios = query.all()
                
                for func in funcionarios:
                    func.tem_caepf = data.get("tem_inscricao", False)
                    if data.get("inscricoes") and len(data["inscricoes"]) > 0:
                        primeira = data["inscricoes"][0]
                        func.caepf_numero = primeira.get("numeroInscricao", "")
                        func.caepf_tipo = primeira.get("tipoInscricao", "")
                    func.caepf_consultado_em = datetime.utcnow()
                
                if funcionarios:
                    db.commit()
                    logging.info(f"SERPRO CAEPF {cpf_clean[:3]}***: SALVO EM {len(funcionarios)} funcionário(s)")
            except Exception as sql_err:
                logging.warning(f"Erro ao salvar CAEPF no funcionário: {sql_err}")
        
        data["from_cache"] = False
        return data
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao consultar CAEPF: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao consultar CAEPF: {str(e)}")


@app.post("/api/companies/from-serpro/{cnpj}")
async def criar_empresa_serpro(
    cnpj: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Cria ou atualiza empresa usando dados do SERPRO + consulta Simples Nacional
    """
    try:
        from services.serpro_service import SerpoCNPJService, SerproSimplesCAEPFService
        service = SerpoCNPJService()
        data = await service.query_basica(cnpj)
        
        cnpj_clean = "".join(c for c in cnpj if c.isdigit())
        
        # Consultar Simples Nacional (SERPRO ou CNPJá fallback)
        simples_data = None
        try:
            simples_service = SerproSimplesCAEPFService()
            simples_data = await simples_service.consultar_simples(cnpj_clean)
            logging.info(f"Simples Nacional consultado para {cnpj_clean}: {simples_data}")
        except Exception as simples_err:
            logging.warning(f"Erro ao consultar Simples Nacional: {simples_err}")
        
        # Verificar se já existe
        existing = db.query(models.IdeEmpregador).filter(
            models.IdeEmpregador.nrinsc.like(f"%{cnpj_clean}%")
        ).first()
        
        if existing:
            # Atualizar dados existentes
            existing.razao_social = data.get("nomeEmpresarial", "")
            existing.nome_fantasia = data.get("nomeFantasia", "")
            if data.get("cnaePrincipal", {}).get("codigo"):
                existing.codCNAE = data.get("cnaePrincipal", {}).get("codigo", "")
            if data.get("naturezaJuridica", {}).get("codigo"):
                existing.natJur = data.get("naturezaJuridica", {}).get("codigo", "")
            # Atualizar dados do Simples Nacional
            if simples_data and not simples_data.get("erro"):
                existing.optante_simples = simples_data.get("optante_simples", False)
                existing.optante_mei = simples_data.get("optante_mei", False)
                existing.data_opcao_simples = simples_data.get("data_opcao_simples") if simples_data.get("optante_simples") else None
                existing.data_opcao_mei = simples_data.get("data_opcao_mei") if simples_data.get("optante_mei") else None
                existing.simples_consultado_em = datetime.utcnow()
            db.commit()
            return {"message": "Empresa atualizada com dados do SERPRO", "id": existing.id, "simples": simples_data}
        else:
            # Criar nova
            new_company = models.IdeEmpregador(
                tplnsc=1,
                nrinsc=cnpj_clean,
                razao_social=data.get("nomeEmpresarial", ""),
                nome_fantasia=data.get("nomeFantasia", ""),
                codCNAE=data.get("cnaePrincipal", {}).get("codigo", ""),
                natJur=data.get("naturezaJuridica", {}).get("codigo", ""),
                user_id=current_user.id,
                optante_simples=simples_data.get("optante_simples", False) if simples_data and not simples_data.get("erro") else False,
                optante_mei=simples_data.get("optante_mei", False) if simples_data and not simples_data.get("erro") else False,
                data_opcao_simples=simples_data.get("data_opcao_simples") if simples_data and simples_data.get("optante_simples") else None,
                data_opcao_mei=simples_data.get("data_opcao_mei") if simples_data and simples_data.get("optante_mei") else None,
                simples_consultado_em=datetime.utcnow() if simples_data else None
            )
            db.add(new_company)
            db.commit()
            db.refresh(new_company)
            return {"message": "Empresa criada com dados do SERPRO", "id": new_company.id, "simples": simples_data}
    except Exception as e:
        logging.error(f"Erro ao criar empresa via SERPRO: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao criar empresa via SERPRO: {str(e)}")


@app.post("/api/companies/from-serpro-cpf/{cpf}")
async def criar_empregador_pf_serpro(
    cpf: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))
):
    """
    Cria empregador Pessoa Física usando dados do SERPRO CPF.
    Usado para empregador doméstico ou PF que é parte em processo trabalhista.
    """
    try:
        from services.serpro_service import SerpoCPFService
        import json as _json
        
        cpf_clean = "".join(c for c in cpf if c.isdigit())
        if len(cpf_clean) != 11:
            raise HTTPException(status_code=400, detail="CPF deve ter 11 dígitos")
        
        # Verificar se já existe
        existing = db.query(models.IdeEmpregador).filter(
            models.IdeEmpregador.nrinsc == cpf_clean
        ).first()
        
        if existing:
            # Atualizar com dados do SERPRO
            try:
                service = SerpoCPFService()
                data = await service.query(cpf_clean)
                existing.nome = data.get("nome", existing.nome)
                existing.razao_social = data.get("nome", existing.razao_social)  # PF: nome = razao_social
                db.commit()
                return {"message": "Empregador PF atualizado com dados do SERPRO", "id": existing.id}
            except Exception as api_err:
                logging.warning(f"Erro ao consultar SERPRO CPF para atualização: {api_err}")
                return {"message": "Empregador PF já cadastrado (sem atualização SERPRO)", "id": existing.id}
        
        # Consultar SERPRO CPF
        service = SerpoCPFService()
        data = await service.query(cpf_clean)
        
        nome = data.get("nome", "")
        
        # Criar empregador PF
        new_company = models.IdeEmpregador(
            tplnsc=2,  # CPF
            nrinsc=cpf_clean,
            nome=nome,
            razao_social=nome,  # PF: razao_social = nome da pessoa
            nome_fantasia="",   # PF não tem nome fantasia
            codCNAE="",         # PF não tem CNAE
            natJur="",          # PF não tem natureza jurídica
            user_id=current_user.id
        )
        db.add(new_company)
        db.commit()
        db.refresh(new_company)
        
        # Salvar no cache CPF
        try:
            existing_cache = db.query(models.SerproCacheCPF).filter(
                models.SerproCacheCPF.cpf == cpf_clean
            ).first()
            if not existing_cache:
                new_cache = models.SerproCacheCPF(
                    cpf=cpf_clean,
                    data=_json.dumps(data),
                    cached_at=datetime.utcnow(),
                    expires_at=datetime.utcnow() + timedelta(days=90),
                    cached_by=current_user.username
                )
                db.add(new_cache)
                db.commit()
        except Exception as cache_err:
            logging.warning(f"Erro ao salvar cache CPF: {cache_err}")
        
        return {
            "message": "Empregador PF criado com dados do SERPRO",
            "id": new_company.id,
            "nome": nome,
            "data_nascimento": data.get("nascimento", "")
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao criar empregador PF via SERPRO: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao criar empregador PF: {str(e)}")


@app.get("/api/processes")
def get_processes(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Lista todos os processos disponíveis
    """
    try:
        processes = db.query(models.IdeProc).all()
        return [{"nrProc": p.nrProc, "tpProc": p.tpProc} for p in processes]
    except Exception as e:
        logging.error(f"Erro ao buscar processos: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar processos: {str(e)}")


@app.get("/api/processes/cpf/{cpf}")
def get_processes_by_cpf(cpf: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Lista todos os processos vinculados a um CPF específico
    """
    try:
        # Buscar ide_trabs deste CPF
        ide_trabs = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf).all()
        
        if not ide_trabs:
            return []
        
        # Pegar os evt_cont_proc_id únicos
        evt_cont_proc_ids = list(set([t.evt_cont_proc_id for t in ide_trabs if t.evt_cont_proc_id]))
        
        if not evt_cont_proc_ids:
            return []
        
        # Buscar os processos vinculados
        processos = db.query(models.EvtContProc).filter(
            models.EvtContProc.id.in_(evt_cont_proc_ids)
        ).all()
        
        # Retornar processos únicos
        processos_unicos = {}
        for p in processos:
            if p.nrProcTrab and p.nrProcTrab not in processos_unicos:
                processos_unicos[p.nrProcTrab] = {
                    "nrProc": p.nrProcTrab,
                    "tpProc": p.tpProc
                }
        
        return list(processos_unicos.values())
    except Exception as e:
        logging.error(f"Erro ao buscar processos do CPF {cpf}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao buscar processos: {str(e)}")



# --- Certificados Digitais Endpoints ---

@app.post("/api/certificado/upload")
async def upload_certificado(
    file: UploadFile = File(...),
    senha: str = Form(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Upload e validação de certificado digital A1
    """
    try:
        # Validar extensão
        if not file.filename.endswith('.pfx'):
            raise HTTPException(status_code=400, detail="Apenas arquivos .pfx são aceitos")
        
        # Ler conteúdo do arquivo
        pfx_data = await file.read()
        
        # Validar certificado
        cert_info = CertificateManager.validate_pfx(pfx_data, senha)
        
        # Extrair CPF/CNPJ do certificado (NOVO - Fev/2026)
        cert_details = CertificateExtractor.extract_certificate_info(pfx_data, senha)
        
        # Verificar se já existe certificado com mesmo número de série
        existing = db.query(models.Certificado).filter(
            models.Certificado.numero_serie == cert_info["numero_serie"]
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=400, 
                detail="Certificado já cadastrado no sistema"
            )
        
        # Salvar arquivo
        filepath = CertificateManager.save_certificate(
            pfx_data, 
            cert_info["cnpj"], 
            cert_info["numero_serie"]
        )
        
        # Desativar certificados anteriores do mesmo CNPJ
        db.query(models.Certificado).filter(
            models.Certificado.cnpj == cert_info["cnpj"],
            models.Certificado.ativo == True
        ).update({"ativo": False})
        
        # Salvar no banco
        certificado = models.Certificado(
            cnpj=cert_info["cnpj"],
            nome_titular=cert_info["nome_titular"],
            arquivo_path=filepath,
            senha_hash=CertificateManager.hash_password(senha),  # Manter para compatibilidade
            senha_encrypted=CertificateManager.encrypt_password(senha),  # Nova forma segura
            validade=cert_info["validade"],
            emissor=cert_info["emissor"],
            numero_serie=cert_info["numero_serie"],
            ativo=True,
            upload_por=current_user.username,
            # NOVOS CAMPOS (Fev/2026)
            cpf_titular=cert_details.get('cpf_titular') if cert_details.get('sucesso') else None,
            tipo_titular=cert_details.get('tipo_titular', 'PF') if cert_details.get('sucesso') else 'PF'
        )
        
        db.add(certificado)
        db.commit()
        db.refresh(certificado)
        
        return {
            "success": True,
            "message": "Certificado enviado e validado com sucesso",
            "certificado": {
                "id": certificado.id,
                "cnpj": certificado.cnpj,
                "nome_titular": certificado.nome_titular,
                "validade": certificado.validade.strftime("%d/%m/%Y"),
                "emissor": certificado.emissor,
                "numero_serie": certificado.numero_serie
            }
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logging.error(f"Erro ao fazer upload de certificado: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao processar certificado: {str(e)}")


@app.get("/api/certificado/ativo")
def get_certificado_ativo(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retorna informações do certificado ativo
    """
    try:
        # Buscar empregador do usuário (pode não existir em DB nova)
        empregador = db.query(models.IdeEmpregador).first()
        
        certificado = None
        
        # Se tem empregador, tentar match por CNPJ primeiro
        if empregador and empregador.nrinsc:
            nrinsc_limpo = empregador.nrinsc.replace('.', '').replace('/', '').replace('-', '')
            certificado = db.query(models.Certificado).filter(
                models.Certificado.cnpj == nrinsc_limpo,
                models.Certificado.ativo == True
            ).first()
        
        # Fallback: buscar qualquer certificado ativo (essencial para DB nova)
        if not certificado:
            certificado = db.query(models.Certificado).filter(
                models.Certificado.ativo == True
            ).first()
        
        if not certificado:
            return {"success": False, "message": "Nenhum certificado ativo encontrado"}
        
        # Verificar se está vencido
        dias_restantes = (certificado.validade - datetime.now()).days
        
        return {
            "success": True,
            "certificado": {
                "id": certificado.id,
                "cnpj": certificado.cnpj,
                "cpf_titular": certificado.cpf_titular,
                "tipo_titular": certificado.tipo_titular,
                "nome_titular": certificado.nome_titular,
                "validade": certificado.validade.strftime("%d/%m/%Y"),
                "emissor": certificado.emissor,
                "dias_restantes": dias_restantes,
                "vencido": dias_restantes < 0,
                "upload_em": certificado.upload_em.strftime("%d/%m/%Y %H:%M"),
                "upload_por": certificado.upload_por
            }
        }
        
    except Exception as e:
        logging.error(f"Erro ao buscar certificado: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/certificado/{certificado_id}")
def delete_certificado(
    certificado_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Remove certificado do sistema
    """
    try:
        certificado = db.query(models.Certificado).filter(
            models.Certificado.id == certificado_id
        ).first()
        
        if not certificado:
            raise HTTPException(status_code=404, detail="Certificado não encontrado")
        
        # Remover arquivo do disco
        if os.path.exists(certificado.arquivo_path):
            os.remove(certificado.arquivo_path)
        
        # Remover do banco
        db.delete(certificado)
        db.commit()
        
        return {"success": True, "message": "Certificado removido com sucesso"}
        
    except Exception as e:
        logging.error(f"Erro ao remover certificado: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/certificado/info-completa")
def get_certificado_info_completa(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retorna informações completas do certificado ativo incluindo CPF e tipo
    (Usado para seleção de assinante ao gerar XMLs)
    """
    try:
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            return {"success": False, "message": "Nenhum certificado ativo encontrado"}
        
        # Verificar se está vencido
        dias_restantes = (certificado.validade - datetime.now()).days
        
        # Buscar empresas cadastradas (possíveis representadas)
        empresas = db.query(models.IdeEmpregador).all()
        empresas_list = [
            {
                "cnpj": emp.nrinsc,
                "nome": emp.nome or emp.razao_social or emp.nome_fantasia or f"CNPJ {emp.nrinsc}",
                "razao_social": emp.razao_social,
                "nome_fantasia": emp.nome_fantasia
            }
            for emp in empresas
        ]
        
        return {
            "success": True,
            "certificado": {
                "id": certificado.id,
                "cnpj": certificado.cnpj,
                "cpf_titular": certificado.cpf_titular,
                "nome_titular": certificado.nome_titular,
                "tipo_titular": certificado.tipo_titular or 'PF',
                "validade": certificado.validade.strftime("%d/%m/%Y"),
                "emissor": certificado.emissor,
                "dias_restantes": dias_restantes,
                "vencido": dias_restantes < 0,
                "upload_em": certificado.upload_em.strftime("%d/%m/%Y %H:%M"),
                "upload_por": certificado.upload_por,
                "numero_serie": certificado.numero_serie
            },
            "empresas_cadastradas": empresas_list
        }
        
    except Exception as e:
        logging.error(f"Erro ao buscar informações do certificado: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/certificado/sincronizar-procuracoes")
def sincronizar_procuracoes(
    ambiente: str = "producao-restrita",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    ⚠️ SINCRONIZAÇÃO AUTOMÁTICA DESATIVADA
    
    A API de consulta de procurações do eSocial retorna 404.
    Aguardando API paga para reativar funcionalidade.
    
    Use o cadastro manual em /api/certificado/procuracoes/manual
    """
    return {
        "sucesso": False,
        "erro": "Sincronização automática temporariamente desativada",
        "mensagem": "A API do eSocial não está disponível. Use o cadastro manual de procurações.",
        "total_procuracoes": 0,
        "novas": 0,
        "atualizadas": 0
    }
    
    # ============================================================================
    # CÓDIGO COMENTADO - API PAGA NECESSÁRIA
    # ============================================================================
    # try:
    #     # Buscar certificado ativo
    #     certificado = db.query(models.Certificado).filter(
    #         models.Certificado.ativo == True
    #     ).first()
    #     
    #     if not certificado:
    #         return {"success": False, "message": "Nenhum certificado ativo encontrado"}
    #     
    #     if not certificado.cpf_titular:
    #         return {
    #             "success": False, 
    #             "message": "Certificado sem CPF. Execute o script de atualização primeiro."
    #         }
    #     
    #     # Descriptografar senha
    #     senha = CertificateManager.decrypt_password(certificado.senha_encrypted)
    #     
    #     # Caminho completo do certificado
    #     cert_full_path = os.path.join(
    #         os.path.dirname(__file__),
    #         certificado.arquivo_path
    #     )
    #     
    #     # Sincronizar procurações via API SOAP oficial do eSocial
    #     resultado = ProcuracaoListaService.sincronizar_procuracoes_banco(
    #         certificado_id=certificado.id,
    #         cert_path=cert_full_path,
    #         cert_password=senha,
    #         ambiente=ambiente,
    #         db_session=db
    #     )
    #     
    #     return resultado
    #     
    # except Exception as e:
    #     logging.error(f"Erro ao sincronizar procurações: {e}", exc_info=True)
    #     raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/certificado/procuracoes/manual")
def adicionar_procuracao_manual(
    cnpj_cpf_outorgante: str = Form(...),
    nome_outorgante: str = Form(...),
    data_inicio: str = Form(None),
    data_fim: str = Form(None),
    tipos_eventos: str = Form(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Adiciona procuração manualmente (sem consultar eSocial)
    
    Útil quando o webservice do eSocial não está disponível
    """
    try:
        import json
        from datetime import datetime
        
        # Buscar certificado ativo
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            return {"success": False, "message": "Nenhum certificado ativo encontrado"}
        
        # Determinar tipo (PF ou PJ)
        cnpj_cpf_limpo = ''.join(filter(str.isdigit, cnpj_cpf_outorgante))
        tipo_outorgante = 'PJ' if len(cnpj_cpf_limpo) == 14 else 'PF'
        
        # Parse de eventos
        eventos_list = []
        if tipos_eventos:
            eventos_list = [e.strip() for e in tipos_eventos.split(',')]
        
        # Parse de datas
        dt_inicio = None
        dt_fim = None
        
        if data_inicio:
            try:
                dt_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
            except:
                pass
        
        if data_fim:
            try:
                dt_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
            except:
                pass
        
        # Verificar se já existe
        proc_existente = db.query(models.ProcuracaoEletronica).filter(
            models.ProcuracaoEletronica.certificado_id == certificado.id,
            models.ProcuracaoEletronica.cnpj_cpf_outorgante == cnpj_cpf_limpo
        ).first()
        
        if proc_existente:
            # Atualizar
            proc_existente.nome_outorgante = nome_outorgante
            proc_existente.data_inicio = dt_inicio
            proc_existente.data_fim = dt_fim
            proc_existente.tipos_eventos_autorizados = json.dumps(eventos_list)
            proc_existente.status = 'ativa'
            mensagem = "Procuração atualizada com sucesso"
        else:
            # Criar nova
            nova_proc = models.ProcuracaoEletronica(
                certificado_id=certificado.id,
                cnpj_cpf_outorgante=cnpj_cpf_limpo,
                nome_outorgante=nome_outorgante,
                tipo_outorgante=tipo_outorgante,
                data_inicio=dt_inicio,
                data_fim=dt_fim,
                tipos_eventos_autorizados=json.dumps(eventos_list),
                status='ativa',
                validada_em=datetime.now()
            )
            db.add(nova_proc)
            mensagem = "Procuração adicionada com sucesso"
        
        db.commit()
        
        return {
            "success": True,
            "message": mensagem
        }
        
    except Exception as e:
        logging.error(f"Erro ao adicionar procuração manual: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/certificado/procuracoes")
def listar_procuracoes(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Lista procurações eletrônicas do certificado ativo
    
    Returns:
        {
            "success": bool,
            "procuracoes": [
                {
                    "id": int,
                    "cnpj_cpf_outorgante": str,
                    "nome_outorgante": str,
                    "tipo_outorgante": str,
                    "numero_procuracao": str,
                    "data_inicio": str,
                    "data_fim": str,
                    "tipos_eventos_autorizados": [],
                    "status": str,
                    "validada_em": str
                }
            ]
        }
    """
    try:
        # Buscar certificado ativo
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            return {"success": False, "message": "Nenhum certificado ativo encontrado"}
        
        # Buscar procurações do certificado
        procuracoes = db.query(models.ProcuracaoEletronica).filter(
            models.ProcuracaoEletronica.certificado_id == certificado.id
        ).all()
        
        import json
        
        procuracoes_list = []
        for proc in procuracoes:
            # Parse JSON de eventos
            try:
                eventos = json.loads(proc.tipos_eventos_autorizados) if proc.tipos_eventos_autorizados else []
            except:
                eventos = []
            
            procuracoes_list.append({
                "id": proc.id,
                "cnpj_cpf_outorgante": proc.cnpj_cpf_outorgante,
                "nome_outorgante": proc.nome_outorgante,
                "tipo_outorgante": proc.tipo_outorgante,
                "numero_procuracao": proc.numero_procuracao,
                "data_inicio": proc.data_inicio.strftime("%d/%m/%Y") if proc.data_inicio else None,
                "data_fim": proc.data_fim.strftime("%d/%m/%Y") if proc.data_fim else None,
                "tipos_eventos_autorizados": eventos,
                "nivel_acesso": proc.nivel_acesso,
                "status": proc.status,
                "validada_em": proc.validada_em.strftime("%d/%m/%Y %H:%M") if proc.validada_em else None,
                "criada_em": proc.criada_em.strftime("%d/%m/%Y %H:%M") if proc.criada_em else None
            })
        
        return {
            "success": True,
            "total": len(procuracoes_list),
            "procuracoes": procuracoes_list
        }
        
    except Exception as e:
        logging.error(f"Erro ao listar procurações: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/certificado/procuracoes/{procuracao_id}")
def excluir_procuracao(
    procuracao_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Exclui uma procuração eletrônica
    """
    try:
        # Buscar certificado ativo
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            return {"success": False, "message": "Nenhum certificado ativo encontrado"}
        
        # Buscar procuração
        procuracao = db.query(models.ProcuracaoEletronica).filter(
            models.ProcuracaoEletronica.id == procuracao_id,
            models.ProcuracaoEletronica.certificado_id == certificado.id
        ).first()
        
        if not procuracao:
            return {"success": False, "message": "Procuração não encontrada"}
        
        # Excluir
        db.delete(procuracao)
        db.commit()
        
        return {
            "success": True,
            "message": "Procuração excluída com sucesso"
        }
        
    except Exception as e:
        db.rollback()
        logging.error(f"Erro ao excluir procuração: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
        
    except Exception as e:
        logging.error(f"Erro ao listar procurações: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/esocial/assinar/{record_id}")
def assinar_xml(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Assina digitalmente um XML gerado (usa senha armazenada no certificado)
    """
    try:
        from esocial.xml_signer import XMLSignatureManager
        
        # Buscar registro
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        
        if not record.xml_path:
            raise HTTPException(status_code=400, detail="XML não foi gerado para este registro")
        
        # Verificar se já está assinado
        xml_full_path = os.path.join(
            os.path.dirname(__file__), 
            "Repositorio_XML", 
            record.xml_path
        )
        
        if "_ASSINADO" in record.xml_path:
            # Permitir re-assinatura se status for erro (E) ou rejeitado (R) ou enviado com erro
            if record.status in ['E', 'R']:
                logging.info(f"Re-assinando XML após erro/rejeição: record_id={record_id}, status={record.status}")
            elif record.status in ['X', 'N']:  # X=Enviado com erro, N=Não enviado
                logging.info(f"Re-assinando XML não enviado ou com erro: record_id={record_id}")
            else:
                logging.warning(f"Re-assinando XML já assinado: record_id={record_id}, status={record.status}")
        
        if not os.path.exists(xml_full_path):
            raise HTTPException(status_code=404, detail="Arquivo XML não encontrado no disco")
        
        # Buscar certificado ativo (aceita qualquer certificado ativo)
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            raise HTTPException(
                status_code=404, 
                detail="Nenhum certificado digital ativo encontrado. Faça o upload de um certificado primeiro."
            )
        
        # Verificar validade do certificado
        if certificado.validade < datetime.now():
            raise HTTPException(
                status_code=400, 
                detail=f"Certificado vencido em {certificado.validade.strftime('%d/%m/%Y')}"
            )
        
        # Recuperar senha do certificado
        if not certificado.senha_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Certificado sem senha armazenada. Faça upload novamente do certificado."
            )
        
        try:
            senha_certificado = CertificateManager.decrypt_password(certificado.senha_encrypted)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao recuperar senha do certificado: {str(e)}"
            )
        
        # Normalizar caminho do certificado (pode estar salvo com caminho Windows absoluto)
        cert_path = certificado.arquivo_path
        # Usar ntpath.basename para parsear caminhos Windows em Linux
        cert_filename = ntpath.basename(cert_path)
        # Construir caminho correto dentro do container
        cert_full_path = os.path.join(os.path.dirname(__file__), "certificados", cert_filename)
        
        if not os.path.exists(cert_full_path):
            raise HTTPException(
                status_code=404, 
                detail=f"Certificado não encontrado: {cert_filename}. Faça upload novamente."
            )
        
        # Assinar XML
        try:
            signed_xml_path = XMLSignatureManager.sign_xml(
                xml_full_path,
                cert_full_path,
                senha_certificado
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        
        # Atualizar registro com XML assinado
        signed_filename = os.path.basename(signed_xml_path)
        record.xml_path = signed_filename
        record.status = 'A'  # A = Assinado
        record.ocorr = 'XML assinado digitalmente com sucesso'
        
        db.commit()
        
        return {
            "success": True,
            "message": "XML assinado com sucesso",
            "xml_assinado": signed_filename,
            "record_id": record.id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao assinar XML: {e}", exc_info=True)
        
        # Registrar erro no banco para permitir nova tentativa
        try:
            record = db.query(models.ReposWebService).filter(
                models.ReposWebService.id == record_id
            ).first()
            if record:
                record.status = 'E'  # E = Erro
                record.ocorr = f"Erro ao assinar: {str(e)[:200]}"
                db.commit()
                logging.info(f"Status 'E' (erro) salvo no record {record_id}")
        except Exception as db_err:
            logging.warning(f"Não foi possível salvar status de erro: {db_err}")
        
        raise HTTPException(status_code=500, detail=f"Erro ao assinar XML: {str(e)}")


@app.get("/api/esocial/verificar-assinatura/{record_id}")
def verificar_assinatura(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Verifica se um XML está assinado digitalmente
    """
    try:
        from esocial.xml_signer import XMLSignatureManager
        
        # Buscar registro
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record or not record.xml_path:
            raise HTTPException(status_code=404, detail="XML não encontrado")
        
        # Caminho completo do XML
        xml_full_path = os.path.join(
            os.path.dirname(__file__), 
            "Repositorio_XML", 
            record.xml_path
        )
        
        if not os.path.exists(xml_full_path):
            raise HTTPException(status_code=404, detail="Arquivo XML não encontrado no disco")
        
        # Obter informações da assinatura
        signature_info = XMLSignatureManager.get_signature_info(xml_full_path)
        
        return {
            "success": True,
            "assinado": signature_info.get("assinado", False),
            "detalhes": signature_info
        }
        
    except Exception as e:
        logging.error(f"Erro ao verificar assinatura: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/esocial/retorno/{record_id}")
async def visualizar_retorno_esocial(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Visualiza arquivo de retorno do eSocial
    
    Args:
        record_id: ID do registro ReposWebService
    """
    try:
        # Buscar registro
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        
        if not record.xml_path:
            raise HTTPException(status_code=400, detail="Registro não possui XML gerado")
        
        # Procurar arquivo de retorno no diretório
        xml_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
        base_name = record.xml_path.replace('.xml', '').replace('_ASSINADO', '')
        
        # Listar arquivos de retorno
        import glob
        retorno_pattern = os.path.join(xml_dir, f"{base_name}_RETORNO_*.xml")
        retorno_files = glob.glob(retorno_pattern)
        
        if not retorno_files:
            raise HTTPException(
                status_code=404, 
                detail="Nenhum arquivo de retorno encontrado. O XML pode não ter sido enviado ainda."
            )
        
        # Pegar o arquivo mais recente
        retorno_file = max(retorno_files, key=os.path.getctime)
        
        # Ler conteúdo do arquivo
        with open(retorno_file, 'r', encoding='utf-8') as f:
            retorno_xml = f.read()
        
        # Parsear informações importantes do retorno
        from lxml import etree
        try:
            xml_tree = etree.fromstring(retorno_xml.encode('utf-8'))
            
            # Extrair informações principais
            codigo_resposta = xml_tree.xpath('//*[local-name()="cdResposta"]/text()')
            descricao = xml_tree.xpath('//*[local-name()="descResposta"]/text()')
            protocolo = xml_tree.xpath('//*[local-name()="nrProtocolo"]/text()')
            dh_recepcao = xml_tree.xpath('//*[local-name()="dhRecepcao"]/text()')
            
            # Extrair ocorrências (erros/avisos)
            ocorrencias = []
            for ocorr in xml_tree.xpath('//*[local-name()="ocorrencia"]'):
                codigo = ocorr.xpath('.//*[local-name()="codigo"]/text()')
                desc = ocorr.xpath('.//*[local-name()="descricao"]/text()')
                tipo = ocorr.xpath('.//*[local-name()="tipo"]/text()')
                localizacao = ocorr.xpath('.//*[local-name()="localizacao"]/text()')
                
                ocorrencias.append({
                    'codigo': codigo[0] if codigo else None,
                    'descricao': desc[0] if desc else None,
                    'tipo': tipo[0] if tipo else None,
                    'localizacao': localizacao[0] if localizacao else None
                })
            
            info = {
                'codigo_resposta': codigo_resposta[0] if codigo_resposta else None,
                'descricao': descricao[0] if descricao else None,
                'protocolo': protocolo[0] if protocolo else None,
                'dh_recepcao': dh_recepcao[0] if dh_recepcao else None,
                'ocorrencias': ocorrencias if ocorrencias else None
            }
        except:
            info = None
        
        return {
            "success": True,
            "arquivo": os.path.basename(retorno_file),
            "conteudo": retorno_xml,
            "informacoes": info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao visualizar retorno: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/esocial/retorno/download/{record_id}")
async def download_retorno_esocial(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Faz download do arquivo de retorno do eSocial
    
    Args:
        record_id: ID do registro ReposWebService
    """
    from fastapi.responses import FileResponse
    
    try:
        # Buscar registro
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        
        if not record.xml_path:
            raise HTTPException(status_code=400, detail="Registro não possui XML gerado")
        
        # Procurar arquivo de retorno no diretório
        xml_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
        base_name = record.xml_path.replace('.xml', '').replace('_ASSINADO', '')
        
        # Listar arquivos de retorno
        import glob
        retorno_pattern = os.path.join(xml_dir, f"{base_name}_RETORNO_*.xml")
        retorno_files = glob.glob(retorno_pattern)
        
        if not retorno_files:
            raise HTTPException(
                status_code=404, 
                detail="Nenhum arquivo de retorno encontrado. O XML pode não ter sido enviado ainda."
            )
        
        # Pegar o arquivo mais recente
        retorno_file = max(retorno_files, key=os.path.getctime)
        
        return FileResponse(
            path=retorno_file,
            filename=os.path.basename(retorno_file),
            media_type='application/xml'
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao fazer download do retorno: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ENDPOINTS S-5501 (Retorno de Tributos) ====================

@app.post("/api/esocial/s5501/processar/{record_id}")
async def processar_retorno_s5501(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Processa arquivo de retorno S-5501 e salva no banco
    
    Args:
        record_id: ID do registro ReposWebService que originou o retorno
    """
    try:
        import glob
        from esocial.s5501_parser import S5501Parser
        
        # Buscar registro original
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        
        # Procurar arquivo de retorno S-5501
        xml_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
        base_name = record.xml_path.replace('.xml', '').replace('_ASSINADO', '')
        
        # Procurar APENAS arquivos S5501 (não os retornos de protocolo)
        retorno_pattern = os.path.join(xml_dir, f"{base_name}_RETORNO_S5501_*.xml")
        retorno_files = glob.glob(retorno_pattern)
        
        if not retorno_files:
            raise HTTPException(
                status_code=404,
                detail=f"Arquivo de retorno S-5501 não encontrado.\n\nO sistema procura por arquivos com padrão:\n{base_name}_RETORNO_S5501_*.xml\n\nVerifique se:\n1. O arquivo S-5501 foi baixado do portal eSocial\n2. O arquivo está no diretório Repositorio_XML/\n3. O nome do arquivo segue o padrão correto\n\nNota: Os arquivos de protocolo (RETORNO_1.1.*) não são arquivos S-5501."
            )
        
        # Pegar arquivo mais recente
        retorno_file = max(retorno_files, key=os.path.getctime)
        
        # Ler e parsear XML
        with open(retorno_file, 'r', encoding='utf-8') as f:
            xml_content = f.read()
        
        parser = S5501Parser(xml_content)
        dados = parser.parse()
        resumo = parser.get_resumo()
        
        # Verificar se já existe retorno processado para este registro
        retorno_existente = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.repos_webservice_id == record_id
        ).first()
        
        if retorno_existente:
            # Deletar retorno existente (cascade deleta os relacionamentos)
            db.delete(retorno_existente)
            db.commit()
        
        # Criar novo retorno
        novo_retorno = models.RetornoS5501(
            repos_webservice_id=record_id,
            nr_rec_arq_base=resumo['nr_rec_arq_base'],
            tp_insc=dados['ide_empregador']['tp_insc'],
            nr_insc=dados['ide_empregador']['nr_insc'],
            nr_proc_trab=resumo['nr_proc_trab'],
            per_apur=resumo['per_apur'],
            total_periodos=resumo['total_periodos'],
            total_contribuicoes=resumo['total_contribuicoes'],
            total_irrf=resumo['total_irrf'],
            valor_total_contrib=resumo['valor_total_contrib'],
            valor_total_irrf=resumo['valor_total_irrf'],
            valor_total_geral=resumo['valor_total_geral'],
            xml_path=os.path.basename(retorno_file),
            dt_processamento=datetime.now()
        )
        
        db.add(novo_retorno)
        db.flush()  # Para obter o ID
        
        # Salvar tributos por período
        for info_trib in dados['ide_proc']['info_tributos']:
            tributo = models.RetornoS5501Tributo(
                retorno_s5501_id=novo_retorno.id,
                per_ref=info_trib['per_ref']
            )
            db.add(tributo)
            db.flush()
            
            # Salvar contribuições
            for contrib in info_trib['info_cr_contrib']:
                db_contrib = models.RetornoS5501Contrib(
                    tributo_id=tributo.id,
                    tp_cr=contrib['tp_cr'],
                    vr_cr=float(contrib['vr_cr'])
                )
                db.add(db_contrib)
        
        # Salvar IRRF global (fora dos períodos)
        for irrf in dados['ide_proc']['info_cr_irrf']:
            db_irrf = models.RetornoS5501IRRF(
                retorno_s5501_id=novo_retorno.id,
                tp_cr=irrf['tp_cr'],
                vr_cr=float(irrf['vr_cr']),
                vr_juros_mora=float(irrf.get('vr_juros_mora', 0)),
                vr_juros_mora_13=float(irrf.get('vr_juros_mora_13', 0)),
                vr_prev_oficial=float(irrf.get('vr_prev_oficial', 0)),
                vr_prev_oficial_13=float(irrf.get('vr_prev_oficial_13', 0)),
                vr_rend_trib=float(irrf.get('vr_rend_trib', 0)),
                desc_rra=irrf.get('desc_rra'),
                qtd_meses_rra=irrf.get('qtd_meses_rra'),
                vlr_desp_advogados=float(irrf.get('vlr_desp_advogados', 0)),
                vlr_desp_custas=float(irrf.get('vlr_desp_custas', 0))
            )
            db.add(db_irrf)
        
        db.commit()
        db.refresh(novo_retorno)
        
        return {
            "success": True,
            "message": "Retorno S-5501 processado com sucesso",
            "retorno_id": novo_retorno.id,
            "arquivo": os.path.basename(retorno_file),
            "resumo": resumo
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao processar retorno S-5501: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/esocial/s5501/baixar-automatico/{record_id}")
async def baixar_retorno_s5501_automatico(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta o eSocial e baixa automaticamente o retorno S-5501
    
    Args:
        record_id: ID do registro ReposWebService que originou o envio
    """
    try:
        # Buscar registro original
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        
        if not record.protocolo:
            raise HTTPException(
                status_code=400, 
                detail="Registro não possui protocolo. O envio ao eSocial foi bem-sucedido?"
            )
        
        # Buscar certificado
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            raise HTTPException(
                status_code=400,
                detail="Nenhum certificado ativo encontrado no sistema"
            )
        
        # Caminho do certificado (caminho absoluto como no S-2500)
        cert_filename = ntpath.basename(certificado.arquivo_path)
        cert_path = os.path.join(os.path.dirname(__file__), "certificados", cert_filename)
        if not os.path.exists(cert_path):
            raise HTTPException(
                status_code=400,
                detail=f"Arquivo de certificado não encontrado: {cert_filename}"
            )
        
        # Descriptografar senha do certificado
        from esocial.certificate_manager import CertificateManager
        try:
            senha_certificado = CertificateManager.decrypt_password(certificado.senha_encrypted)
        except:
            # Fallback para senha não criptografada (compatibilidade)
            senha_certificado = certificado.senha_encrypted if certificado.senha_encrypted else certificado.senha_hash
        
        # Caminho do XML original
        xml_path = os.path.join("Repositorio_XML", record.xml_path)
        if not os.path.exists(xml_path):
            raise HTTPException(
                status_code=400,
                detail=f"XML original não encontrado: {xml_path}"
            )
        
        # Buscar dados do empregador (prioridade: cnpjEmpr do registro → company_id do trabalhador → fallback)
        empregador = None
        if record.cnpjEmpr:
            empregador = db.query(models.IdeEmpregador).filter(
                models.IdeEmpregador.nrinsc == record.cnpjEmpr
            ).first()
        
        if not empregador and record.cpfTrab:
            cpf_limpo = ''.join(filter(str.isdigit, record.cpfTrab))
            trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_limpo).first()
            if trab and hasattr(trab, 'company_id') and trab.company_id:
                empregador = db.query(models.IdeEmpregador).filter(
                    models.IdeEmpregador.id == trab.company_id
                ).first()
        
        if not empregador:
            empregador = db.query(models.IdeEmpregador).first()
        
        if not empregador:
            raise HTTPException(status_code=400, detail="Dados do empregador não encontrados")
        
        logging.info(f"[S5501-BAIXAR] Empregador encontrado: id={empregador.id}, nrinsc={empregador.nrinsc}")
        
        # Consultar e baixar S-5501
        from esocial.esocial_client import ESocialClient
        
        client = ESocialClient(ambiente=ESOCIAL_AMBIENTE)  # Ambiente via config.py
        
        # REGRA 646: Usar CNPJ raiz (8 dígitos) para empregador não-público
        nr_insc_emp = ''.join(filter(str.isdigit, empregador.nrinsc)) if empregador.nrinsc else ''
        tp_insc_emp = str(empregador.tplnsc) if hasattr(empregador, 'tplnsc') and empregador.tplnsc else '1'
        if tp_insc_emp == '1' and len(nr_insc_emp) > 8:
            nr_insc_emp = nr_insc_emp[:8]  # Raiz CNPJ
        
        resultado = client.consultar_e_baixar_s5501(
            protocolo=record.protocolo,
            xml_original_path=xml_path,
            cert_path=cert_path,
            cert_password=senha_certificado,
            tp_insc_empregador=tp_insc_emp,
            nr_insc_empregador=nr_insc_emp
        )
        
        if not resultado['sucesso']:
            # Verificar se foi rejeitado
            if resultado.get('rejeitado'):
                # Formatar ocorrências para exibição
                ocorrencias_texto = ""
                if resultado.get('ocorrencias'):
                    ocorrencias_texto = "\n".join([
                        f"• Tipo {oc['tipo']} - Código {oc['codigo']}: {oc['descricao'][:200]}"
                        for oc in resultado['ocorrencias']
                    ])
                
                # Atualizar status para RJ (Rejeitado) e salvar detalhes
                record.status = 'RJ'
                mensagem_ocorr = f"❌ REJEITADO - {resultado.get('detalhes', 'Verifique portal eSocial')}"
                if ocorrencias_texto:
                    mensagem_ocorr += f"\n\nOCORRÊNCIAS:\n{ocorrencias_texto}"
                
                record.ocorr = mensagem_ocorr[:2000]  # Limitar tamanho
                db.commit()
                
                return {
                    "success": False,
                    "message": "❌ Lote rejeitado pelo eSocial",
                    "detalhes": resultado.get('detalhes'),
                    "ocorrencias": resultado.get('ocorrencias', []),
                    "rejeitado": True
                }
            
            # Verificar se é processamento em andamento
            if resultado.get('processando') == '201':
                # Lote processado mas S-5501 ainda não disponível
                avisos_texto = ""
                if resultado.get('avisos'):
                    avisos_texto = " (com avisos)"
                
                # Atualizar campo ocorr com status
                mensagem_status = f"⏳ Aguardando retorno S-5501. Lote processado com sucesso{avisos_texto}."
                if resultado.get('avisos'):
                    mensagem_status += "\n⚠️ AVISOS:\n" + "\n".join([
                        f"• Código {av['codigo']}: {av['descricao'][:200]}"
                        for av in resultado['avisos']
                    ])
                
                record.ocorr = mensagem_status[:2000]
                db.commit()
                
                return {
                    "success": False,
                    "message": "⏳ Lote processado com sucesso, mas S-5501 ainda não está disponível",
                    "detalhes": "O eSocial pode demorar de alguns minutos a algumas horas para disponibilizar o retorno S-5501. Isso é normal em ambiente de homologação. Tente novamente mais tarde.",
                    "avisos": resultado.get('avisos', []),
                    "processando": True,
                    "codigo": resultado.get('processando')
                }
            else:
                # Erro real na consulta
                return {
                    "success": False,
                    "message": resultado.get('mensagem', resultado.get('erro', 'Erro ao baixar S-5501')),
                    "detalhes": resultado.get('detalhes'),
                    "processando": False
                }
        
        # S-5501 baixado com sucesso, agora processar automaticamente
        s5501_path = resultado['s5501_path']
        
        # Ler e parsear XML
        with open(s5501_path, 'r', encoding='utf-8') as f:
            xml_content = f.read()
        
        from esocial.s5501_parser import S5501Parser
        parser = S5501Parser(xml_content)
        dados = parser.parse()
        resumo = parser.get_resumo()
        
        # Verificar se já existe retorno processado
        retorno_existente = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.repos_webservice_id == record_id
        ).first()
        
        if retorno_existente:
            db.delete(retorno_existente)
            db.commit()
        
        # Criar novo retorno
        novo_retorno = models.RetornoS5501(
            repos_webservice_id=record_id,
            nr_rec_arq_base=resumo['nr_rec_arq_base'],
            tp_insc=dados['ide_empregador']['tp_insc'],
            nr_insc=dados['ide_empregador']['nr_insc'],
            nr_proc_trab=resumo['nr_proc_trab'],
            per_apur=resumo['per_apur'],
            total_periodos=resumo['total_periodos'],
            total_contribuicoes=resumo['total_contribuicoes'],
            total_irrf=resumo['total_irrf'],
            valor_total_contrib=resumo['valor_total_contrib'],
            valor_total_irrf=resumo['valor_total_irrf'],
            valor_total_geral=resumo['valor_total_geral'],
            xml_path=os.path.basename(s5501_path),
            dt_processamento=datetime.now()
        )
        
        db.add(novo_retorno)
        db.flush()
        
        # Salvar tributos por período
        for info_trib in dados['ide_proc']['info_tributos']:
            tributo = models.RetornoS5501Tributo(
                retorno_s5501_id=novo_retorno.id,
                per_ref=info_trib['per_ref']
            )
            db.add(tributo)
            db.flush()
            
            # Salvar contribuições
            for contrib in info_trib['info_cr_contrib']:
                db_contrib = models.RetornoS5501Contrib(
                    tributo_id=tributo.id,
                    tp_cr=contrib['tp_cr'],
                    vr_cr=float(contrib['vr_cr'])
                )
                db.add(db_contrib)
        
        # Salvar IRRF global
        for irrf in dados['ide_proc']['info_cr_irrf']:
            db_irrf = models.RetornoS5501IRRF(
                retorno_s5501_id=novo_retorno.id,
                tp_cr=irrf['tp_cr'],
                vr_cr=float(irrf['vr_cr']),
                vr_juros_mora=float(irrf.get('vr_juros_mora', 0)),
                vr_juros_mora_13=float(irrf.get('vr_juros_mora_13', 0)),
                vr_prev_oficial=float(irrf.get('vr_prev_oficial', 0)),
                vr_prev_oficial_13=float(irrf.get('vr_prev_oficial_13', 0)),
                vr_rend_trib=float(irrf.get('vr_rend_trib', 0)),
                desc_rra=irrf.get('desc_rra'),
                qtd_meses_rra=irrf.get('qtd_meses_rra'),
                vlr_desp_advogados=float(irrf.get('vlr_desp_advogados', 0)),
                vlr_desp_custas=float(irrf.get('vlr_desp_custas', 0))
            )
            db.add(db_irrf)
        
        db.commit()
        db.refresh(novo_retorno)
        
        # Atualizar status do registro para PS (Processado com Sucesso)
        record.status = 'PS'
        record.ocorr = f"✅ S-5501 processado com sucesso - Total: R$ {resumo['valor_total_geral']:.2f}"
        db.commit()
        
        return {
            "success": True,
            "message": "Retorno S-5501 baixado e processado com sucesso",
            "retorno_id": novo_retorno.id,
            "arquivo": os.path.basename(s5501_path),
            "resumo": resumo
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao baixar retorno S-5501 automaticamente: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/esocial/s5501/scheduler/status")
async def obter_status_scheduler_s5501():
    """
    Retorna o status do scheduler automático de S-5501
    Endpoint público para monitoramento interno
    """
    return status_scheduler_s5501()


@app.get("/api/esocial/s5501/scheduler/logs")
async def obter_logs_scheduler_s5501():
    """
    Retorna os logs estruturados das últimas execuções do scheduler S-5501
    Endpoint público para monitoramento interno
    """
    import json
    import os
    
    log_resumo_path = 's5501_scheduler_resumo.json'
    
    if not os.path.exists(log_resumo_path):
        return {
            'sucesso': True,
            'execucoes': [],
            'mensagem': 'Nenhuma execução registrada ainda'
        }
    
    try:
        with open(log_resumo_path, 'r', encoding='utf-8') as f:
            resumos = json.load(f)
        
        return {
            'sucesso': True,
            'execucoes': resumos,
            'total_execucoes': len(resumos)
        }
    except Exception as e:
        logging.error(f"Erro ao ler logs do scheduler: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao ler logs: {str(e)}")


# ============================================================================
# SCHEDULER DE TABELAS eSOCIAL (CBO, etc) - ATUALIZAÇÃO MENSAL
# ============================================================================

@app.get("/api/esocial/tabelas/scheduler/status")
async def obter_status_scheduler_tabelas():
    """
    Retorna o status do scheduler de atualização de tabelas eSocial.
    Verifica mensalmente se houve CBOs novos ou encerrados.
    """
    return status_scheduler_tabelas()


@app.get("/api/esocial/tabelas/scheduler/logs")
async def obter_logs_scheduler_tabelas_endpoint():
    """
    Retorna o histórico de verificações de tabelas eSocial.
    Inclui detalhes de CBOs adicionados, removidos e alterados.
    """
    logs = obter_logs_tabelas()
    return {
        'sucesso': True,
        'execucoes': logs,
        'total_execucoes': len(logs),
    }


@app.post("/api/esocial/tabelas/atualizar")
async def forcar_atualizacao_tabelas_endpoint():
    """
    Força uma verificação/atualização imediata das tabelas eSocial.
    Baixa a versão mais recente da Tabela 50 (CBO) e compara com a atual.
    Atualiza automaticamente se houver diferenças.
    """
    try:
        resultado = forcar_atualizacao_tabelas()
        return {
            'sucesso': True,
            'resultado': resultado,
        }
    except Exception as e:
        logger.error(f"Erro ao forçar atualização de tabelas: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SCHEDULER FPAS/CNAE - TABELAS 4, 24, 51, 56 (ATUALIZAÇÃO MENSAL)
# ============================================================================

@app.get("/api/esocial/fpas-cnae/scheduler/status")
async def obter_status_scheduler_fpas_cnae():
    """
    Retorna o status do scheduler de atualização FPAS/CNAE.
    Verifica mensalmente as Tabelas 4, 24, 51 e 56 do eSocial.
    """
    return status_scheduler_fpas_cnae()


@app.get("/api/esocial/fpas-cnae/scheduler/logs")
async def obter_logs_scheduler_fpas_cnae_endpoint():
    """
    Retorna o histórico de verificações FPAS/CNAE.
    Inclui detalhes de códigos adicionados, encerrados e alterados.
    """
    logs = obter_logs_fpas_cnae()
    return {
        'sucesso': True,
        'execucoes': logs,
        'total_execucoes': len(logs),
    }


@app.post("/api/esocial/fpas-cnae/atualizar")
async def forcar_atualizacao_fpas_cnae_endpoint():
    """
    Força uma verificação/atualização imediata das tabelas FPAS e CNAE.
    Baixa as Tabelas 4, 24, 51 e 56 do eSocial e compara com o banco.
    Atualiza automaticamente se houver diferenças.
    """
    try:
        resultado = forcar_atualizacao_fpas_cnae()
        return {
            'sucesso': True,
            'resultado': resultado,
        }
    except Exception as e:
        logger.error(f"Erro ao forçar atualização FPAS/CNAE: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SCHEDULER S-2500 - CONSULTA AUTOMÁTICA DE RETORNOS
# ============================================================================

@app.get("/api/esocial/s2500/scheduler/status")
async def obter_status_scheduler_s2500():
    """
    Retorna o status do scheduler automático de S-2500
    Endpoint público para monitoramento interno
    """
    return status_scheduler_s2500()


@app.get("/api/esocial/s2500/scheduler/logs")
async def obter_logs_scheduler_s2500():
    """
    Retorna os logs estruturados das últimas execuções do scheduler S-2500
    Endpoint público para monitoramento interno
    """
    import json
    import os
    
    log_resumo_path = 's2500_scheduler_resumo.json'
    
    if not os.path.exists(log_resumo_path):
        return {
            'sucesso': True,
            'execucoes': [],
            'mensagem': 'Nenhuma execução registrada ainda'
        }
    
    try:
        with open(log_resumo_path, 'r', encoding='utf-8') as f:
            resumos = json.load(f)
        
        return {
            'sucesso': True,
            'execucoes': resumos,
            'total_execucoes': len(resumos)
        }
    except Exception as e:
        logging.error(f"Erro ao ler logs do scheduler S-2500: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao ler logs: {str(e)}")


@app.get("/api/esocial/s2500/scheduler/log-tecnico")
async def obter_log_tecnico_scheduler_s2500(
    linhas: int = 500,
    current_user: models.User = Depends(get_current_user)
):
    """
    Retorna as últimas N linhas do log técnico do scheduler S-2500
    """
    import os
    
    log_path = 's2500_scheduler.log'
    
    if not os.path.exists(log_path):
        return {
            'sucesso': False,
            'mensagem': 'Arquivo de log não encontrado',
            'linhas': []
        }
    
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            todas_linhas = f.readlines()
        
        # Pegar as últimas N linhas
        ultimas_linhas = todas_linhas[-linhas:] if len(todas_linhas) > linhas else todas_linhas
        
        return {
            'sucesso': True,
            'linhas': ultimas_linhas,
            'total_linhas': len(todas_linhas),
            'exibindo': len(ultimas_linhas)
        }
    except Exception as e:
        logging.error(f"Erro ao ler log técnico S-2500: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao ler log: {str(e)}")


# ============================================================================
# S-5501 - VISUALIZAÇÃO DE RETORNOS
# ============================================================================


@app.get("/api/esocial/s5501/scheduler/log-tecnico")
async def obter_log_tecnico_scheduler(
    linhas: int = 500,
    current_user: models.User = Depends(get_current_user)
):
    """
    Retorna as últimas N linhas do log técnico do scheduler S-5501
    """
    import os
    
    log_path = 's5501_scheduler.log'
    
    if not os.path.exists(log_path):
        return {
            'sucesso': False,
            'mensagem': 'Arquivo de log não encontrado',
            'linhas': []
        }
    
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            todas_linhas = f.readlines()
        
        # Pegar as últimas N linhas
        ultimas_linhas = todas_linhas[-linhas:] if len(todas_linhas) > linhas else todas_linhas
        
        return {
            'sucesso': True,
            'linhas': ultimas_linhas,
            'total_linhas': len(todas_linhas),
            'exibindo': len(ultimas_linhas)
        }
    except Exception as e:
        logging.error(f"Erro ao ler log técnico: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao ler log: {str(e)}")


@app.get("/api/esocial/s5501/visualizar/{record_id}")
async def visualizar_retorno_s5501(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Visualiza retorno S-5501 processado
    
    Args:
        record_id: ID do registro ReposWebService
    """
    try:
        # Buscar retorno processado
        retorno = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.repos_webservice_id == record_id
        ).first()
        
        if not retorno:
            raise HTTPException(
                status_code=404,
                detail="Retorno S-5501 não encontrado. Execute o processamento primeiro."
            )
        
        # Buscar tributos com contribuições
        tributos_detalhados = []
        for tributo in retorno.tributos:
            tributos_detalhados.append({
                'per_ref': tributo.per_ref,
                'contribuicoes': [
                    {
                        'tp_cr': c.tp_cr,
                        'vr_cr': float(c.vr_cr)
                    } for c in tributo.contribuicoes
                ]
            })
        
        # Buscar IRRF global
        irrf_list = [
            {
                'tp_cr': i.tp_cr,
                'vr_cr': float(i.vr_cr),
                'vr_juros_mora': float(i.vr_juros_mora) if i.vr_juros_mora else 0,
                'vr_juros_mora_13': float(i.vr_juros_mora_13) if i.vr_juros_mora_13 else 0,
                'vr_prev_oficial': float(i.vr_prev_oficial) if i.vr_prev_oficial else 0,
                'vr_prev_oficial_13': float(i.vr_prev_oficial_13) if i.vr_prev_oficial_13 else 0,
                'vr_rend_trib': float(i.vr_rend_trib) if i.vr_rend_trib else 0,
                'desc_rra': i.desc_rra,
                'qtd_meses_rra': i.qtd_meses_rra,
                'vlr_desp_advogados': float(i.vlr_desp_advogados) if i.vlr_desp_advogados else 0,
                'vlr_desp_custas': float(i.vlr_desp_custas) if i.vlr_desp_custas else 0
            } for i in retorno.irrf_list
        ]
        
        return {
            "resumo": {
                "id": retorno.id,
                "nr_recibo_arquivo_base": retorno.nr_rec_arq_base,
                "nr_proc_trab": retorno.nr_proc_trab,
                "per_apur": retorno.per_apur,
                "total_periodos": retorno.total_periodos,
                "total_contribuicoes": retorno.total_contribuicoes,
                "total_irrf": retorno.total_irrf,
                "valor_total_contrib": str(retorno.valor_total_contrib),
                "valor_total_irrf": str(retorno.valor_total_irrf),
                "valor_total": str(retorno.valor_total_geral),
                "dt_processamento": retorno.dt_processamento.strftime('%d/%m/%Y %H:%M')
            },
            "tributos": tributos_detalhados,
            "irrf": irrf_list
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao visualizar retorno S-5501: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/esocial/s5501/download/{record_id}")
async def download_retorno_s5501_xml(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Download do XML do retorno S-5501
    
    Args:
        record_id: ID do registro ReposWebService
    """
    from fastapi.responses import Response
    
    try:
        # Buscar retorno
        retorno = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.repos_webservice_id == record_id
        ).first()
        
        if not retorno:
            raise HTTPException(status_code=404, detail="Retorno S-5501 não encontrado")
        
        xml_path = os.path.join(
            os.path.dirname(__file__),
            "Repositorio_XML",
            retorno.xml_path
        )
        
        if not os.path.exists(xml_path):
            raise HTTPException(status_code=404, detail="Arquivo XML não encontrado")
        
        with open(xml_path, 'r', encoding='utf-8') as f:
            xml_content = f.read()
        
        return Response(
            content=xml_content,
            media_type="application/xml",
            headers={
                "Content-Disposition": f"attachment; filename={retorno.xml_path}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao fazer download do retorno S-5501: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/esocial/enviar/{record_id}")
async def enviar_esocial(
    record_id: int,
    ambiente: str = Form(ESOCIAL_AMBIENTE),  # Padrão via config.py
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Envia XML assinado para webservice eSocial (usa senha armazenada no certificado)
    
    Args:
        record_id: ID do registro ReposWebService
        ambiente: 'homologacao', 'producao_restrita' ou 'producao'
    """
    try:
        from esocial.esocial_client import ESocialClient
        import json as json_lib
        
        # Buscar registro
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        
        if not record.xml_path:
            raise HTTPException(status_code=400, detail="Registro não possui XML gerado")
        
        if "_ASSINADO" not in record.xml_path:
            raise HTTPException(status_code=400, detail="XML não está assinado. Assine o XML antes de enviar.")
        
        # Caminho completo do XML
        xml_full_path = os.path.join(
            os.path.dirname(__file__),
            "Repositorio_XML",
            record.xml_path
        )
        
        if not os.path.exists(xml_full_path):
            raise HTTPException(status_code=404, detail="Arquivo XML não encontrado no disco")
        
        # Buscar certificado ativo (aceita qualquer certificado ativo)
        certificado = db.query(models.Certificado).filter(
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            raise HTTPException(
                status_code=404, 
                detail="Nenhum certificado ativo encontrado. Faça upload de um certificado antes de enviar."
            )
        
        # Recuperar senha do certificado
        if not certificado.senha_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Certificado sem senha armazenada. Faça upload novamente do certificado."
            )
        
        try:
            senha_certificado = CertificateManager.decrypt_password(certificado.senha_encrypted)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao recuperar senha do certificado: {str(e)}"
            )
        
        # Normalizar caminho do certificado (pode estar salvo com caminho Windows absoluto)
        cert_path = certificado.arquivo_path
        # Usar ntpath.basename para parsear caminhos Windows em Linux
        cert_filename = ntpath.basename(cert_path)
        # Construir caminho correto dentro do container
        cert_full_path = os.path.join(os.path.dirname(__file__), "certificados", cert_filename)
        
        if not os.path.exists(cert_full_path):
            raise HTTPException(
                status_code=404, 
                detail=f"Certificado não encontrado: {cert_filename}. Faça upload novamente."
            )
        
        # Buscar dados do empregador para o lote
        # Usar cnpjEmpr do record para buscar o empregador
        empregador = None
        if record.cnpjEmpr:
            empregador = db.query(models.IdeEmpregador).filter(
                models.IdeEmpregador.nrinsc == record.cnpjEmpr
            ).first()
        
        if not empregador and record.cpfTrab:
            # Fallback: buscar pelo company_id do trabalhador
            cpf_limpo = ''.join(filter(str.isdigit, record.cpfTrab))
            trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_limpo).first()
            if trab and hasattr(trab, 'company_id') and trab.company_id:
                empregador = db.query(models.IdeEmpregador).filter(
                    models.IdeEmpregador.id == trab.company_id
                ).first()
        
        if not empregador:
            # Último fallback: primeiro empregador
            empregador = db.query(models.IdeEmpregador).first()
        
        if not empregador:
            raise HTTPException(status_code=404, detail="Dados do empregador não encontrados no banco de dados. Configure o empregador antes de enviar.")
        
        logging.info(f"[ENVIAR-ESOCIAL] Empregador selecionado: id={empregador.id}, nrinsc={empregador.nrinsc}")
        
        # Determinar tipo de inscrição e número do transmissor (certificado)
        # Se certificado tem CNPJ, usar CNPJ. Caso contrário, usar CPF do titular
        if certificado.cnpj:
            tp_insc_transmissor = '1'  # CNPJ
            nr_insc_transmissor = ''.join(filter(str.isdigit, certificado.cnpj))  # Limpar formatação
        else:
            # Certificado é e-CPF, usar o CPF fornecido pelo usuário
            tp_insc_transmissor = '2'  # CPF
            nr_insc_transmissor = '09332337870'  # CPF do titular do certificado
        
        # Limpar número de inscrição do empregador (remover formatação)
        # REGRA 646: Lote deve usar CNPJ raiz (8 dígitos) para empregador não-público
        nr_insc_empregador_limpo = ''.join(filter(str.isdigit, empregador.nrinsc)) if empregador.nrinsc else ''
        tp_insc_emp = str(empregador.tplnsc) if empregador.tplnsc else '1'
        if tp_insc_emp == '1' and len(nr_insc_empregador_limpo) > 8:
            nr_insc_empregador_limpo = nr_insc_empregador_limpo[:8]  # Usar apenas raiz CNPJ
        
        # Criar cliente eSocial
        client = ESocialClient(ambiente=ambiente)
        
        # Enviar lote com dados do empregador e transmissor
        resultado = client.enviar_lote(
            xml_assinado_path=xml_full_path,
            cert_path=cert_full_path,
            cert_password=senha_certificado,
            grupo='2',  # Grupo 2 = Eventos Não Periódicos (S-2501 Tributos)
            tp_insc_empregador=tp_insc_emp,
            nr_insc_empregador=nr_insc_empregador_limpo,
            tp_insc_transmissor=tp_insc_transmissor,
            nr_insc_transmissor=nr_insc_transmissor
        )
        
        if not resultado.get('sucesso'):
            erro_msg = resultado.get('erro') or resultado.get('descricao') or 'Erro desconhecido'
            ocorrencias = resultado.get('ocorrencias')
            ocorrencias_estruturadas = resultado.get('ocorrencias_estruturadas')
            if ocorrencias:
                erro_msg += f" - Ocorrências: {'; '.join(ocorrencias)}"
            
            # Atualizar status para RJ (Rejeitado) - salvar ocorrências como JSON estruturado (igual S-2500)
            record.status = 'RJ'
            if ocorrencias_estruturadas:
                record.ocorr = json_lib.dumps(ocorrencias_estruturadas, ensure_ascii=False)
            elif ocorrencias:
                record.ocorr = "; ".join(ocorrencias)
            else:
                record.ocorr = erro_msg
            db.commit()
            
            # Retornar erro com dados estruturados (igual S-2500)
            error_detail = {
                "message": erro_msg,
                "ocorrencias": ocorrencias_estruturadas or ocorrencias or [],
                "codigo_resposta": resultado.get('codigo_resposta')
            }
            raise HTTPException(status_code=400, detail=error_detail)
        
        # Atualizar registro com protocolo
        record.nrorecibo = resultado.get('protocolo')
        record.protocolo = resultado.get('protocolo')  # Salvar também no campo protocolo
        record.dtenvio = datetime.now(pytz.timezone('America/Sao_Paulo'))
        
        if resultado.get('dh_recepcao'):
            try:
                record.dtrecep = datetime.fromisoformat(resultado['dh_recepcao'].replace('Z', '+00:00'))
            except:
                record.dtrecep = record.dtenvio
        else:
            record.dtrecep = record.dtenvio
        
        # Definir status baseado no tipo de operação
        if record.tipo == 'R':  # Retificação
            record.status = 'RS'  # RS = Retificado com Sucesso
        elif record.tipo == 'D':  # Exclusão (Deletion)
            record.status = 'E'  # E = Exclusão com Sucesso
        else:  # Envio normal (E)
            record.status = 'S'  # S = Sucesso (enviado)
        
        record.ocorr = resultado.get('descricao', 'Lote recebido com sucesso')
        
        db.commit()
        
        # Log da operação
        protocolo = resultado.get('protocolo')
        logging.info(
            f"ENVIAR_ESOCIAL - User: {current_user.id}, Record ID: {record_id}, Protocolo: {protocolo}"
        )
        
        # DOWNLOAD AUTOMÁTICO DO S-5501 (igual S-2500)
        logging.info(f"[S2501 ENVIO] Iniciando processo de download automático S-5501...")
        s5501_resultado = None
        try:
            import time
            logging.info(f"[S2501 ENVIO] Aguardando 5 segundos antes de consultar S-5501...")
            time.sleep(5)
            logging.info(f"[S2501 ENVIO] Consultando S-5501 no eSocial agora...")
            
            resultado_s5501 = client.consultar_e_baixar_s5501(
                protocolo=protocolo,
                xml_original_path=xml_full_path,
                cert_path=cert_full_path,
                cert_password=senha_certificado,
                tp_insc_empregador=tp_insc_emp,
                nr_insc_empregador=nr_insc_empregador_limpo
            )
            
            logging.info(f"[S2501 ENVIO] Resultado consulta S-5501: sucesso={resultado_s5501.get('sucesso')}, processando={resultado_s5501.get('processando')}, rejeitado={resultado_s5501.get('rejeitado')}")
            
            if resultado_s5501.get('sucesso'):
                s5501_path = resultado_s5501['s5501_path']
                
                with open(s5501_path, 'r', encoding='utf-8') as f:
                    s5501_xml_content = f.read()
                
                # Parsear S-5501 e salvar na tabela RetornoS5501
                try:
                    from esocial.s5501_parser import S5501Parser
                    parser = S5501Parser(s5501_xml_content)
                    dados = parser.parse()
                    resumo = parser.get_resumo()
                    
                    # Remover retorno antigo se existir
                    retorno_existente = db.query(models.RetornoS5501).filter(
                        models.RetornoS5501.repos_webservice_id == record.id
                    ).first()
                    if retorno_existente:
                        db.delete(retorno_existente)
                        db.flush()
                    
                    novo_retorno = models.RetornoS5501(
                        repos_webservice_id=record.id,
                        nr_rec_arq_base=resumo.get('nr_rec_arq_base', ''),
                        tp_insc=dados.get('ide_empregador', {}).get('tp_insc', ''),
                        nr_insc=dados.get('ide_empregador', {}).get('nr_insc', ''),
                        nr_proc_trab=resumo.get('nr_proc_trab', ''),
                        per_apur=resumo.get('per_apur', ''),
                        total_periodos=resumo.get('total_periodos', 0),
                        total_contribuicoes=resumo.get('total_contribuicoes', 0),
                        total_irrf=resumo.get('total_irrf', 0),
                        valor_total_contrib=resumo.get('valor_total_contrib', 0),
                        valor_total_irrf=resumo.get('valor_total_irrf', 0),
                        valor_total_geral=resumo.get('valor_total_geral', 0),
                        xml_path=os.path.basename(s5501_path)
                    )
                    db.add(novo_retorno)
                    db.flush()
                    
                    # Salvar tributos e contribuições
                    for trib in dados.get('tributos', []):
                        tributo_db = models.RetornoS5501Tributo(
                            retorno_s5501_id=novo_retorno.id,
                            per_ref=trib.get('per_ref', '')
                        )
                        db.add(tributo_db)
                        db.flush()
                        
                        for contrib in trib.get('contribuicoes', []):
                            db.add(models.RetornoS5501Contrib(
                                tributo_id=tributo_db.id,
                                tp_cr=contrib.get('tp_cr', ''),
                                vr_cr=contrib.get('vr_cr', 0)
                            ))
                        
                        for irrf in trib.get('irrf', []):
                            db.add(models.RetornoS5501IRRF(
                                retorno_s5501_id=novo_retorno.id,
                                tp_cr=irrf.get('tp_cr', ''),
                                vr_cr=irrf.get('vr_cr', 0)
                            ))
                    
                    logging.info(f"[S2501 ENVIO] RetornoS5501 salvo com sucesso - ID={novo_retorno.id}")
                except Exception as parse_err:
                    logging.warning(f"[S2501 ENVIO] Erro ao parsear S-5501 (retorno salvo apenas como arquivo): {parse_err}")
                
                record.status = "PS"  # PS = Processado com Sucesso
                record.ocorr = "Processado com sucesso - S-5501 baixado"
                db.commit()
                
                logging.info(f"[S2501 ENVIO] S-5501 baixado automaticamente: {s5501_path}")
                s5501_resultado = {
                    "baixado": True,
                    "mensagem": "Retorno S-5501 baixado automaticamente"
                }
            
            elif resultado_s5501.get('processando'):
                logging.info(f"[S2501 ENVIO] S-5501 ainda em processamento no eSocial")
                record.ocorr = "Aguardando retorno S-5501. Use o botão 📥 para baixar."
                db.commit()
                
                s5501_resultado = {
                    "baixado": False,
                    "mensagem": "S-5501 ainda não disponível. Use o botão 📥 para baixar mais tarde."
                }
            
            elif resultado_s5501.get('rejeitado'):
                logging.warning(f"[S2501 ENVIO] Lote REJEITADO pelo eSocial")
                record.status = "RJ"
                record.ocorr = json_lib.dumps(resultado_s5501.get('ocorrencias', []), ensure_ascii=False)
                db.commit()
                
                s5501_resultado = {
                    "baixado": False,
                    "rejeitado": True,
                    "mensagem": "Lote rejeitado pelo eSocial",
                    "ocorrencias": resultado_s5501.get('ocorrencias', [])
                }
            
            else:
                logging.warning(f"[S2501 ENVIO] Erro ao baixar S-5501: {resultado_s5501.get('mensagem')}")
                record.ocorr = f"{resultado_s5501.get('mensagem', 'Erro ao baixar retorno')}"
                db.commit()
                
                s5501_resultado = {
                    "baixado": False,
                    "mensagem": resultado_s5501.get('mensagem', 'S-5501 será baixado automaticamente pelo scheduler.')
                }
        
        except Exception as e:
            logging.error(f"[S2501 ENVIO] Exceção ao baixar S-5501 automaticamente: {e}", exc_info=True)
            # Não sobrescrever ocorr com erro de S-5501 se o envio foi bem-sucedido
            if record.status == 'S':
                record.ocorr = "Aguardando retorno S-5501. O scheduler tentará automaticamente."
            else:
                record.ocorr = f"Enviado. Erro ao baixar S-5501: {str(e)[:200]}"
            db.commit()
            
            s5501_resultado = {
                "baixado": False,
                "mensagem": "S-5501 será baixado automaticamente pelo scheduler a cada 15 min."
            }
        
        # Informações sobre arquivo de retorno
        retorno_info = {}
        if resultado.get('retorno_path'):
            retorno_info = {
                'retorno_salvo': True,
                'retorno_path': os.path.basename(resultado['retorno_path']),
                'retorno_completo': resultado['retorno_path']
            }
        
        return {
            "success": True,
            "message": "XML enviado com sucesso para eSocial",
            "protocolo": protocolo,
            "dh_recepcao": resultado.get('dh_recepcao'),
            "descricao": resultado.get('descricao'),
            "record_id": record.id,
            "s5501_automatico": s5501_resultado,
            **retorno_info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao enviar para eSocial: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao enviar para eSocial: {str(e)}")


@app.get("/api/esocial/consultar/{record_id}")
async def consultar_esocial(
    record_id: int,
    senha_certificado: str,
    ambiente: str = ESOCIAL_AMBIENTE,  # Padrão via config.py
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta protocolo de lote enviado para eSocial
    
    Args:
        record_id: ID do registro ReposWebService
        senha_certificado: senha do certificado digital
        ambiente: 'homologacao', 'producao_restrita' ou 'producao'
    """
    try:
        from esocial.esocial_client import ESocialClient
        
        # Buscar registro
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.id == record_id
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        
        if not record.nrorecibo:
            raise HTTPException(status_code=400, detail="Registro não possui protocolo para consultar")
        
        # Buscar certificado ativo - priorizar empregador do registro
        empregador = None
        if record.cnpjEmpr:
            empregador = db.query(models.IdeEmpregador).filter(
                models.IdeEmpregador.nrinsc == record.cnpjEmpr
            ).first()
        
        if not empregador and record.cpfTrab:
            cpf_limpo = ''.join(filter(str.isdigit, record.cpfTrab))
            trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_limpo).first()
            if trab and hasattr(trab, 'company_id') and trab.company_id:
                empregador = db.query(models.IdeEmpregador).filter(
                    models.IdeEmpregador.id == trab.company_id
                ).first()
        
        if not empregador:
            empregador = db.query(models.IdeEmpregador).first()
        
        if not empregador:
            raise HTTPException(status_code=404, detail="Empregador não encontrado")
        
        certificado = db.query(models.Certificado).filter(
            models.Certificado.cnpj == empregador.nrinsc,
            models.Certificado.ativo == True
        ).first()
        
        if not certificado:
            raise HTTPException(status_code=404, detail="Nenhum certificado ativo encontrado")
        
        # Caminho do certificado
        cert_full_path = os.path.join(
            os.path.dirname(__file__),
            certificado.arquivo_path
        )
        
        if not os.path.exists(cert_full_path):
            raise HTTPException(status_code=404, detail="Arquivo de certificado não encontrado")
        
        # Criar cliente eSocial
        client = ESocialClient(ambiente=ambiente)
        
        # Consultar protocolo
        resultado = client.consultar_lote(
            protocolo=record.nrorecibo,
            cert_path=cert_full_path,
            cert_password=senha_certificado
        )
        
        if not resultado.get('sucesso'):
            erro_msg = resultado.get('erro') or resultado.get('descricao') or 'Erro desconhecido'
            raise HTTPException(status_code=400, detail=erro_msg)
        
        # Atualizar ocorrências se houver
        if resultado.get('ocorrencias'):
            record.ocorr = '; '.join(resultado['ocorrencias'])
            db.commit()
        
        return {
            "success": True,
            "codigo_resposta": resultado.get('codigo_resposta'),
            "descricao": resultado.get('descricao'),
            "recibos": resultado.get('recibos'),
            "ocorrencias": resultado.get('ocorrencias'),
            "record_id": record.id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro ao consultar eSocial: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro ao consultar eSocial: {str(e)}")


# --- User Logs Endpoints ---

@app.get("/user-logs/")
def get_user_logs(
    username: str = None,
    start_date: str = None,
    end_date: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """
    Consultar logs de usuários com filtros opcionais.
    Apenas administradores podem acessar.
    """
    query = db.query(models.UserLog)
    
    if username:
        query = query.filter(models.UserLog.username.ilike(f"%{username}%"))
    
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(models.UserLog.timestamp >= start)
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de data inválido. Use YYYY-MM-DD")
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            end = end.replace(hour=23, minute=59, second=59)
            query = query.filter(models.UserLog.timestamp <= end)
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de data inválido. Use YYYY-MM-DD")
    
    total = query.count()
    logs = query.order_by(models.UserLog.timestamp.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "logs": [
            {
                "id": log.id,
                "username": log.username,
                "timestamp": log.timestamp.isoformat() if log.timestamp else None,
                "action": log.action,
                "description": log.description
            }
            for log in logs
        ]
    }

@app.delete("/user-logs/")
def delete_user_logs(
    start_date: str = None,
    end_date: str = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """
    Limpar logs de usuários por período.
    Apenas administradores podem executar.
    Logs marcados como permanentes (is_permanent=True) não são deletados.
    """
    if not start_date and not end_date:
        raise HTTPException(status_code=400, detail="Informe pelo menos uma data (início ou fim)")
    
    # Query excluindo logs permanentes
    query = db.query(models.UserLog).filter(models.UserLog.is_permanent == False)
    
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(models.UserLog.timestamp >= start)
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de data inválido. Use YYYY-MM-DD")
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            end = end.replace(hour=23, minute=59, second=59)
            query = query.filter(models.UserLog.timestamp <= end)
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de data inválido. Use YYYY-MM-DD")
    
    count = query.count()
    query.delete(synchronize_session=False)
    db.commit()
    
    # Log da própria limpeza
    log_entry = models.UserLog(
        username=current_user.username,
        action="delete_logs",
        description=f"Limpeza de logs executada. {count} registros removidos. Período: {start_date or 'início'} até {end_date or 'fim'}",
        is_permanent=False
    )
    db.add(log_entry)
    db.commit()
    
    return {"message": f"{count} registros de log foram excluídos com sucesso (logs permanentes preservados)", "deleted_count": count}


@app.post("/user-logs/manual-entry")
def create_manual_entry_log(
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Cria um log permanente quando usuário opta por lançamentos manuais.
    Este log não pode ser deletado, mesmo por admin.
    """
    cpf = data.get('cpf_trabalhador', 'N/A')
    description = data.get('description', f'Opção por lançamentos manuais ativada para CPF {cpf}')
    
    log_entry = models.UserLog(
        username=current_user.username,
        action="manual_entry_enabled",
        description=description,
        is_permanent=True  # Marcado como permanente - não pode ser deletado
    )
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    
    return {"message": "Log de lançamento manual registrado com sucesso", "log_id": log_entry.id}


# =====================================================
# --- ENDPOINTS DE TABELAS (CNAE e FPAS) ---
# =====================================================

# --- CNAE Endpoints ---

@app.get("/tabelas/cnae/opcoes/{codcnae}")
def listar_opcoes_cnae(
    codcnae: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Buscar todas as opções de FPAS disponíveis para um código CNAE específico.
    Retorna apenas registros ativos (sem dtfim ou dtfim no futuro).
    Usado no modal de cálculo para mostrar as opções disponíveis.
    """
    # Limpar código CNAE (remover caracteres não numéricos)
    cleaned_cnae = "".join(filter(str.isdigit, codcnae))
    
    if not cleaned_cnae:
        raise HTTPException(status_code=400, detail="Código CNAE inválido")
    
    # Buscar registros ativos para o CNAE
    registros = db.query(models.Cnae).filter(
        models.Cnae.codcnae == cleaned_cnae,
        (models.Cnae.dtfim.is_(None)) | (models.Cnae.dtfim >= date.today())
    ).order_by(models.Cnae.codfpas, models.Cnae.tipo).all()
    
    # Obter cnae_org formatado do primeiro registro (se existir)
    cnae_org = registros[0].cnae_org if registros else None
    
    return {
        "codcnae": cleaned_cnae,
        "cnae_org": cnae_org,
        "total": len(registros),
        "opcoes": [
            {
                "cnae_org": r.cnae_org,
                "codfpas": r.codfpas,
                "rat": float(r.rat) if r.rat else None,
                "cod_terc": r.cod_terc,
                "tipo": r.tipo
            }
            for r in registros
        ]
    }


@app.get("/tabelas/cnae/")
def listar_cnae(
    codcnae: str = None,
    codfpas: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Listar registros da tabela CNAE com filtros opcionais.
    Retorna todos os registros (ativos e histórico).
    """
    query = db.query(models.Cnae)
    
    if codcnae:
        query = query.filter(models.Cnae.codcnae.ilike(f"%{codcnae}%"))
    
    if codfpas:
        query = query.filter(models.Cnae.codfpas == codfpas)
    
    total = query.count()
    registros = query.order_by(models.Cnae.codcnae, models.Cnae.cod_terc).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "registros": [
            {
                "codcnae": r.codcnae,
                "cnae_org": r.cnae_org,
                "codfpas": r.codfpas,
                "rat": float(r.rat) if r.rat else None,
                "descr_ativ": r.descr_ativ,
                "cod_terc": r.cod_terc,
                "op_simples": r.op_simples,
                "mei": r.mei,
                "tipo": r.tipo
            }
            for r in registros
        ]
    }


@app.get("/tabelas/cnae/historico/{codcnae}")
def historico_cnae(
    codcnae: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consultar detalhes de um CNAE específico.
    """
    registros = db.query(models.Cnae).filter(
        models.Cnae.codcnae == codcnae
    ).all()
    
    if not registros:
        raise HTTPException(status_code=404, detail="CNAE não encontrado")
    
    return {
        "total": len(registros),
        "registros": [
            {
                "codcnae": r.codcnae,
                "cnae_org": r.cnae_org,
                "codfpas": r.codfpas,
                "rat": float(r.rat) if r.rat else None,
                "descr_ativ": r.descr_ativ,
                "cod_terc": r.cod_terc,
                "op_simples": r.op_simples,
                "mei": r.mei,
                "tipo": r.tipo
            }
            for r in registros
        ]
    }


@app.post("/tabelas/cnae/")
def criar_cnae(
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """
    Criar novo registro CNAE.
    Registra log permanente da operação.
    """
    # Verificar campos obrigatórios
    required_fields = ['codcnae', 'codfpas', 'cod_terc']
    for field in required_fields:
        if field not in data or not data[field]:
            raise HTTPException(status_code=400, detail=f"Campo '{field}' é obrigatório")
    
    # Verificar se já existe registro com mesma chave
    existing = db.query(models.Cnae).filter(
        models.Cnae.codcnae == data['codcnae'],
        models.Cnae.codfpas == data['codfpas'],
        models.Cnae.cod_terc == data['cod_terc']
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400, 
            detail=f"Já existe registro CNAE com chave {data['codcnae']}/{data['codfpas']}/{data['cod_terc']}"
        )
    
    # Criar novo registro
    novo_cnae = models.Cnae(
        codcnae=data['codcnae'],
        cnae_org=data.get('cnae_org'),
        codfpas=data['codfpas'],
        rat=data.get('rat'),
        descr_ativ=data.get('descr_ativ'),
        cod_terc=data['cod_terc'],
        op_simples=data.get('op_simples'),
        mei=data.get('mei'),
        tipo=data.get('tipo')
    )
    db.add(novo_cnae)
    
    # Log permanente
    log_entry = models.UserLog(
        username=current_user.username,
        action="cnae_create",
        description=f"CNAE criado: {data['codcnae']}/{data['codfpas']}/{data['cod_terc']} - RAT: {data.get('rat')}",
        is_permanent=True
    )
    db.add(log_entry)
    
    db.commit()
    
    return {"message": "CNAE criado com sucesso", "success": True}


@app.put("/tabelas/cnae/{codcnae}/{codfpas}/{cod_terc}")
def alterar_cnae(
    codcnae: str,
    codfpas: str,
    cod_terc: str,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """
    Alterar registro CNAE existente.
    Registra log permanente da operação.
    """
    # Buscar registro atual
    registro_atual = db.query(models.Cnae).filter(
        models.Cnae.codcnae == codcnae,
        models.Cnae.codfpas == codfpas,
        models.Cnae.cod_terc == cod_terc
    ).first()
    
    if not registro_atual:
        raise HTTPException(status_code=404, detail="Registro CNAE não encontrado")
    
    # Guardar valores antigos para log
    valores_antigos = {
        "rat": float(registro_atual.rat) if registro_atual.rat else None,
        "descr_ativ": registro_atual.descr_ativ,
        "op_simples": registro_atual.op_simples,
        "mei": registro_atual.mei,
        "tipo": registro_atual.tipo
    }
    
    # Atualizar registro
    if 'cnae_org' in data:
        registro_atual.cnae_org = data['cnae_org']
    if 'rat' in data:
        registro_atual.rat = data['rat']
    if 'descr_ativ' in data:
        registro_atual.descr_ativ = data['descr_ativ']
    if 'op_simples' in data:
        registro_atual.op_simples = data['op_simples']
    if 'mei' in data:
        registro_atual.mei = data['mei']
    if 'tipo' in data:
        registro_atual.tipo = data['tipo']
    
    # Preparar descrição das mudanças
    mudancas = []
    for campo in ['rat', 'descr_ativ', 'op_simples', 'mei', 'tipo']:
        if campo in data and str(data.get(campo)) != str(valores_antigos.get(campo)):
            mudancas.append(f"{campo}: {valores_antigos.get(campo)} -> {data.get(campo)}")
    
    # Log permanente
    log_entry = models.UserLog(
        username=current_user.username,
        action="cnae_update",
        description=f"CNAE alterado: {codcnae}/{codfpas}/{cod_terc} - Alterações: {'; '.join(mudancas) if mudancas else 'nenhuma'}",
        is_permanent=True
    )
    db.add(log_entry)
    
    db.commit()
    
    return {"message": "CNAE alterado com sucesso", "success": True}


# --- FPAS Endpoints ---

@app.get("/tabelas/fpas/")
def listar_fpas(
    codfpas: str = None,
    tipo_contribuicao: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Listar registros da tabela FPAS com filtros opcionais.
    """
    query = db.query(models.Fpas)
    
    if codfpas:
        query = query.filter(models.Fpas.codfpas == codfpas)
    
    if tipo_contribuicao:
        query = query.filter(models.Fpas.tipo_contribuicao.ilike(f"%{tipo_contribuicao}%"))
    
    total = query.count()
    registros = query.order_by(
        models.Fpas.codfpas,
        models.Fpas.coop.asc(),
        models.Fpas.agro.asc(),
        models.Fpas.cod_receita
    ).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "registros": [
            {
                "id": r.id,
                "codfpas": r.codfpas,
                "tipo_contribuicao": r.tipo_contribuicao,
                "percentual": float(r.percentual) if r.percentual else None,
                "cod_receita": r.cod_receita,
                "cod_terc": r.cod_terc,
                "ini_per": r.ini_per.isoformat() if r.ini_per else None,
                "fim_per": r.fim_per.isoformat() if r.fim_per else None,
                "coop": r.coop,
                "ccp": r.ccp,
                "agro": r.agro
            }
            for r in registros
        ]
    }


@app.get("/tabelas/fpas/historico/{id}")
def historico_fpas(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consultar detalhes de um registro FPAS específico.
    """
    registro = db.query(models.Fpas).filter(models.Fpas.id == id).first()
    
    if not registro:
        raise HTTPException(status_code=404, detail="Registro FPAS não encontrado")
    
    return {
        "id": registro.id,
        "codfpas": registro.codfpas,
        "tipo_contribuicao": registro.tipo_contribuicao,
        "percentual": float(registro.percentual) if registro.percentual else None,
        "cod_receita": registro.cod_receita,
        "cod_terc": registro.cod_terc,
        "ini_per": registro.ini_per.isoformat() if registro.ini_per else None,
        "fim_per": registro.fim_per.isoformat() if registro.fim_per else None,
        "coop": registro.coop,
        "ccp": registro.ccp,
        "agro": registro.agro
    }


@app.post("/tabelas/fpas/")
def criar_fpas(
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """
    Criar novo registro FPAS.
    Registra log permanente da operação.
    """
    # Verificar campos obrigatórios
    required_fields = ['codfpas', 'tipo_contribuicao', 'percentual', 'cod_receita']
    for field in required_fields:
        if field not in data or data[field] is None:
            raise HTTPException(status_code=400, detail=f"Campo '{field}' é obrigatório")
    
    # Converter datas
    try:
        ini_per = datetime.strptime(data['ini_per'], "%Y-%m-%d").date() if data.get('ini_per') else None
        fim_per = datetime.strptime(data['fim_per'], "%Y-%m-%d").date() if data.get('fim_per') else None
    except ValueError:
        raise HTTPException(status_code=400, detail="Formato de data inválido. Use YYYY-MM-DD")
    
    # Criar novo registro
    novo_fpas = models.Fpas(
        codfpas=data['codfpas'],
        tipo_contribuicao=data['tipo_contribuicao'],
        percentual=data['percentual'],
        cod_receita=data['cod_receita'],
        cod_terc=data.get('cod_terc'),
        ini_per=ini_per,
        fim_per=fim_per,
        coop=data.get('coop', 'N'),
        ccp=data.get('ccp', 'N'),
        agro=data.get('agro', 'N')
    )
    db.add(novo_fpas)
    
    # Log permanente
    log_entry = models.UserLog(
        username=current_user.username,
        action="fpas_create",
        description=f"FPAS criado: {data['codfpas']} - {data['tipo_contribuicao']} - Percentual: {data['percentual']}",
        is_permanent=True
    )
    db.add(log_entry)
    
    db.commit()
    db.refresh(novo_fpas)
    
    return {"message": "FPAS criado com sucesso", "success": True, "id": novo_fpas.id}


@app.put("/tabelas/fpas/{id}")
def alterar_fpas(
    id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """
    Alterar registro FPAS existente.
    Registra log permanente da operação.
    """
    # Converter datas
    try:
        ini_per = datetime.strptime(data['ini_per'], "%Y-%m-%d").date() if data.get('ini_per') else None
        fim_per = datetime.strptime(data['fim_per'], "%Y-%m-%d").date() if data.get('fim_per') else None
    except ValueError:
        raise HTTPException(status_code=400, detail="Formato de data inválido. Use YYYY-MM-DD")
    
    # Buscar registro atual
    registro_atual = db.query(models.Fpas).filter(
        models.Fpas.id == id
    ).first()
    
    if not registro_atual:
        raise HTTPException(status_code=404, detail="Registro FPAS não encontrado")
    
    # Guardar valores antigos para log
    valores_antigos = {
        "percentual": float(registro_atual.percentual) if registro_atual.percentual else None,
        "cod_receita": registro_atual.cod_receita,
        "cod_terc": registro_atual.cod_terc,
        "tipo_contribuicao": registro_atual.tipo_contribuicao
    }
    
    # Atualizar registro
    if 'codfpas' in data:
        registro_atual.codfpas = data['codfpas']
    if 'tipo_contribuicao' in data:
        registro_atual.tipo_contribuicao = data['tipo_contribuicao']
    if 'percentual' in data:
        registro_atual.percentual = data['percentual']
    if 'cod_receita' in data:
        registro_atual.cod_receita = data['cod_receita']
    if 'cod_terc' in data:
        registro_atual.cod_terc = data['cod_terc']
    if 'ini_per' in data:
        registro_atual.ini_per = ini_per
    if 'fim_per' in data:
        registro_atual.fim_per = fim_per
    if 'coop' in data:
        registro_atual.coop = data['coop']
    if 'ccp' in data:
        registro_atual.ccp = data['ccp']
    if 'agro' in data:
        registro_atual.agro = data['agro']
    
    # Preparar descrição das mudanças
    mudancas = []
    for campo in ['percentual', 'cod_receita', 'cod_terc', 'tipo_contribuicao']:
        if campo in data and str(data.get(campo)) != str(valores_antigos.get(campo)):
            mudancas.append(f"{campo}: {valores_antigos.get(campo)} -> {data.get(campo)}")
    
    # Log permanente
    log_entry = models.UserLog(
        username=current_user.username,
        action="fpas_update",
        description=f"FPAS alterado: ID {id} ({registro_atual.codfpas}/{registro_atual.tipo_contribuicao}) - Alterações: {'; '.join(mudancas) if mudancas else 'nenhuma'}",
        is_permanent=True
    )
    db.add(log_entry)
    
    db.commit()
    
    return {"message": "FPAS alterado com sucesso", "success": True}


# =====================================================
# --- ENDPOINTS DE PARCELAMENTO IRRF ---
# =====================================================

from dateutil.relativedelta import relativedelta

def calcular_parcelas_art916(valor_total: float) -> list:
    """
    Art. 916 CTN: 30% primeira parcela, restante em 6 parcelas iguais (total 7 parcelas)
    """
    if valor_total <= 0:
        return [0.0] * 7
    primeira = round(valor_total * 0.30, 2)
    restantes = round((valor_total - primeira) / 6, 2)
    parcelas = [primeira] + [restantes] * 5
    ultima = round(valor_total - sum(parcelas), 2)
    parcelas.append(ultima)
    return parcelas


def calcular_parcelas_judicial(valor_total: float, num_parcelas: int) -> list:
    """
    Parcelamento judicial: divisão igual entre as parcelas
    """
    if valor_total <= 0 or num_parcelas <= 0:
        return [0.0] * num_parcelas
    valor_parcela = round(valor_total / num_parcelas, 2)
    parcelas = [valor_parcela] * (num_parcelas - 1)
    ultima = round(valor_total - sum(parcelas), 2)
    parcelas.append(ultima)
    return parcelas


def incrementar_mes(per_apur_pgto: str, meses: int) -> str:
    """
    Incrementa o período de apuração pelo número de meses
    Retorna no formato MM/YYYY para exibição
    """
    try:
        if not per_apur_pgto:
            per_apur_pgto = "2024-01"
        
        # Remover caracteres extras e normalizar
        per_apur_pgto = str(per_apur_pgto).strip()
        
        # Tentar diferentes formatos - verificar "/" primeiro
        if "/" in per_apur_pgto:  # MM/YYYY
            partes = per_apur_pgto.split("/")
            mes, ano = int(partes[0]), int(partes[1])
        elif len(per_apur_pgto) >= 10:  # YYYY-MM-DD
            ano, mes = int(per_apur_pgto[:4]), int(per_apur_pgto[5:7])
        elif len(per_apur_pgto) >= 7:  # YYYY-MM
            ano, mes = int(per_apur_pgto[:4]), int(per_apur_pgto[5:7])
        else:
            return per_apur_pgto
        
        data_base = date(ano, mes, 1)
        nova_data = data_base + relativedelta(months=meses)
        # Retornar no formato MM/YYYY para exibição
        return nova_data.strftime("%m/%Y")
    except Exception as e:
        logging.error(f"Erro ao incrementar mês: {e}, per_apur_pgto: {per_apur_pgto}")
        return per_apur_pgto


@app.post("/api/parcelamento/calcular", response_model=schemas.ParcelamentoIRRFResponse)
def calcular_parcelamento_irrf(
    request: schemas.ParcelamentoIRRFRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Calcula o parcelamento IRRF para um trabalhador.
    - Art. 916: 30% primeira parcela + 6 parcelas iguais
    - Judicial: divisão igual pelo número de parcelas especificado
    """
    # Buscar IdeTrab pelo CPF
    ide_trab = db.query(models.IdeTrab).filter(
        models.IdeTrab.cpfTrab == request.cpfTrab
    ).first()
    
    if not ide_trab:
        raise HTTPException(status_code=404, detail=f"Trabalhador com CPF {request.cpfTrab} não encontrado")
    
    # Buscar EvtContProc para obter perApurPgto
    evt_cont_proc = db.query(models.EvtContProc).filter(
        models.EvtContProc.id == ide_trab.evt_cont_proc_id
    ).first()
    
    per_apur_pgto_base = evt_cont_proc.perApurPgto if evt_cont_proc else "2024-01"
    logging.info(f"perApurPgto base do banco: '{per_apur_pgto_base}', tipo: {type(per_apur_pgto_base)}")
    
    # Buscar TODOS os InfoCRIRRF do trabalhador (cada um é um grupo de parcelamento)
    info_crirrfs = db.query(models.InfoCRIRRF).filter(
        models.InfoCRIRRF.ide_trab_id == ide_trab.id
    ).all()
    
    if not info_crirrfs:
        raise HTTPException(status_code=404, detail="Dados de IRRF não encontrados para este trabalhador")
    
    # Definir número de parcelas
    if request.tipo_parcelamento == "art916":
        num_parcelas = 7
        calc_func = calcular_parcelas_art916
    else:
        num_parcelas = request.num_parcelas or 12
        calc_func = lambda v: calcular_parcelas_judicial(v, num_parcelas)
    
    # Processar cada grupo (InfoCRIRRF) separadamente
    grupos = []
    total_geral_vrCR = 0.0
    total_geral_vrCR13 = 0.0
    total_geral_vrRendTrib = 0.0
    total_geral_vrRendTrib13 = 0.0
    total_geral_vrRendMoleGrave = 0.0
    total_geral_vrRendMoleGrave13 = 0.0
    total_geral_vrRendIsen65 = 0.0
    total_geral_vrRendIsen65Dec = 0.0
    total_geral_vrJurosMora = 0.0
    total_geral_vrJurosMora13 = 0.0
    total_geral_vlrRendIsenNTrib = 0.0
    total_geral_vrPrevOficial = 0.0
    total_geral_vrPrevOficial13 = 0.0
    
    for idx, crirrf in enumerate(info_crirrfs):
        # Buscar InfoIR associado a este InfoCRIRRF
        info_ir = db.query(models.InfoIR).filter(
            models.InfoIR.info_crirrf_id == crirrf.id
        ).first()
        
        logging.info(f"Grupo {idx+1} - tpCR: {crirrf.tpCR}, vrCR: {crirrf.vrCR}, vrCR13: {crirrf.vrCR13}, InfoIR encontrado: {info_ir is not None}")
        if info_ir:
            logging.info(f"  InfoIR id={info_ir.id}: vrRendTrib={info_ir.vrRendTrib}, vrJurosMora={info_ir.vrJurosMora}, vrPrevOficial={info_ir.vrPrevOficial}, vlrRendIsenNTrib={info_ir.vlrRendIsenNTrib}")
        
        # Calcular parcelas para InfoCRIRRF
        parcelas_vrcr = calc_func(float(crirrf.vrCR or 0))
        parcelas_vrcr13 = calc_func(float(crirrf.vrCR13 or 0))
        
        # Calcular parcelas para InfoIR (se existir)
        if info_ir:
            parcelas_rendtrib = calc_func(float(info_ir.vrRendTrib or 0))
            parcelas_rendtrib13 = calc_func(float(info_ir.vrRendTrib13 or 0))
            parcelas_molegrave = calc_func(float(info_ir.vrRendMoleGrave or 0))
            parcelas_molegrave13 = calc_func(float(info_ir.vrRendMoleGrave13 or 0))
            parcelas_isen65 = calc_func(float(info_ir.vrRendIsen65 or 0))
            parcelas_isen65dec = calc_func(float(info_ir.vrRendIsen65Dec or 0))
            parcelas_jurosmora = calc_func(float(info_ir.vrJurosMora or 0))
            parcelas_jurosmora13 = calc_func(float(info_ir.vrJurosMora13 or 0))
            parcelas_isenntrib = calc_func(float(info_ir.vlrRendIsenNTrib or 0))
            parcelas_prevoficial = calc_func(float(info_ir.vrPrevOficial or 0))
            parcelas_prevoficial13 = calc_func(float(info_ir.vrPrevOficial13 or 0))
        else:
            parcelas_rendtrib = [0.0] * num_parcelas
            parcelas_rendtrib13 = [0.0] * num_parcelas
            parcelas_molegrave = [0.0] * num_parcelas
            parcelas_molegrave13 = [0.0] * num_parcelas
            parcelas_isen65 = [0.0] * num_parcelas
            parcelas_isen65dec = [0.0] * num_parcelas
            parcelas_jurosmora = [0.0] * num_parcelas
            parcelas_jurosmora13 = [0.0] * num_parcelas
            parcelas_isenntrib = [0.0] * num_parcelas
            parcelas_prevoficial = [0.0] * num_parcelas
            parcelas_prevoficial13 = [0.0] * num_parcelas
        
        # Montar lista de parcelas para este grupo
        parcelas_grupo = []
        for i in range(num_parcelas):
            per_apur = incrementar_mes(per_apur_pgto_base, i)
            logging.info(f"Parcela {i+1}: per_apur_pgto_base='{per_apur_pgto_base}', meses={i}, resultado='{per_apur}'")
            parcela = schemas.ParcelaItem(
                nro_parcela=i + 1,
                per_apur_pgto=per_apur,
                vrRendTrib=parcelas_rendtrib[i] if i < len(parcelas_rendtrib) else 0.0,
                vrRendTrib13=parcelas_rendtrib13[i] if i < len(parcelas_rendtrib13) else 0.0,
                vrRendMoleGrave=parcelas_molegrave[i] if i < len(parcelas_molegrave) else 0.0,
                vrRendMoleGrave13=parcelas_molegrave13[i] if i < len(parcelas_molegrave13) else 0.0,
                vrRendIsen65=parcelas_isen65[i] if i < len(parcelas_isen65) else 0.0,
                vrRendIsen65Dec=parcelas_isen65dec[i] if i < len(parcelas_isen65dec) else 0.0,
                vrJurosMora=parcelas_jurosmora[i] if i < len(parcelas_jurosmora) else 0.0,
                vrJurosMora13=parcelas_jurosmora13[i] if i < len(parcelas_jurosmora13) else 0.0,
                vlrRendIsenNTrib=parcelas_isenntrib[i] if i < len(parcelas_isenntrib) else 0.0,
                descRendimentoIsenNTrib=info_ir.descRedimentolsenNTrib if info_ir and info_ir.vlrRendIsenNTrib else None,
                vrPrevOficial=parcelas_prevoficial[i] if i < len(parcelas_prevoficial) else 0.0,
                vrPrevOficial13=parcelas_prevoficial13[i] if i < len(parcelas_prevoficial13) else 0.0,
                vrCR=parcelas_vrcr[i] if i < len(parcelas_vrcr) else 0.0,
                vrCR13=parcelas_vrcr13[i] if i < len(parcelas_vrcr13) else 0.0,
                tpCR=crirrf.tpCR
            )
            parcelas_grupo.append(parcela)
        
        # Calcular totais do grupo
        totais_grupo = {
            "vrRendTrib": sum(p.vrRendTrib for p in parcelas_grupo),
            "vrRendTrib13": sum(p.vrRendTrib13 for p in parcelas_grupo),
            "vrRendMoleGrave": sum(p.vrRendMoleGrave for p in parcelas_grupo),
            "vrRendMoleGrave13": sum(p.vrRendMoleGrave13 for p in parcelas_grupo),
            "vrRendIsen65": sum(p.vrRendIsen65 for p in parcelas_grupo),
            "vrRendIsen65Dec": sum(p.vrRendIsen65Dec for p in parcelas_grupo),
            "vrJurosMora": sum(p.vrJurosMora for p in parcelas_grupo),
            "vrJurosMora13": sum(p.vrJurosMora13 for p in parcelas_grupo),
            "vlrRendIsenNTrib": sum(p.vlrRendIsenNTrib for p in parcelas_grupo),
            "vrPrevOficial": sum(p.vrPrevOficial for p in parcelas_grupo),
            "vrPrevOficial13": sum(p.vrPrevOficial13 for p in parcelas_grupo),
            "vrCR": sum(p.vrCR for p in parcelas_grupo),
            "vrCR13": sum(p.vrCR13 for p in parcelas_grupo),
        }
        
        # Acumular totais gerais
        total_geral_vrCR += totais_grupo["vrCR"]
        total_geral_vrCR13 += totais_grupo["vrCR13"]
        total_geral_vrRendTrib += totais_grupo["vrRendTrib"]
        total_geral_vrRendTrib13 += totais_grupo["vrRendTrib13"]
        total_geral_vrRendMoleGrave += totais_grupo["vrRendMoleGrave"]
        total_geral_vrRendMoleGrave13 += totais_grupo["vrRendMoleGrave13"]
        total_geral_vrRendIsen65 += totais_grupo["vrRendIsen65"]
        total_geral_vrRendIsen65Dec += totais_grupo["vrRendIsen65Dec"]
        total_geral_vrJurosMora += totais_grupo["vrJurosMora"]
        total_geral_vrJurosMora13 += totais_grupo["vrJurosMora13"]
        total_geral_vlrRendIsenNTrib += totais_grupo["vlrRendIsenNTrib"]
        total_geral_vrPrevOficial += totais_grupo["vrPrevOficial"]
        total_geral_vrPrevOficial13 += totais_grupo["vrPrevOficial13"]
        
        # Adicionar grupo
        grupo = schemas.GrupoParcelamento(
            grupo_id=idx + 1,
            tpCR=crirrf.tpCR,
            descricao_cr=f"Código {crirrf.tpCR}" if crirrf.tpCR else None,
            parcelas=parcelas_grupo,
            totais=totais_grupo
        )
        grupos.append(grupo)
    
    # Total geral
    total_geral = {
        "vrCR": total_geral_vrCR,
        "vrCR13": total_geral_vrCR13,
        "vrRendTrib": total_geral_vrRendTrib,
        "vrRendTrib13": total_geral_vrRendTrib13,
        "vrRendMoleGrave": total_geral_vrRendMoleGrave,
        "vrRendMoleGrave13": total_geral_vrRendMoleGrave13,
        "vrRendIsen65": total_geral_vrRendIsen65,
        "vrRendIsen65Dec": total_geral_vrRendIsen65Dec,
        "vrJurosMora": total_geral_vrJurosMora,
        "vrJurosMora13": total_geral_vrJurosMora13,
        "vlrRendIsenNTrib": total_geral_vlrRendIsenNTrib,
        "vrPrevOficial": total_geral_vrPrevOficial,
        "vrPrevOficial13": total_geral_vrPrevOficial13,
        "num_grupos": len(grupos)
    }
    
    return schemas.ParcelamentoIRRFResponse(
        cpfTrab=request.cpfTrab,
        tipo_parcelamento=request.tipo_parcelamento,
        num_parcelas=num_parcelas,
        grupos=grupos,
        total_geral=total_geral
    )


@app.post("/api/parcelamento/calcular-preview")
def calcular_parcelamento_irrf_preview(
    request: schemas.ParcelamentoPreviewRequest,
    current_user: models.User = Depends(get_current_user)
):
    """
    Calcula o parcelamento IRRF com dados do formulário (sem buscar do banco).
    Útil para pré-visualização antes de salvar.
    """
    # Definir número de parcelas
    if request.tipo_parcelamento == "art916":
        num_parcelas = 7
        calc_func = calcular_parcelas_art916
    else:
        num_parcelas = request.num_parcelas or 12
        calc_func = lambda v: calcular_parcelas_judicial(v, num_parcelas)
    
    # Processar cada grupo
    grupos = []
    total_geral_vrCR = 0.0
    total_geral_vrCR13 = 0.0
    total_geral_vrRendTrib = 0.0
    total_geral_vrRendTrib13 = 0.0
    total_geral_vrRendMoleGrave = 0.0
    total_geral_vrRendMoleGrave13 = 0.0
    total_geral_vrRendIsen65 = 0.0
    total_geral_vrRendIsen65Dec = 0.0
    total_geral_vrJurosMora = 0.0
    total_geral_vrJurosMora13 = 0.0
    total_geral_vlrRendIsenNTrib = 0.0
    total_geral_vrPrevOficial = 0.0
    total_geral_vrPrevOficial13 = 0.0
    
    for idx, grupo in enumerate(request.grupos):
        crirrf = grupo.infoCRIRRF
        info_ir = grupo.infoIR
        
        # Calcular parcelas para InfoCRIRRF
        parcelas_vrcr = calc_func(float(crirrf.vrCR or 0))
        parcelas_vrcr13 = calc_func(float(crirrf.vrCR13 or 0))
        
        # Calcular parcelas para InfoIR (se existir)
        if info_ir:
            parcelas_rendtrib = calc_func(float(info_ir.vrRendTrib or 0))
            parcelas_rendtrib13 = calc_func(float(info_ir.vrRendTrib13 or 0))
            parcelas_molegrave = calc_func(float(info_ir.vrRendMoleGrave or 0))
            parcelas_molegrave13 = calc_func(float(info_ir.vrRendMoleGrave13 or 0))
            parcelas_isen65 = calc_func(float(info_ir.vrRendIsen65 or 0))
            parcelas_isen65dec = calc_func(float(info_ir.vrRendIsen65Dec or 0))
            parcelas_jurosmora = calc_func(float(info_ir.vrJurosMora or 0))
            parcelas_jurosmora13 = calc_func(float(info_ir.vrJurosMora13 or 0))
            parcelas_isenntrib = calc_func(float(info_ir.vlrRendIsenNTrib or 0))
            parcelas_prevoficial = calc_func(float(info_ir.vrPrevOficial or 0))
            parcelas_prevoficial13 = calc_func(float(info_ir.vrPrevOficial13 or 0))
        else:
            parcelas_rendtrib = [0.0] * num_parcelas
            parcelas_rendtrib13 = [0.0] * num_parcelas
            parcelas_molegrave = [0.0] * num_parcelas
            parcelas_molegrave13 = [0.0] * num_parcelas
            parcelas_isen65 = [0.0] * num_parcelas
            parcelas_isen65dec = [0.0] * num_parcelas
            parcelas_jurosmora = [0.0] * num_parcelas
            parcelas_jurosmora13 = [0.0] * num_parcelas
            parcelas_isenntrib = [0.0] * num_parcelas
            parcelas_prevoficial = [0.0] * num_parcelas
            parcelas_prevoficial13 = [0.0] * num_parcelas
        
        # Montar lista de parcelas para este grupo
        parcelas_grupo = []
        for i in range(num_parcelas):
            per_apur = incrementar_mes(request.per_apur_pgto, i)
            parcela = schemas.ParcelaItem(
                nro_parcela=i + 1,
                per_apur_pgto=per_apur,
                vrRendTrib=parcelas_rendtrib[i] if i < len(parcelas_rendtrib) else 0.0,
                vrRendTrib13=parcelas_rendtrib13[i] if i < len(parcelas_rendtrib13) else 0.0,
                vrRendMoleGrave=parcelas_molegrave[i] if i < len(parcelas_molegrave) else 0.0,
                vrRendMoleGrave13=parcelas_molegrave13[i] if i < len(parcelas_molegrave13) else 0.0,
                vrRendIsen65=parcelas_isen65[i] if i < len(parcelas_isen65) else 0.0,
                vrRendIsen65Dec=parcelas_isen65dec[i] if i < len(parcelas_isen65dec) else 0.0,
                vrJurosMora=parcelas_jurosmora[i] if i < len(parcelas_jurosmora) else 0.0,
                vrJurosMora13=parcelas_jurosmora13[i] if i < len(parcelas_jurosmora13) else 0.0,
                vlrRendIsenNTrib=parcelas_isenntrib[i] if i < len(parcelas_isenntrib) else 0.0,
                descRendimentoIsenNTrib=info_ir.descRedimentolsenNTrib if info_ir and info_ir.vlrRendIsenNTrib else None,
                vrPrevOficial=parcelas_prevoficial[i] if i < len(parcelas_prevoficial) else 0.0,
                vrPrevOficial13=parcelas_prevoficial13[i] if i < len(parcelas_prevoficial13) else 0.0,
                vrCR=parcelas_vrcr[i] if i < len(parcelas_vrcr) else 0.0,
                vrCR13=parcelas_vrcr13[i] if i < len(parcelas_vrcr13) else 0.0,
                tpCR=crirrf.tpCR
            )
            parcelas_grupo.append(parcela)
        
        # Calcular totais do grupo
        totais_grupo = {
            "vrRendTrib": sum(p.vrRendTrib for p in parcelas_grupo),
            "vrRendTrib13": sum(p.vrRendTrib13 for p in parcelas_grupo),
            "vrRendMoleGrave": sum(p.vrRendMoleGrave for p in parcelas_grupo),
            "vrRendMoleGrave13": sum(p.vrRendMoleGrave13 for p in parcelas_grupo),
            "vrRendIsen65": sum(p.vrRendIsen65 for p in parcelas_grupo),
            "vrRendIsen65Dec": sum(p.vrRendIsen65Dec for p in parcelas_grupo),
            "vrJurosMora": sum(p.vrJurosMora for p in parcelas_grupo),
            "vrJurosMora13": sum(p.vrJurosMora13 for p in parcelas_grupo),
            "vlrRendIsenNTrib": sum(p.vlrRendIsenNTrib for p in parcelas_grupo),
            "vrPrevOficial": sum(p.vrPrevOficial for p in parcelas_grupo),
            "vrPrevOficial13": sum(p.vrPrevOficial13 for p in parcelas_grupo),
            "vrCR": sum(p.vrCR for p in parcelas_grupo),
            "vrCR13": sum(p.vrCR13 for p in parcelas_grupo)
        }
        
        # Acumular totais gerais
        total_geral_vrCR += totais_grupo["vrCR"]
        total_geral_vrCR13 += totais_grupo["vrCR13"]
        total_geral_vrRendTrib += totais_grupo["vrRendTrib"]
        total_geral_vrRendTrib13 += totais_grupo["vrRendTrib13"]
        total_geral_vrRendMoleGrave += totais_grupo["vrRendMoleGrave"]
        total_geral_vrRendMoleGrave13 += totais_grupo["vrRendMoleGrave13"]
        total_geral_vrRendIsen65 += totais_grupo["vrRendIsen65"]
        total_geral_vrRendIsen65Dec += totais_grupo["vrRendIsen65Dec"]
        total_geral_vrJurosMora += totais_grupo["vrJurosMora"]
        total_geral_vrJurosMora13 += totais_grupo["vrJurosMora13"]
        total_geral_vlrRendIsenNTrib += totais_grupo["vlrRendIsenNTrib"]
        total_geral_vrPrevOficial += totais_grupo["vrPrevOficial"]
        total_geral_vrPrevOficial13 += totais_grupo["vrPrevOficial13"]
        
        grupos.append(schemas.GrupoParcelamento(
            grupo_id=idx + 1,
            tpCR=crirrf.tpCR,
            descricao_cr=None,
            parcelas=parcelas_grupo,
            totais=totais_grupo
        ))
    
    # Montar total geral
    total_geral = {
        "vrCR": total_geral_vrCR,
        "vrCR13": total_geral_vrCR13,
        "vrRendTrib": total_geral_vrRendTrib,
        "vrRendTrib13": total_geral_vrRendTrib13,
        "vrRendMoleGrave": total_geral_vrRendMoleGrave,
        "vrRendMoleGrave13": total_geral_vrRendMoleGrave13,
        "vrRendIsen65": total_geral_vrRendIsen65,
        "vrRendIsen65Dec": total_geral_vrRendIsen65Dec,
        "vrJurosMora": total_geral_vrJurosMora,
        "vrJurosMora13": total_geral_vrJurosMora13,
        "vlrRendIsenNTrib": total_geral_vlrRendIsenNTrib,
        "vrPrevOficial": total_geral_vrPrevOficial,
        "vrPrevOficial13": total_geral_vrPrevOficial13,
        "num_grupos": len(grupos)
    }
    
    return {
        "tipo_parcelamento": request.tipo_parcelamento,
        "num_parcelas": num_parcelas,
        "grupos": grupos,
        "total_geral": total_geral
    }


@app.post("/api/parcelamento/salvar")
def salvar_parcelamento_irrf(
    request: schemas.SalvarParcelamentoRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Salva o parcelamento IRRF calculado no banco de dados.
    Tabelas: info_crirfs_p (ParcelamentoCRIRRF) e info_irs_p (ParcelamentoIR)
    """
    # Buscar IdeTrab pelo CPF
    ide_trab = db.query(models.IdeTrab).filter(
        models.IdeTrab.cpfTrab == request.cpfTrab
    ).first()
    
    if not ide_trab:
        raise HTTPException(status_code=404, detail=f"Trabalhador com CPF {request.cpfTrab} não encontrado")
    
    # Primeiro, excluir parcelamentos anteriores deste trabalhador
    db.query(models.ParcelamentoIR).filter(
        models.ParcelamentoIR.ide_trab_id == ide_trab.id
    ).delete()
    
    db.query(models.ParcelamentoCRIRRF).filter(
        models.ParcelamentoCRIRRF.ide_trab_id == ide_trab.id
    ).delete()
    
    # Salvar cada grupo e suas parcelas
    total_parcelas_cr = 0
    total_parcelas_ir = 0
    
    for grupo in request.grupos:
        # Buscar o InfoCRIRRF original pelo tpCR
        info_crirrf_original = db.query(models.InfoCRIRRF).filter(
            models.InfoCRIRRF.ide_trab_id == ide_trab.id,
            models.InfoCRIRRF.tpCR == grupo.tpCR
        ).first()
        
        if not info_crirrf_original:
            logging.warning(f"InfoCRIRRF não encontrado para tpCR={grupo.tpCR}")
            continue
        
        # Buscar InfoIR original
        info_ir_original = db.query(models.InfoIR).filter(
            models.InfoIR.info_crirrf_id == info_crirrf_original.id
        ).first()
        
        for parcela in grupo.parcelas:
            # Salvar ParcelamentoCRIRRF
            parcela_cr = models.ParcelamentoCRIRRF(
                nro_parcela=parcela.nro_parcela,
                per_apur_pgto=parcela.per_apur_pgto,
                tipo_parcelamento=request.tipo_parcelamento,
                tpCR=grupo.tpCR,
                vrCR=parcela.vrCR,
                vrCR13=parcela.vrCR13,
                info_crirrf_id=info_crirrf_original.id,
                ide_trab_id=ide_trab.id
            )
            db.add(parcela_cr)
            total_parcelas_cr += 1
            
            # Salvar ParcelamentoIR
            parcela_ir = models.ParcelamentoIR(
                nro_parcela=parcela.nro_parcela,
                per_apur_pgto=parcela.per_apur_pgto,
                tipo_parcelamento=request.tipo_parcelamento,
                vrRendTrib=parcela.vrRendTrib,
                vrRendTrib13=parcela.vrRendTrib13,
                vrRendMoleGrave=parcela.vrRendMoleGrave,
                vrRendMoleGrave13=parcela.vrRendMoleGrave13,
                vrRendIsen65=parcela.vrRendIsen65,
                vrRendIsen65Dec=parcela.vrRendIsen65Dec,
                vrJurosMora=parcela.vrJurosMora,
                vrJurosMora13=parcela.vrJurosMora13,
                vlrRendIsenNTrib=parcela.vlrRendIsenNTrib,
                descRedimentolsenNTrib=parcela.descRendimentoIsenNTrib,
                vrPrevOficial=parcela.vrPrevOficial,
                vrPrevOficial13=parcela.vrPrevOficial13,
                info_ir_id=info_ir_original.id if info_ir_original else None,
                info_crirrf_id=info_crirrf_original.id,
                ide_trab_id=ide_trab.id
            )
            db.add(parcela_ir)
            total_parcelas_ir += 1
    
    # Atualizar IdeTrab para indicar que tem parcelamento
    ide_trab.has_installment = True
    ide_trab.installment_type = request.tipo_parcelamento
    ide_trab.num_installments = len(request.grupos[0].parcelas) if request.grupos else 0
    
    db.commit()
    
    logging.info(f"Parcelamento salvo para CPF {request.cpfTrab}: {total_parcelas_cr} parcelas CR, {total_parcelas_ir} parcelas IR")
    
    return {
        "success": True,
        "message": f"Parcelamento salvo com sucesso para CPF {request.cpfTrab}",
        "total_grupos": len(request.grupos),
        "total_parcelas_cr": total_parcelas_cr,
        "total_parcelas_ir": total_parcelas_ir
    }


@app.get("/api/parcelamento/{cpf_trab}/detalhes")
def consultar_parcelamento_detalhes(
    cpf_trab: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta as parcelas salvas de um parcelamento IRRF.
    Retorna os dados das tabelas info_crirfs_p e info_irs_p.
    """
    # Buscar IdeTrab pelo CPF
    ide_trab = db.query(models.IdeTrab).filter(
        models.IdeTrab.cpfTrab == cpf_trab
    ).first()
    
    if not ide_trab:
        raise HTTPException(status_code=404, detail=f"Trabalhador com CPF {cpf_trab} não encontrado")
    
    # Buscar parcelas de CRIRRF
    parcelas_cr = db.query(models.ParcelamentoCRIRRF).filter(
        models.ParcelamentoCRIRRF.ide_trab_id == ide_trab.id
    ).order_by(models.ParcelamentoCRIRRF.tpCR, models.ParcelamentoCRIRRF.nro_parcela).all()
    
    if not parcelas_cr:
        return {
            "has_parcelamento": False,
            "cpfTrab": cpf_trab,
            "message": "Nenhum parcelamento encontrado"
        }
    
    # Buscar parcelas de IR
    parcelas_ir = db.query(models.ParcelamentoIR).filter(
        models.ParcelamentoIR.ide_trab_id == ide_trab.id
    ).order_by(models.ParcelamentoIR.info_crirrf_id, models.ParcelamentoIR.nro_parcela).all()
    
    # Organizar por grupos (tpCR)
    grupos = {}
    for p_cr in parcelas_cr:
        tpCR = p_cr.tpCR
        if tpCR not in grupos:
            grupos[tpCR] = {
                "tpCR": tpCR,
                "tipo_parcelamento": p_cr.tipo_parcelamento,
                "parcelas": []
            }
        
        # Buscar parcela IR correspondente
        p_ir = next((ir for ir in parcelas_ir 
                     if ir.info_crirrf_id == p_cr.info_crirrf_id 
                     and ir.nro_parcela == p_cr.nro_parcela), None)
        
        parcela_data = {
            "nro_parcela": p_cr.nro_parcela,
            "per_apur_pgto": p_cr.per_apur_pgto,
            "vrCR": float(p_cr.vrCR or 0),
            "vrCR13": float(p_cr.vrCR13 or 0),
            "tpCR": p_cr.tpCR
        }
        
        if p_ir:
            parcela_data.update({
                "vrRendTrib": float(p_ir.vrRendTrib or 0),
                "vrRendTrib13": float(p_ir.vrRendTrib13 or 0),
                "vrRendMoleGrave": float(p_ir.vrRendMoleGrave or 0),
                "vrRendMoleGrave13": float(p_ir.vrRendMoleGrave13 or 0),
                "vrRendIsen65": float(p_ir.vrRendIsen65 or 0),
                "vrRendIsen65Dec": float(p_ir.vrRendIsen65Dec or 0),
                "vrJurosMora": float(p_ir.vrJurosMora or 0),
                "vrJurosMora13": float(p_ir.vrJurosMora13 or 0),
                "vlrRendIsenNTrib": float(p_ir.vlrRendIsenNTrib or 0),
                "descRendimentoIsenNTrib": p_ir.descRedimentolsenNTrib,
                "vrPrevOficial": float(p_ir.vrPrevOficial or 0),
                "vrPrevOficial13": float(p_ir.vrPrevOficial13 or 0)
            })
        
        grupos[tpCR]["parcelas"].append(parcela_data)
    
    return {
        "has_parcelamento": True,
        "cpfTrab": cpf_trab,
        "tipo_parcelamento": parcelas_cr[0].tipo_parcelamento if parcelas_cr else None,
        "num_parcelas": len(grupos[list(grupos.keys())[0]]["parcelas"]) if grupos else 0,
        "grupos": list(grupos.values())
    }
def consultar_parcelamento_irrf(
    cpf_trab: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Consulta se existe parcelamento IRRF para um trabalhador.
    Retorna as configurações de parcelamento se existirem.
    """
    # Buscar IdeTrab pelo CPF
    ide_trab = db.query(models.IdeTrab).filter(
        models.IdeTrab.cpfTrab == cpf_trab
    ).first()
    
    if not ide_trab:
        raise HTTPException(status_code=404, detail=f"Trabalhador com CPF {cpf_trab} não encontrado")
    
    # Verificar se tem parcelamento configurado
    if ide_trab.has_installment:
        return {
            "has_parcelamento": True,
            "tipo_parcelamento": ide_trab.installment_type,
            "num_parcelas": ide_trab.num_installments,
            "cpfTrab": cpf_trab
        }
    
    return {
        "has_parcelamento": False,
        "cpfTrab": cpf_trab
    }


@app.delete("/api/parcelamento/{cpf_trab}")
def excluir_parcelamento_irrf(
    cpf_trab: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Remove a configuração de parcelamento IRRF de um trabalhador.
    """
    # Buscar IdeTrab pelo CPF
    ide_trab = db.query(models.IdeTrab).filter(
        models.IdeTrab.cpfTrab == cpf_trab
    ).first()
    
    if not ide_trab:
        raise HTTPException(status_code=404, detail=f"Trabalhador com CPF {cpf_trab} não encontrado")
    
    # Remover configuração de parcelamento
    ide_trab.has_installment = False
    ide_trab.installment_type = None
    ide_trab.num_installments = None
    
    db.commit()
    
    return {"message": f"Parcelamento removido para CPF {cpf_trab}", "success": True}


# ============================================================================
# INICIALIZAÇÃO DO SERVIDOR
# ============================================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
