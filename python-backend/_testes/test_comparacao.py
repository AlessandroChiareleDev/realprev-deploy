from esocial.comparador_dados import comparar_dados_s2501
from database import SessionLocal

db = SessionLocal()
resultado = comparar_dados_s2501('80804799253', '0000389-04.2025.5.08.0117', db)

print('\n' + '='*60)
print('TESTE DE COMPARAÇÃO DE DADOS')
print('='*60)
print(f'Tem alterações: {resultado["tem_alteracoes"]}')
print(f'Resumo: {resultado["resumo"]}')
print(f'\nDetalhes:')
for key, value in resultado.get('detalhes', {}).items():
    print(f'  {key}: {value}')
print('='*60)

db.close()
