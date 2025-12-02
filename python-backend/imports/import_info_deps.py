import os
from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from ..database import SessionLocal
#from ..models import Info_deps

def import_info_deps_data():
    db = SessionLocal()
    try:
        Info_deps_data = [
            Info_deps(id='01', descricao='Cônjuge'),
            Info_deps(id='02', descricao='Companheiro(a) com o(a) qual tenha filho ou viva há mais de 5 (cinco) anos ou possua declaração de união estável'),
            Info_deps(id='03', descricao='Filho(a) ou enteado(a)'),
            Info_deps(id='04', descricao='Filho(a) ou enteado(a), universitário(a) ou cursando escola técnica de 2º grau'),
			Info_deps(id='06', descricao='Irmão(ã), neto(a) ou bisneto(a) sem arrimo dos pais, do(a) qual detenha a guarda judicial'),
			Info_deps(id='07', descricao='Irmão(ã), neto(a) ou bisneto(a) sem arrimo dos pais, universitário(a) ou cursando escola técnica de 2° grau, do(a) qual detenha a guarda judicial'),
			Info_deps(id='09', descricao='Pais, avós e bisavós'),
			Info_deps(id='10', descricao='Menor pobre do qual detenha a guarda judicial'),
			Info_deps(id='11', descricao='A pessoa absolutamente incapaz, da qual seja tutor ou curador'),
			Info_deps(id='12', descricao='Ex-cônjuge'),
			Info_deps(id='99', descricao='Agregado/Outros')
        ]
                                                                                                                                   
        for info_deps_item in info_deps_data:
            # Check if Fae entry exists, if so, update; otherwise, create new
            existing_info_deps = db.query(info_deps).filter(info_deps.id == info_deps_item.id).first()

            if existing_info_deps:                
                existing_info_deps.descricao = info_deps_item.descricao
            else:
                db.add(info_deps_item)
            
        db.commit()
        return {"message": "Dados da tabela info_deps importados com sucesso."}
    except Exception as e:
        db.rollback()
        return {"error": f"Ocorreu um erro ao importar dados da info_deps: {e}"}
    finally:
        db.close()
                                                                                                                                   
if __name__ == "__main__":
    result = import_info_deps_data()
    print(result)
