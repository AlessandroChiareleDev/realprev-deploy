import requests

r = requests.get(
    'https://api.bcb.gov.br/dados/serie/bcdata.sgs.11/dados?dataInicial=01/11/2017&dataFinal=30/11/2017',
    headers={'Accept': 'application/json'}
)

dados = r.json()
print(f'Total de registros em nov/2017: {len(dados)}')
print('\nPrimeiros 5 dias:')
for x in dados[:5]:
    print(f"{x['data']}: {x['valor']}%")

print('\nÚltimos 5 dias:')
for x in dados[-5:]:
    print(f"{x['data']}: {x['valor']}%")

# Calcular média
valores = [float(x['valor']) for x in dados]
media = sum(valores) / len(valores)
print(f'\nMédia do mês: {media:.6f}%')
print(f'Isso é aprox: {media/30:.6f}% ao dia')
