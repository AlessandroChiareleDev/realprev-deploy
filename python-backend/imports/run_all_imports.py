from . import import_cnae
from . import import_fpas
from . import import_gilrat
from . import import_ajuste_gilrat
from . import import_cod_receita_inss
from . import import_fae
from . import import_tipo_depen
from . import import_tabCRPrev
from .. import models
from ..database import engine, Base

def run_all_imports():
    print("Running all import scripts...")
    
    # Create all tables before importing data
    Base.metadata.create_all(bind=engine)
    print("Database tables created/updated.")
    
    results = []
    
    results.append(import_cnae.import_cnae_data())
    results.append(import_fpas.import_fpas_data())
    results.append(import_gilrat.import_gilrat_data())
    results.append(import_ajuste_gilrat.import_ajuste_gilrat_data())
    results.append(import_cod_receita_inss.import_cod_receita_inss_data())
    results.append(import_fae.import_fae_data())
    results.append(import_tipo_depen.import_tipo_depen_data())
    results.append(import_tabCRPrev.import_data())

    for r in results:
        print(r)
    
    print("All import scripts finished.")

if __name__ == "__main__":
    run_all_imports()
