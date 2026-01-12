import logging
from datetime import date, datetime, timedelta
from typing import Optional, List
from decimal import Decimal, InvalidOperation
import traceback
import os

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Configure root logger once
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

from fastapi import Depends, FastAPI, HTTPException, status, Form, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session, joinedload, subqueryload
from jose import JWTError, jwt
from passlib.context import CryptContext

try:
    from . import models
    from . import schemas
    from . import calculation_logic
    from .database import SessionLocal, engine, Base
except ImportError:
    import models
    import schemas
    import calculation_logic
    from database import SessionLocal, engine, Base

# --- Initial Setup ---
# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Global exception handler for debugging
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.error(f"Unhandled exception: {exc}")
    logging.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "type": type(exc).__name__}
    )

# --- Database Session Dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Security and Authentication ---

# CORS middleware
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Password Hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT Settings
SECRET_KEY = "a_very_secret_key_that_should_be_in_env_var"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440 # 24 hours for debugging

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
    return db.query(models.User).filter(models.User.username == username).first()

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
        excluded_fields = {'id', 'created_at', 'updated_at'}
    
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

# --- Authentication Endpoints ---

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user(db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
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
    if not verify_password(password_data.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Senha atual incorreta")
    if password_data.old_password == password_data.new_password:
        raise HTTPException(status_code=400, detail="Nova senha não pode ser igual à antiga")
    current_user.hashed_password = get_password_hash(password_data.new_password)
    current_user.force_password_change = False
    db.commit()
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

@app.post("/evtcontproc/", response_model=schemas.IdeTrab)
def create_evtcontproc(data: schemas.S2501Create, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))):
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
        if not db_empregador:
            db_empregador = models.IdeEmpregador(**data.ideEmpregador.dict())
            db.add(db_empregador)
        else:
            empregador_data = data.ideEmpregador.dict()
            for key, value in empregador_data.items():
                setattr(db_empregador, key, value)
        
        db.flush()

        # Criar trabalhador se for novo
        if not db_ide_trab:
            db_ide_trab = models.IdeTrab(cpfTrab=cleaned_cpf)
            db.add(db_ide_trab)
        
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
            for contrib_data in calc_data.infoCRContrib:
                if contrib_data.tpCR:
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
        
        if data.infoCRIRRF and data.infoCRIRRF.tpCR:
            # Main InfoCRIRRF object
            db_info_crirrf = models.InfoCRIRRF(
                tpCR=int(data.infoCRIRRF.tpCR),
                vrCR=clean_currency(data.infoCRIRRF.vrCR),
                vrCR13=clean_currency(data.infoCRIRRF.vrCR13)
            )

            # Nested InfoIR
            if data.infoCRIRRF.infoIR:
                info_ir_data = data.infoCRIRRF.infoIR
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
            if data.infoCRIRRF.infoRRA:
                info_rra_data = data.infoCRIRRF.infoRRA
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
            if data.infoCRIRRF.dedDepen and data.infoCRIRRF.dedDepen.cpfDep:
                ded_depen_data = data.infoCRIRRF.dedDepen
                db_info_crirrf.dedDepen = models.DedDepen(
                    tpRend=int(ded_depen_data.tpRend),
                    cpfDep=ded_depen_data.cpfDep,
                    vlrDeducao=clean_currency(ded_depen_data.vlrDeducao)
                )
            
            # Nested PenAlim
            if data.infoCRIRRF.penAlim and data.infoCRIRRF.penAlim.cpfDep:
                pen_alim_data = data.infoCRIRRF.penAlim
                db_info_crirrf.penAlim = models.PenAlim(
                    tpRend=int(pen_alim_data.tpRend),
                    cpfDep=pen_alim_data.cpfDep,
                    vlrPensao=clean_currency(pen_alim_data.vlrPensao)
                )

            # Nested InfoProcRet
            if data.infoCRIRRF.infoProcRet and data.infoCRIRRF.infoProcRet.nrProcRet:
                proc_ret_data = data.infoCRIRRF.infoProcRet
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
                if data.infoCRIRRF.dedDepen and data.infoCRIRRF.dedDepen.cpfDep:
                    new_deductions.append({
                        'tipo': 'Dedução Dependente',
                        'cpfDep': data.infoCRIRRF.dedDepen.cpfDep,
                        'valor': str(data.infoCRIRRF.dedDepen.vlrDeducao) if data.infoCRIRRF.dedDepen.vlrDeducao else '0'
                    })
                if data.infoCRIRRF.penAlim and data.infoCRIRRF.penAlim.cpfDep:
                    new_deductions.append({
                        'tipo': 'Pensão Alimentícia',
                        'cpfDep': data.infoCRIRRF.penAlim.cpfDep,
                        'valor': str(data.infoCRIRRF.penAlim.vlrPensao) if data.infoCRIRRF.penAlim.vlrPensao else '0'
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
    Returns the calculated data for preview.
    """
    try:
        import calculation_logic
        # Ensure the form data is passed correctly to the logic function
        results = calculation_logic.calculate_preview(data=request_data.form_data, params=request_data.calc_params, db=db)
        return results
    except Exception as e:
        logging.error(f"Error during preview calculation for CPF {cpf}: {e}", exc_info=True)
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
        from . import calculation_logic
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
            )
            .first()
        )
        
        if not ide_trab:
            logging.warning(f"Deletion requested for CPF {cpf}, but no worker was found. No action taken.")
            return {"message": f"Nenhum trabalhador encontrado com o CPF {cpf}. Nada foi excluído."}

        logging.info(f"Found worker with CPF {cpf}. Deleting worker and all associated data.")
        
        evt_cont_proc = ide_trab.evtContProc
        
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

        db.commit()
        
        # Log de auditoria
        log_entry = models.UserLog(
            username=current_user.username,
            action="delete",
            description=f"Todos os dados excluídos para CPF: {cpf}"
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

@app.get("/repos-webservice/", response_model=List[schemas.ReposWebService])
def list_repos_webservice(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    repos = db.query(models.ReposWebService).offset(skip).limit(limit).all()
    return repos

@app.get("/repos-webservice/{cpf}", response_model=List[schemas.ReposWebService])
def get_repos_by_cpf(cpf: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    repos = db.query(models.ReposWebService).filter(models.ReposWebService.cpfTrab == cpf).all()
    return repos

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


# =============================================================================
# ROTAS EMPRESA (Company) - FASE 3
# =============================================================================

@app.post("/api/companies", response_model=schemas.Company)
async def create_company(
    company_data: schemas.CompanyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.operador]))
):
    """Criar nova empresa - auto-preenche dados do SERPRO se razao_social vazio"""
    # Verificar se CNPJ já existe
    cnpj_limpo = ''.join(filter(str.isdigit, company_data.cnpj))
    existing = db.query(models.Company).filter(models.Company.cnpj == cnpj_limpo).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Empresa com CNPJ {cnpj_limpo} já cadastrada")
    
    # Se razao_social vazio ou genérico, buscar no SERPRO
    data_dict = company_data.model_dump()
    data_dict['cnpj'] = cnpj_limpo
    
    if not data_dict.get('razao_social') or data_dict['razao_social'] in ['', 'Não informado', 'N/A']:
        try:
            from services.serpro_service import SerpoCNPJService, SerproCacheService
            cache_service = SerproCacheService()
            resultado = await cache_service.get_cached_cnpj(cnpj_limpo)
            
            if not resultado:
                cnpj_service = SerpoCNPJService()
                resultado = await cnpj_service.query_basica(cnpj_limpo)
                if resultado:
                    await cache_service.save_cnpj_cache(cnpj_limpo, resultado)
            
            if resultado:
                data_dict['razao_social'] = resultado.get('razaoSocial') or resultado.get('razao_social') or 'Não informado'
                if not data_dict.get('nome_fantasia'):
                    data_dict['nome_fantasia'] = resultado.get('nomeFantasia') or resultado.get('nome_fantasia')
                data_dict['serpro_data'] = True
        except Exception as e:
            logging.warning(f"Não foi possível consultar SERPRO para preencher razao_social: {e}")
            # Se ainda não tem razao_social, usar nome_fantasia ou default
            if not data_dict.get('razao_social') or data_dict['razao_social'] in ['', 'Não informado', 'N/A']:
                data_dict['razao_social'] = data_dict.get('nome_fantasia') or f"Empresa CNPJ {cnpj_limpo}"
    
    db_company = models.Company(**data_dict)
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    
    # Log da operação
    log_entry = models.UserLog(
        username=current_user.username,
        action="create_company",
        description=f"Empresa criada: {company_data.razao_social} (CNPJ: {company_data.cnpj})"
    )
    db.add(log_entry)
    db.commit()
    
    return db_company


@app.get("/api/companies", response_model=schemas.CompanyList)
async def list_companies(
    page: int = 1,
    per_page: int = 20,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """Listar empresas com paginação e busca"""
    try:
        query = db.query(models.Company)
        
        if search:
            search_filter = f"%{search}%"
            query = query.filter(
                (models.Company.cnpj.like(search_filter)) |
                (models.Company.razao_social.ilike(search_filter)) |
                (models.Company.nome_fantasia.ilike(search_filter))
            )
        
        total = query.count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()
        
        return schemas.CompanyList(items=items, total=total, page=page, per_page=per_page)
    except Exception as e:
        logging.exception(f"Error in list_companies: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/companies/{company_id}", response_model=schemas.Company)
async def get_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """Buscar empresa por ID"""
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    return company


@app.get("/api/companies/cnpj/{cnpj}", response_model=schemas.Company)
async def get_company_by_cnpj(
    cnpj: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """Buscar empresa por CNPJ"""
    company = db.query(models.Company).filter(models.Company.cnpj == cnpj).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    return company


@app.put("/api/companies/{company_id}", response_model=schemas.Company)
async def update_company(
    company_id: int,
    company_data: schemas.CompanyUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.operador]))
):
    """Atualizar empresa"""
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    update_data = company_data.model_dump(exclude_unset=True)
    changes = get_changes_description(company, update_data)
    
    for key, value in update_data.items():
        setattr(company, key, value)
    
    db.commit()
    db.refresh(company)
    
    # Log da operação
    log_entry = models.UserLog(
        username=current_user.username,
        action="update_company",
        description=f"Empresa atualizada (ID: {company_id}): {changes}"
    )
    db.add(log_entry)
    db.commit()
    
    return company


@app.delete("/api/companies/{company_id}")
async def delete_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    """Deletar empresa (apenas admin)"""
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    # Verificar se tem funcionários vinculados
    employee_count = db.query(models.Employee).filter(models.Employee.company_id == company_id).count()
    if employee_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Não é possível excluir empresa com {employee_count} funcionários vinculados"
        )
    
    razao_social = company.razao_social
    cnpj = company.cnpj
    db.delete(company)
    db.commit()
    
    # Log da operação
    log_entry = models.UserLog(
        username=current_user.username,
        action="delete_company",
        description=f"Empresa excluída: {razao_social} (CNPJ: {cnpj})"
    )
    db.add(log_entry)
    db.commit()
    
    return {"message": "Empresa excluída com sucesso"}


# =============================================================================
# ROTAS FUNCIONÁRIO (Employee) - FASE 3
# =============================================================================

@app.post("/api/employees", response_model=schemas.Employee)
def create_employee(
    employee_data: schemas.EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.operador]))
):
    """Criar novo funcionário"""
    from datetime import datetime
    
    # Verificar se empresa existe
    company = db.query(models.Company).filter(models.Company.id == employee_data.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    # Verificar se CPF já existe na mesma empresa
    existing = db.query(models.Employee).filter(
        models.Employee.cpf == employee_data.cpf,
        models.Employee.company_id == employee_data.company_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=400, 
            detail=f"Funcionário com CPF {employee_data.cpf} já cadastrado nesta empresa"
        )
    
    # Converter dados e tratar datas
    data_dict = employee_data.model_dump()
    
    # Converter strings de data para objetos date
    for date_field in ['data_nascimento', 'data_admissao', 'data_desligamento']:
        if data_dict.get(date_field):
            try:
                data_dict[date_field] = datetime.strptime(data_dict[date_field], '%Y-%m-%d').date()
            except (ValueError, TypeError):
                data_dict[date_field] = None
    
    db_employee = models.Employee(**data_dict)
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    
    # Log da operação
    log_entry = models.UserLog(
        username=current_user.username,
        action="create_employee",
        description=f"Funcionário criado: {employee_data.nome} (CPF: {employee_data.cpf}) na empresa {company.razao_social}"
    )
    db.add(log_entry)
    db.commit()
    
    return db_employee


@app.get("/api/employees", response_model=schemas.EmployeeList)
def list_employees(
    page: int = 1,
    per_page: int = 20,
    search: Optional[str] = None,
    company_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """Listar funcionários com paginação e filtros"""
    query = db.query(models.Employee)
    
    if company_id:
        query = query.filter(models.Employee.company_id == company_id)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (models.Employee.cpf.like(search_filter)) |
            (models.Employee.nome.ilike(search_filter)) |
            (models.Employee.matricula.ilike(search_filter))
        )
    
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    
    return schemas.EmployeeList(items=items, total=total, page=page, per_page=per_page)


@app.get("/api/employees/{employee_id}", response_model=schemas.EmployeeWithCompany)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """Buscar funcionário por ID com dados da empresa"""
    employee = db.query(models.Employee).options(
        joinedload(models.Employee.company)
    ).filter(models.Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Funcionário não encontrado")
    return employee


@app.get("/api/employees/cpf/{cpf}", response_model=List[schemas.EmployeeWithCompany])
def get_employees_by_cpf(
    cpf: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """Buscar funcionários por CPF (pode estar em múltiplas empresas)"""
    employees = db.query(models.Employee).options(
        joinedload(models.Employee.company)
    ).filter(models.Employee.cpf == cpf).all()
    return employees


@app.put("/api/employees/{employee_id}", response_model=schemas.Employee)
def update_employee(
    employee_id: int,
    employee_data: schemas.EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.operador]))
):
    """Atualizar funcionário"""
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Funcionário não encontrado")
    
    update_data = employee_data.model_dump(exclude_unset=True)
    
    # Se mudar empresa, validar
    if 'company_id' in update_data:
        company = db.query(models.Company).filter(models.Company.id == update_data['company_id']).first()
        if not company:
            raise HTTPException(status_code=404, detail="Nova empresa não encontrada")
    
    changes = get_changes_description(employee, update_data)
    
    for key, value in update_data.items():
        setattr(employee, key, value)
    
    db.commit()
    db.refresh(employee)
    
    # Log da operação
    log_entry = models.UserLog(
        username=current_user.username,
        action="update_employee",
        description=f"Funcionário atualizado (ID: {employee_id}): {changes}"
    )
    db.add(log_entry)
    db.commit()
    
    return employee


@app.delete("/api/employees/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.operador]))
):
    """Deletar funcionário"""
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Funcionário não encontrado")
    
    nome = employee.nome
    cpf = employee.cpf
    db.delete(employee)
    db.commit()
    
    # Log da operação
    log_entry = models.UserLog(
        username=current_user.username,
        action="delete_employee",
        description=f"Funcionário excluído: {nome} (CPF: {cpf})"
    )
    db.add(log_entry)
    db.commit()
    
    return {"message": "Funcionário excluído com sucesso"}


# =============================================================================
# ROTAS SERPRO - FASE 3
# =============================================================================

@app.get("/api/serpro/cnpj/{cnpj}", response_model=schemas.SerproCNPJResponse)
async def consulta_serpro_cnpj(
    cnpj: str,
    force_refresh: bool = False,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.operador]))
):
    """
    Consulta CNPJ no SERPRO.
    - Primeiro verifica cache MongoDB (90 dias)
    - Se não encontrar ou force_refresh, consulta API SERPRO
    """
    try:
        from services.serpro_service import SerpoCNPJService, SerproCacheService
        
        # Limpar CNPJ (remover formatação)
        cnpj_limpo = ''.join(filter(str.isdigit, cnpj))
        if len(cnpj_limpo) != 14:
            raise HTTPException(status_code=400, detail="CNPJ deve ter 14 dígitos")
        
        cache_service = SerproCacheService()
        
        # Verificar cache primeiro (a menos que force_refresh)
        if not force_refresh:
            cached = await cache_service.get_cached_cnpj(cnpj_limpo)
            if cached:
                return schemas.SerproCNPJResponse(
                    cnpj=cnpj_limpo,
                    razao_social=cached.get('razao_social'),
                    nome_fantasia=cached.get('nome_fantasia'),
                    situacao_cadastral=cached.get('situacao_cadastral'),
                    data_situacao=cached.get('data_situacao'),
                    natureza_juridica=cached.get('natureza_juridica'),
                    cnae_principal=cached.get('cnae_principal'),
                    endereco=cached.get('endereco'),
                    raw_data=cached,
                    from_cache=True
                )
        
        # Consultar SERPRO
        cnpj_service = SerpoCNPJService()
        resultado = await cnpj_service.query_basica(cnpj_limpo)
        
        if resultado:
            # Salvar no cache
            await cache_service.save_cnpj_cache(cnpj_limpo, resultado)
            
            # Log da operação
            log_entry = models.UserLog(
                username=current_user.username,
                action="serpro_cnpj",
                description=f"Consulta SERPRO CNPJ: {cnpj_limpo}"
            )
            db.add(log_entry)
            db.commit()
            
            return schemas.SerproCNPJResponse(
                cnpj=cnpj_limpo,
                razao_social=resultado.get('nomeEmpresarial') or resultado.get('razaoSocial') or resultado.get('razao_social'),
                nome_fantasia=resultado.get('nomeFantasia') or resultado.get('nome_fantasia'),
                situacao_cadastral=resultado.get('situacaoCadastral', {}).get('codigo') if isinstance(resultado.get('situacaoCadastral'), dict) else resultado.get('situacao_cadastral'),
                natureza_juridica=resultado.get('naturezaJuridica', {}).get('codigo') if isinstance(resultado.get('naturezaJuridica'), dict) else resultado.get('natureza_juridica'),
                cnae_principal=resultado.get('cnaePrincipal', {}).get('codigo') if isinstance(resultado.get('cnaePrincipal'), dict) else resultado.get('cnae_principal'),
                endereco=resultado.get('endereco'),
                raw_data=resultado,
                from_cache=False
            )
        else:
            raise HTTPException(status_code=404, detail="CNPJ não encontrado no SERPRO")
            
    except ImportError:
        raise HTTPException(status_code=503, detail="Serviço SERPRO não configurado")
    except HTTPException:
        raise
    except Exception as e:
        logging.exception(f"Erro na consulta SERPRO CNPJ: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na consulta SERPRO: {str(e)}")


@app.get("/api/serpro/cpf/{cpf}", response_model=schemas.SerpoCPFResponse)
async def consulta_serpro_cpf(
    cpf: str,
    force_refresh: bool = False,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.operador]))
):
    """
    Consulta CPF no SERPRO.
    - Primeiro verifica cache MongoDB (90 dias)
    - Se não encontrar ou force_refresh, consulta API SERPRO
    """
    try:
        from services.serpro_service import SerpoCPFService, SerproCacheService
        
        # Limpar CPF (remover formatação)
        cpf_limpo = ''.join(filter(str.isdigit, cpf))
        if len(cpf_limpo) != 11:
            raise HTTPException(status_code=400, detail="CPF deve ter 11 dígitos")
        
        cache_service = SerproCacheService()
        
        # Verificar cache primeiro (a menos que force_refresh)
        if not force_refresh:
            cached = await cache_service.get_cached_cpf(cpf_limpo)
            if cached:
                return schemas.SerpoCPFResponse(
                    cpf=cpf_limpo,
                    nome=cached.get('nome'),
                    situacao_cadastral=cached.get('situacao_cadastral'),
                    data_nascimento=cached.get('data_nascimento'),
                    raw_data=cached,
                    from_cache=True
                )
        
        # Consultar SERPRO
        cpf_env = os.getenv('SERPRO_CPF_ENVIRONMENT', 'production')
        cpf_service = SerpoCPFService(environment=cpf_env)
        resultado = await cpf_service.query(cpf_limpo)
        
        if resultado:
            # Salvar no cache
            await cache_service.save_cpf_cache(cpf_limpo, resultado)
            
            # Log da operação
            log_entry = models.UserLog(
                username=current_user.username,
                action="serpro_cpf",
                description=f"Consulta SERPRO CPF: {cpf_limpo[:3]}***{cpf_limpo[-2:]}"
            )
            db.add(log_entry)
            db.commit()
            
            return schemas.SerpoCPFResponse(
                cpf=cpf_limpo,
                nome=resultado.get('nome'),
                situacao_cadastral=resultado.get('situacao', {}).get('codigo') if isinstance(resultado.get('situacao'), dict) else resultado.get('situacao_cadastral'),
                data_nascimento=resultado.get('nascimento') or resultado.get('data_nascimento'),
                raw_data=resultado,
                from_cache=False
            )
        else:
            raise HTTPException(status_code=404, detail="CPF não encontrado no SERPRO")
            
    except ImportError:
        raise HTTPException(status_code=503, detail="Serviço SERPRO não configurado")
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        logging.exception(f"Erro na consulta SERPRO CPF: {e}")
        # Se a mensagem indica CPF não encontrado, retornar 404 ao invés de 500
        if "não encontrado" in error_msg.lower() or "not found" in error_msg.lower():
            raise HTTPException(status_code=404, detail="CPF não encontrado no SERPRO")
        elif "inválido" in error_msg.lower() or "invalid" in error_msg.lower():
            raise HTTPException(status_code=400, detail="CPF inválido")
        raise HTTPException(status_code=500, detail=f"Erro na consulta SERPRO: {error_msg}")


@app.post("/api/companies/from-serpro/{cnpj}", response_model=schemas.Company)
async def create_company_from_serpro(
    cnpj: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.operador]))
):
    """
    Cria empresa a partir de dados do SERPRO.
    Consulta CNPJ e popula automaticamente os campos.
    """
    try:
        from services.serpro_service import SerpoCNPJService, SerproCacheService
        
        # Limpar CNPJ
        cnpj_limpo = ''.join(filter(str.isdigit, cnpj))
        if len(cnpj_limpo) != 14:
            raise HTTPException(status_code=400, detail="CNPJ deve ter 14 dígitos")
        
        # Verificar se já existe
        existing = db.query(models.Company).filter(models.Company.cnpj == cnpj_limpo).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"Empresa com CNPJ {cnpj_limpo} já cadastrada")
        
        # Consultar SERPRO (ou cache)
        cache_service = SerproCacheService()
        resultado = await cache_service.get_cached_cnpj(cnpj_limpo)
        
        if not resultado:
            cnpj_service = SerpoCNPJService()
            resultado = await cnpj_service.query_basica(cnpj_limpo)
            if resultado:
                await cache_service.save_cnpj_cache(cnpj_limpo, resultado)
        
        if not resultado:
            raise HTTPException(status_code=404, detail="CNPJ não encontrado no SERPRO")
        
        # Extrair campos do resultado SERPRO
        endereco = resultado.get('endereco', {})
        nat_jur = resultado.get('naturezaJuridica', {})
        cnae = resultado.get('cnaePrincipal', {})
        
        # Criar empresa
        company = models.Company(
            cnpj=cnpj_limpo,
            razao_social=resultado.get('razaoSocial') or resultado.get('razao_social', 'Não informado'),
            nome_fantasia=resultado.get('nomeFantasia') or resultado.get('nome_fantasia'),
            cod_cnae=cnae.get('codigo') if isinstance(cnae, dict) else cnae,
            nat_jur=nat_jur.get('codigo') if isinstance(nat_jur, dict) else nat_jur,
            logradouro=endereco.get('logradouro') if isinstance(endereco, dict) else None,
            numero=endereco.get('numero') if isinstance(endereco, dict) else None,
            complemento=endereco.get('complemento') if isinstance(endereco, dict) else None,
            bairro=endereco.get('bairro') if isinstance(endereco, dict) else None,
            municipio=endereco.get('municipio', {}).get('descricao') if isinstance(endereco, dict) else None,
            uf=endereco.get('uf') if isinstance(endereco, dict) else None,
            cep=endereco.get('cep') if isinstance(endereco, dict) else None,
            serpro_data=True
        )
        
        db.add(company)
        db.commit()
        db.refresh(company)
        
        # Log da operação
        log_entry = models.UserLog(
            username=current_user.username,
            action="create_company_serpro",
            description=f"Empresa criada via SERPRO: {company.razao_social} (CNPJ: {cnpj_limpo})"
        )
        db.add(log_entry)
        db.commit()
        
        return company
        
    except ImportError:
        raise HTTPException(status_code=503, detail="Serviço SERPRO não configurado")
    except HTTPException:
        raise
    except Exception as e:
        logging.exception(f"Erro ao criar empresa via SERPRO: {e}")
        raise HTTPException(status_code=500, detail=f"Erro: {str(e)}")


# ============================================================================
# ROTAS DE INTEGRAÇÃO S-2500 → S-2501
# ============================================================================

@app.get("/api/s2500/drafts")
async def list_s2500_drafts(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista rascunhos do S-2500 salvos no MongoDB
    """
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        import os
        
        mongo_url = os.environ.get('MONGODB_URL', 'mongodb://localhost:27017')
        mongo_client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=3000)
        mongo_db = mongo_client["s2501_db"]
        collection = mongo_db["s2500_drafts"]
        
        drafts = []
        cursor = collection.find({"status": {"$in": ["draft", "completed"]}}).sort("createdAt", -1).limit(50)
        
        async for doc in cursor:
            drafts.append({
                "id": str(doc["_id"]),
                "nrProcTrab": doc.get("formData", {}).get("infoProcesso", {}).get("nrProcTrab", ""),
                "cpfTrab": doc.get("formData", {}).get("ideTrab", {}).get("cpfTrab", ""),
                "nmTrab": doc.get("formData", {}).get("ideTrab", {}).get("nmTrab", ""),
                "nrInsc": doc.get("formData", {}).get("ideEmpregador", {}).get("nrInsc", ""),
                "status": doc.get("status", "draft"),
                "createdAt": doc.get("createdAt", ""),
                "periodos": len(doc.get("formData", {}).get("infoBaseTrib", {}).get("periodos", [])),
            })
        
        return {"drafts": drafts, "total": len(drafts)}
        
    except Exception as e:
        logging.warning(f"MongoDB não disponível ou erro: {e}")
        # Fallback: buscar de SQLite IdeTrab existentes
        ide_trabs = db.query(models.IdeTrab).join(models.EvtContProc).order_by(models.IdeTrab.id.desc()).limit(50).all()
        
        drafts = []
        for ide_trab in ide_trabs:
            if ide_trab.evtContProc:
                drafts.append({
                    "id": str(ide_trab.id),
                    "nrProcTrab": ide_trab.evtContProc.nrProcTrab or "",
                    "cpfTrab": ide_trab.cpfTrab or "",
                    "nmTrab": "",
                    "nrInsc": ide_trab.evtContProc.ideEmpregador.nrinsc if ide_trab.evtContProc.ideEmpregador else "",
                    "status": "sqlite",
                    "createdAt": "",
                    "periodos": 0,
                })
        
        return {"drafts": drafts, "total": len(drafts), "source": "sqlite"}


@app.post("/api/s2500/draft")
async def save_s2500_draft(
    draft_data: dict,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Salva rascunho do S-2500 no MongoDB
    """
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        from bson import ObjectId
        import os
        
        mongo_url = os.environ.get('MONGODB_URL', 'mongodb://localhost:27017')
        mongo_client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=3000)
        mongo_db = mongo_client["s2501_db"]
        collection = mongo_db["s2500_drafts"]
        
        draft_data["username"] = current_user.username
        draft_data["createdAt"] = datetime.utcnow().isoformat()
        
        result = await collection.insert_one(draft_data)
        
        # Log
        log_entry = models.UserLog(
            username=current_user.username,
            action="save_s2500_draft",
            description=f"Rascunho S-2500 salvo: {str(result.inserted_id)}"
        )
        db.add(log_entry)
        db.commit()
        
        return {"success": True, "id": str(result.inserted_id)}
        
    except Exception as e:
        logging.exception(f"Erro ao salvar rascunho S-2500: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao salvar: {str(e)}")


@app.get("/api/s2500/draft/{draft_id}")
async def get_s2500_draft(
    draft_id: str,
    current_user: models.User = Depends(get_current_user)
):
    """
    Obtém um rascunho específico do S-2500
    """
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        from bson import ObjectId
        import os
        
        mongo_url = os.environ.get('MONGODB_URL', 'mongodb://localhost:27017')
        mongo_client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=3000)
        mongo_db = mongo_client["s2501_db"]
        collection = mongo_db["s2500_drafts"]
        
        doc = await collection.find_one({"_id": ObjectId(draft_id)})
        
        if not doc:
            raise HTTPException(status_code=404, detail="Rascunho não encontrado")
        
        return {
            "id": str(doc["_id"]),
            "formData": doc.get("formData", {}),
            "xmlContent": doc.get("xmlContent", ""),
            "status": doc.get("status", "draft"),
            "createdAt": doc.get("createdAt", ""),
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.exception(f"Erro ao buscar rascunho S-2500: {e}")
        raise HTTPException(status_code=500, detail=f"Erro: {str(e)}")


@app.post("/api/s2500-to-s2501/{draft_id}")
async def convert_s2500_to_s2501(
    draft_id: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Converte dados do S-2500 para formato S-2501
    Retorna dados prontos para preencher o formulário S-2501
    """
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        from bson import ObjectId
        import os
        
        mongo_url = os.environ.get('MONGODB_URL', 'mongodb://localhost:27017')
        mongo_client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=3000)
        mongo_db = mongo_client["s2501_db"]
        collection = mongo_db["s2500_drafts"]
        
        doc = await collection.find_one({"_id": ObjectId(draft_id)})
        
        if not doc:
            raise HTTPException(status_code=404, detail="Rascunho S-2500 não encontrado")
        
        form_data = doc.get("formData", {})
        
        # Mapear dados S-2500 para S-2501
        s2501_data = {
            "ideEmpregador": {
                "tplnsc": form_data.get("ideEmpregador", {}).get("tpInsc", "1"),
                "nrinsc": form_data.get("ideEmpregador", {}).get("nrInsc", "").replace(".", "").replace("/", "").replace("-", ""),
            },
            "evtContProc": {
                "tpProc": "1" if form_data.get("infoProcesso", {}).get("origem") == "1" else "2",
                "nrProcTrab": form_data.get("infoProcesso", {}).get("nrProcTrab", "").replace(".", "").replace("-", ""),
            },
            "ideTrab": {
                "cpfTrab": form_data.get("ideTrab", {}).get("cpfTrab", "").replace(".", "").replace("-", ""),
            },
            "calculoTributos": [],
        }
        
        # Converter períodos de base de cálculo
        periodos = form_data.get("infoBaseTrib", {}).get("periodos", [])
        for periodo in periodos:
            per_ref = periodo.get("perRef", "")
            # Converter AAAA-MM para MM/AAAA
            if "-" in per_ref:
                parts = per_ref.split("-")
                per_ref = f"{parts[1]}/{parts[0]}"
            
            calc_tributo = {
                "perRef": per_ref,
                "vrBcCpMensal": float(periodo.get("vrBcCpMensal", 0) or 0),
                "vrBcCp13": float(periodo.get("vrBcCp13", 0) or 0),
                "infoCRContrib": []
            }
            s2501_data["calculoTributos"].append(calc_tributo)
        
        # Buscar dados complementares da empresa
        nrinsc = s2501_data["ideEmpregador"]["nrinsc"]
        if nrinsc:
            company = db.query(models.Company).filter(models.Company.cnpj == nrinsc).first()
            if company:
                s2501_data["ideEmpregador"]["codCNAE"] = company.cod_cnae or ""
                s2501_data["ideEmpregador"]["natJur"] = company.nat_jur or ""
        
        # Log
        log_entry = models.UserLog(
            username=current_user.username,
            action="convert_s2500_to_s2501",
            description=f"Conversão S-2500 → S-2501: processo {s2501_data['evtContProc']['nrProcTrab']}"
        )
        db.add(log_entry)
        db.commit()
        
        return {
            "success": True,
            "s2501Data": s2501_data,
            "message": f"Dados convertidos: {len(s2501_data['calculoTributos'])} período(s)"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.exception(f"Erro ao converter S-2500 para S-2501: {e}")
        raise HTTPException(status_code=500, detail=f"Erro: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8005)