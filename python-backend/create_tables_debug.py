from .database import engine, Base
from .models import (
    IdeEmpregador,
    IdeProc,
    IdeEvento,
    EvtContProc,
    IdeTrab,
    CalcTrib,
    InfoCRContrib,
    InfoCRIRRF,
    InfoIR,
    RendIsen0561,
    InfoRRA,
    DespProcJud,
    IdeAdv,
    DedDepen,
    PenAlim,
    InfoProcRet,
    InfoValores,
    DedSusp,
    BenefPen,
    InfoIRComplem,
    InfoDep,
    User,
    tabCRPrev,
    TipoDepen,
    Cnae,
    Fpas,
    Gilrat,
    Fae,
    AjusteGilrat,
    CodReceitaINSS,
    ResultCalc,
    parcelamento,
)

def create_all_tables():
    print("Attempting to drop existing tables...")
    try:
        Base.metadata.drop_all(bind=engine)
        print("Existing tables dropped successfully.")
    except Exception as e:
        print(f"An error occurred during table drop: {e}")

    print("Attempting to create all tables...")
    try:
        Base.metadata.create_all(bind=engine)
        print("Base.metadata.create_all(bind=engine) was called successfully.")
    except Exception as e:
        print(f"An error occurred during table creation: {e}")

if __name__ == "__main__":
    create_all_tables()
