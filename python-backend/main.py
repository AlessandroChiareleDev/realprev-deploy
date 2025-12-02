from datetime import date, datetime, timedelta
from typing import Optional, List
from decimal import Decimal, InvalidOperation

from fastapi.responses import JSONResponse
from fastapi import Depends, FastAPI, HTTPException, status, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session, joinedload, subqueryload
from jose import JWTError, jwt
from passlib.context import CryptContext

from . import models, schemas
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
ACCESS_TOKEN_EXPIRE_MINUTES = 30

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
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = get_user(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: models.User = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# --- General Helper Functions ---

def clean_currency(value: str) -> Decimal:
    if not isinstance(value, str) or not value.strip():
        return Decimal("0.00")
    try:
        return Decimal(value.replace(".", "").replace(",", "."))
    except (InvalidOperation, TypeError, AttributeError):
        return Decimal("0.00")

def clean_date(value: str) -> Optional[date]:
    if not value or not isinstance(value, str):
        return None
    try:
        # Handles yyyy-mm-dd from date picker and dd/mm/yyyy from manual input
        if '-' in value:
            parts = list(map(int, value.split('T')[0].split('-')))
            return date(parts[0], parts[1], parts[2])
        elif '/' in value:
            parts = list(map(int, value.split('/')))
            return date(parts[2], parts[1], parts[0])
        return None
    except (ValueError, TypeError, IndexError):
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
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/register", response_model=schemas.User)
async def register_user(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    db_user = get_user(db, username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    user_count = db.query(models.User).count()
    user_role = "admin" if user_count == 0 else "user"

    hashed_password = get_password_hash(password)
    db_user = models.User(username=username, hashed_password=hashed_password, role=user_role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/me/", response_model=schemas.User)
async def read_users_me(current_user: models.User = Depends(get_current_active_user)):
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



@app.post("/evtcontproc/", response_model=schemas.IdeTrab)

def create_evtcontproc(data: schemas.S2501Create, db: Session = Depends(get_db)):

    cleaned_cpf = "".join(filter(str.isdigit, data.ideTrab.cpfTrab))

    if not cleaned_cpf:

        raise HTTPException(status_code=400, detail="Invalid CPF provided")



    with db.begin_nested(): # Use nested transaction

        # Get or Create IdeEmpregador

        db_empregador = db.query(models.IdeEmpregador).filter(models.IdeEmpregador.nrinsc == data.ideEmpregador.nrinsc).first()

        if not db_empregador:

            db_empregador = models.IdeEmpregador(**data.ideEmpregador.dict())

            db.add(db_empregador)

            db.flush()



        # Get or Create IdeTrab

        db_ide_trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cleaned_cpf).first()

        if db_ide_trab:

            # Clear existing collections for update

            db.query(models.EvtContProc).filter(models.EvtContProc.id == db_ide_trab.evt_cont_proc_id).delete(synchronize_session=False)

        else:

            db_ide_trab = models.IdeTrab(cpfTrab=cleaned_cpf)

            db.add(db_ide_trab)

        

        db_ide_trab.observacao = data.ideTrab.observacao

        db.flush()



        # Create new main records

        db_ide_proc = models.IdeProc(nrProc=data.evtContProc.nrProcTrab, tpProc=int(data.evtContProc.tpProc))

        db_ide_evento = models.IdeEvento()

        db_evt_cont_proc = models.EvtContProc(

            **data.evtContProc.dict(),

            ideEmpregador=db_empregador,

            ideProc=db_ide_proc,

            ideEvento=db_ide_evento

        )

        db_ide_trab.evtContProc = db_evt_cont_proc

        

        # Add all children

        for calc_data in data.calculoTributos:

            db_calc = models.CalcTrib(perRef=calc_data.perRef, vrBcCpMensal=clean_currency(calc_data.vrBcCpMensal), vrBcCp13=clean_currency(calc_data.vrBcCp13))

            for contrib_data in calc_data.infoCRContrib:

                if contrib_data.tpCR:

                    db_calc.infoCRContrib.append(models.InfoCRContrib(tpCR=int(contrib_data.tpCR), vrCR=clean_currency(contrib_data.vrCR), descrRec=contrib_data.descrRec))

            db_ide_trab.calcTribs.append(db_calc)



        if data.infoCRIRRF and data.infoCRIRRF.tpCR:

            db_info_crirrf = models.InfoCRIRRF(tpCR=int(data.infoCRIRRF.tpCR), vrCR=clean_currency(data.infoCRIRRF.vrCR), vrCR13=clean_currency(data.infoCRIRRF.vrCR13))

            

            db_info_ir = models.InfoIR(

                vrRendTrib=clean_currency(data.infoIR.vrRendTrib), vrRendTrib13=clean_currency(data.infoIR.vrRendTrib13),

                vrRendMoleGrave=clean_currency(data.infoIR.vrRendMoleGrave), vrRendMoleGrave13=clean_currency(data.infoIR.vrRendMoleGrave13),

                vrRendIsen65=clean_currency(data.infoIR.vrRendIsen65), vrRendIsen65Dec=clean_currency(data.infoIR.vrRendIsen65Dec),

                vrJurosMora=clean_currency(data.infoIR.vrJurosMora), vrJurosMora13=clean_currency(data.infoIR.vrJurosMora13),

                vlrRendIsenNTrib=clean_currency(data.infoIR.vlrRendIsenNTrib), descRedimentolsenNTrib=data.infoIR.descRedimentolsenNTrib,

                vrPrevOficial=clean_currency(data.infoIR.vrPrevOficial), vrPrevOficial13=clean_currency(data.infoIR.vrPrevOficial13)

            )

            db_info_crirrf.infoIR = db_info_ir

            

            db_ide_trab.infoCRIRRFs.append(db_info_crirrf)



        # InfoIRComplem and InfoDep

        db_info_ir_complem = None

        if data.infoIRComplem: # Check if infoIRComplem data exists

            db_info_ir_complem = models.InfoIRComplem(dtLaudo=clean_date(data.infoIRComplem.dtLaudo))

            db_ide_trab.infoIRComplem = db_info_ir_complem # Assign to IdeTrab



            for dep_data in data.infoIRComplem.infoDep: # Iterate over the nested infoDep

                if dep_data.cpfDep:

                    db_dep = models.InfoDep(

                        cpfDep=dep_data.cpfDep,

                        dtNascto=clean_date(dep_data.dtNascto),

                        nome=dep_data.nome,

                        depIRRF=dep_data.depIRRF,

                        tpDep=int(dep_data.tpDep) if dep_data.tpDep else None,

                        descrDep=dep_data.descrDep

                    )

                    db_info_ir_complem.infoDep.append(db_dep) # Append to the created InfoIRComplem





    try:

        db.commit()

        db.refresh(db_ide_trab)

    except Exception as e:

        db.rollback()

        raise HTTPException(status_code=500, detail=f"Database transaction failed: {e}")



    return db_ide_trab



@app.post("/calculate/{cpf}")

def calculate(cpf: str, db: Session = Depends(get_db)):

    """

    Triggers the calculation of contributions for a given CPF.

    """

    try:

        from . import calculation_logic

        calculation_logic.calculate_and_store(cpf, db)

        return {"message": f"Calculation triggered for CPF {cpf}. See server logs for progress."}

    except Exception as e:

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

        )

        .first()

    )

    if db_ide_trab is None:

        raise HTTPException(status_code=404, detail="CPF não encontrado")

    return db_ide_trab
