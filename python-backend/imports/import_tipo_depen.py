import os
from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from ..database import SessionLocal
from ..models import TipoDepen

def import_tipo_depen_data():
    db = SessionLocal()
    try:
        tipo_depen_data = [
            TipoDepen(id='01', codigo='01', descricao='Cônjuge'),
            TipoDepen(id='02', codigo='02', descricao='Companheiro(a) com o(a) qual tenha filho ou viva há mais de 5 (cinco) anos ou possua declaração de união estável'),
            TipoDepen(id='03', codigo='03', descricao='Filho(a) ou enteado(a)'),
            TipoDepen(id='04', codigo='04', descricao='Filho(a) ou enteado(a), universitário(a) ou cursando escola técnica de 2º grau'),
			TipoDepen(id='06', codigo='06', descricao='Irmão(ã), neto(a) ou bisneto(a) sem arrimo dos pais, do(a) qual detenha a guarda judicial'),
			TipoDepen(id='07', codigo='07', descricao='Irmão(ã), neto(a) ou bisneto(a) sem arrimo dos pais, universitário(a) ou cursando escola técnica de 2° grau, do(a) qual detenha a guarda judicial'),
			TipoDepen(id='09', codigo='09', descricao='Pais, avós e bisavós'),
			TipoDepen(id='10', codigo='10', descricao='Menor pobre do qual detenha a guarda judicial'),
			TipoDepen(id='11', codigo='11', descricao='A pessoa absolutamente incapaz, da qual seja tutor ou curador'),
			TipoDepen(id='12', codigo='12', descricao='Ex-cônjuge'),
			TipoDepen(id='99', codigo='99', descricao='Agregado/Outros')
        ]
                                                                                                                                   
        for tipo_depen_item in tipo_depen_data:
            existing_tipo_depen = db.query(TipoDepen).filter(TipoDepen.id == tipo_depen_item.id).first()

            if existing_tipo_depen:                
                existing_tipo_depen.descricao = tipo_depen_item.descricao
                existing_tipo_depen.codigo = tipo_depen_item.codigo
            else:
                db.add(tipo_depen_item)
            
        db.commit()
        return {"message": "Dados da tabela tipo_depen importados com sucesso."}
    except Exception as e:
        db.rollback()
        return {"error": f"Ocorreu um erro ao importar dados da tipo_depen: {e}"}
    finally:
        db.close()
                                                                                                                                   
if __name__ == "__main__":
    result = import_tipo_depen_data()
    print(result)
