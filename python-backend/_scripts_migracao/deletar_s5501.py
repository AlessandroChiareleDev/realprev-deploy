from database import SessionLocal
from models import RetornoS5501

db = SessionLocal()
try:
    retorno = db.query(RetornoS5501).first()
    if retorno:
        print(f'Deletando retorno ID: {retorno.id}')
        db.delete(retorno)
        db.commit()
        print('✅ Deletado com sucesso!')
    else:
        print('ℹ️ Nenhum retorno encontrado')
finally:
    db.close()
