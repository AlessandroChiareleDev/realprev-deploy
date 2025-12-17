import logging
from datetime import date, datetime, timedelta
from typing import Optional, List
from decimal import Decimal, InvalidOperation

# Configure root logger once
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

from fastapi import Depends, FastAPI, HTTPException, status, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session, joinedload, subqueryload
from jose import JWTError, jwt
from passlib.context import CryptContext

from . import models, schemas, calculation_logic
from .database import SessionLocal, engine, Base

# --- Initial Setup ---
# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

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
    
    log_entry = models.UserLog(username=user.username, action="login")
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

@app.put("/users/me/password")
async def change_password(
    password_data: schemas.PasswordChange,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    current_user.hashed_password = get_password_hash(password_data.new_password)
    current_user.force_password_change = False
    db.commit()
    return {"message": "Password changed successfully"}

@app.get("/users/me/", response_model=schemas.User)
async def read_users_me(current_user: models.User = Depends(check_password_change_required)):
    return current_user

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

@app.get("/workers/", response_model=List[str])
def get_workers_list(db: Session = Depends(get_db)):
    """
    Returns a list of all worker CPFs.
    """
    workers = db.query(models.IdeTrab.cpfTrab).order_by(models.IdeTrab.cpfTrab).all()
    # The query returns a list of tuples, so we need to flatten it
    return [worker[0] for worker in workers]

@app.post("/evtcontproc/", response_model=schemas.IdeTrab)
def create_evtcontproc(data: schemas.S2501Create, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin, models.RoleEnum.user]))):
    cleaned_cpf = "".join(filter(str.isdigit, data.ideTrab.cpfTrab))
    if not cleaned_cpf:
        raise HTTPException(status_code=400, detail="Invalid CPF provided")

    try:
        db_empregador = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.nrinsc == data.ideEmpregador.nrinsc).first()
        if not db_empregador:
            db_empregador = models.IdeEmpregador(**data.ideEmpregador.dict())
            db.add(db_empregador)
        else:
            empregador_data = data.ideEmpregador.dict()
            for key, value in empregador_data.items():
                setattr(db_empregador, key, value)
        
        db.flush()

        db_ide_trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cleaned_cpf).first()
        if not db_ide_trab:
            db_ide_trab = models.IdeTrab(cpfTrab=cleaned_cpf)
            db.add(db_ide_trab)
        
        db_ide_trab.observacao = data.ideTrab.observacao

        if data.gilrat_adjustments:
            for year_str, percentual_str in data.gilrat_adjustments.items():
                try:
                    year = int(year_str)
                    percentual = Decimal(percentual_str.replace(',', '.'))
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

        db.query(models.InfoCRIRRF).filter(models.InfoCRIRRF.ide_trab_id == db_ide_trab.id).delete(synchronize_session=False)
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
                        tpInsc=int(adv_data.tplnsc),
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
                    nrProcRet=proc_ret_data.nrProcRet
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
        from . import calculation_logic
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
            db.flush() 
            other_workers_count = db.query(models.IdeTrab).filter(models.IdeTrab.evt_cont_proc_id == evt_cont_proc.id).count()
            
            if other_workers_count == 0:
                logging.info(f"No other workers are using EvtContProc {evt_cont_proc.id}. Deleting process-related records.")
                ide_proc = evt_cont_proc.ideProc
                ide_evento = evt_cont_proc.ideEvento
                db.delete(evt_cont_proc)
                if ide_proc:
                    db.delete(ide_proc)
                if ide_evento:
                    db.delete(ide_evento)
            else:
                logging.warning(f"EvtContProc {evt_cont_proc.id} is still in use by {other_workers_count} other worker(s). Not deleting.")

        db.commit()
        
        return {"message": f"Todos os dados para o CPF {cpf} foram excluídos com sucesso."}

    except Exception as e:
        db.rollback()
        logging.error(f"Error during deletion for CPF {cpf}: {e}", exc_info=True)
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