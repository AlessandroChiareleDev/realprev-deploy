import os
from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from ..database import SessionLocal
from ..models import Fae # Renamed FAE to Fae to match PEP8

def import_fae_data():
    db = SessionLocal()
    try:
        fae_data = [
            Fae(id='01', aliquota=Decimal('0.00'), descricao='não exposto'),
            Fae(id='02', aliquota=Decimal('0.06'), descricao='25 anos de exposição'),
            Fae(id='03', aliquota=Decimal('0.09'), descricao='20 anos de exposição'),
            Fae(id='04', aliquota=Decimal('0.12'), descricao='15 anos de exposição')
        ]
                                                                                                                                   
        for fae_item in fae_data:
            # Check if Fae entry exists, if so, update; otherwise, create new
            existing_fae = db.query(Fae).filter(Fae.id == fae_item.id).first()

            if existing_fae:
                existing_fae.aliquota = fae_item.aliquota
                existing_fae.descricao = fae_item.descricao
            else:
                db.add(fae_item)
            
        db.commit()
        return {"message": "Dados da tabela FAE importados com sucesso."}
    except Exception as e:
        db.rollback()
        return {"error": f"Ocorreu um erro ao importar dados da FAE: {e}"}
    finally:
        db.close()
                                                                                                                                   
if __name__ == "__main__":
    result = import_fae_data()
    print(result)
