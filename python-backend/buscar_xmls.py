"""
Buscar arquivos XML em todo o projeto
"""
import os
from pathlib import Path

# Buscar em vários diretórios possíveis
diretorios = [
    Path('.'),
    Path('_xml_s2500'),
    Path('S2500'),
    Path('arquivos_xml'),
    Path('temp'),
    Path('../S2500'),
]

print("🔍 Procurando arquivos XML...\n")

nome_arquivo = "S2500_89259378249_00007551020255080128_20260202_200533"

for diretorio in diretorios:
    if diretorio.exists():
        # Buscar arquivos que contenham o CPF e processo
        arquivos = list(diretorio.glob("**/*89259378249*.xml"))
        if arquivos:
            print(f"✅ Encontrado em {diretorio}:")
            for arq in arquivos:
                print(f"   - {arq}")
                print(f"     Tamanho: {arq.stat().st_size} bytes")
                
                # Ler e analisar
                with open(arq, 'r', encoding='utf-8') as f:
                    conteudo = f.read()
                
                # Procurar IDs
                import re
                id_evento = re.search(r'<evento\s+Id="([^"]+)"', conteudo)
                if id_evento:
                    evento_id = id_evento.group(1)
                    print(f"     🔍 ID do <evento>: {evento_id} ({len(evento_id)} chars)")
                    if len(evento_id) > 36:
                        print(f"        ❌ EXCEDE 36 chars!")
                
                # Mostrar início
                print(f"     📄 Primeiras 20 linhas:")
                for i, linha in enumerate(conteudo.split('\n')[:20], 1):
                    print(f"     {i:3d}: {linha}")
                print()

# Também buscar em C:\Dev\Projeto\python-backend\S2500
caminho_absoluto = Path("C:/Dev/Projeto/python-backend/S2500")
if caminho_absoluto.exists():
    print(f"\n✅ Verificando {caminho_absoluto}:")
    arquivos = list(caminho_absoluto.glob("*.xml"))
    for arq in arquivos[-3:]:  # Últimos 3
        print(f"   - {arq.name}")
