"""
Script para deletar registros com URLs incorretas (IDs 31, 32, 33)
"""
from database import SessionLocal
import models

db = SessionLocal()

# Buscar registros
total = db.query(models.ReposWebService).count()
print(f'\n📊 Total de registros no banco: {total}')

registros = db.query(models.ReposWebService).filter(
    models.ReposWebService.id.in_([31, 32, 33])
).all()

print(f'\n🔍 Registros encontrados para exclusão: {len(registros)}')
for r in registros:
    print(f'   ID {r.id}: CPF {r.cpfTrab}, Status {r.status}, Protocolo {r.protocolo}')

if registros:
    confirma = input('\n⚠️  Deletar estes registros? (S/N): ')
    
    if confirma.upper() == 'S':
        for r in registros:
            # Deletar dependências primeiro
            db.query(models.RetornoS5501).filter(
                models.RetornoS5501.repos_webservice_id == r.id
            ).delete()
            
            # Deletar registro principal
            db.delete(r)
        
        db.commit()
        print('✅ Registros deletados com sucesso!')
        
        # Verificar resultado
        total_apos = db.query(models.ReposWebService).count()
        print(f'📊 Total de registros após limpeza: {total_apos}')
    else:
        print('❌ Operação cancelada')
else:
    print('✅ Nenhum registro para deletar')

db.close()
