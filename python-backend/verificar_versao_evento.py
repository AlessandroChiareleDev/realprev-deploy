"""
Verificar se o evento S-2500 está correto segundo Tabela 9 do eSocial
"""

print("="*80)
print("TABELA 9 - TIPOS DE ARQUIVO DO ESOCIAL")
print("="*80)
print()
print("S-2500 - Processo Trabalhista")
print("Grupo: 1 (Eventos Não Periódicos)")
print("Layout: Simplificado")
print()
print("Versões válidas:")
print("- v_S_01_00_00 (S-1.0) - DESATUALIZADA")
print("- v_S_01_01_00 (S-1.1) - DESATUALIZADA")
print("- v_S_01_02_00 (S-1.2) - PODE ESTAR ATIVA")
print("- v_S_01_03_00 (S-1.3) - MAIS RECENTE (desde 2023)")
print()
print("Namespace esperado:")
print("http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_0X_00")
print()
print("="*80)
print("VERIFICANDO NOSSO XML")
print("="*80)
print()

# Ler último XML enviado
import os
import glob

debug_dir = r"C:\Dev\Projeto\python-backend\debug"
xmls = glob.glob(os.path.join(debug_dir, "debug_lote_enviado_*.xml"))

if not xmls:
    print("❌ Nenhum XML encontrado")
    exit(1)

ultimo_xml = max(xmls, key=os.path.getctime)
print(f"📄 Arquivo: {os.path.basename(ultimo_xml)}")
print()

with open(ultimo_xml, 'r', encoding='utf-8') as f:
    conteudo = f.read()

# Verificar estrutura
print("🔍 Verificações:")
print()

# 1. Namespace do lote
if 'xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1"' in conteudo:
    print("✅ Namespace do lote: v1_1_1 (correto)")
else:
    print("❌ Namespace do lote incorreto")

# 2. Grupo
if 'grupo="1"' in conteudo:
    print("✅ Grupo: 1 (correto para S-2500)")
else:
    print("❌ Grupo incorreto")

# 3. Tag evtProcTrab
if '<evtProcTrab' in conteudo:
    print("✅ Tag evtProcTrab presente")
    
    # Verificar se tem namespace indevido
    import re
    match = re.search(r'<evtProcTrab[^>]*xmlns="([^"]*)"', conteudo)
    if match:
        ns = match.group(1)
        print(f"❌ evtProcTrab TEM namespace: {ns}")
        print("   ⚠️  ERRO: Evento dentro do lote NÃO deve ter namespace!")
    else:
        print("✅ evtProcTrab SEM namespace (correto)")
else:
    print("❌ Tag evtProcTrab não encontrada")

# 4. Verificar se tem ideEvento
if '<ideEvento>' in conteudo:
    print("✅ Grupo ideEvento presente")
else:
    print("❌ Grupo ideEvento ausente")

# 5. Verificar campos obrigatórios
campos_obrigatorios = ['indRetif', 'tpAmb', 'procEmi', 'verProc']
for campo in campos_obrigatorios:
    if f'<{campo}>' in conteudo:
        print(f"✅ Campo {campo} presente")
    else:
        print(f"❌ Campo {campo} ausente")

print()
print("="*80)
print("ESTRUTURA DO EVENTO NO LOTE")
print("="*80)
print()

# Extrair trecho do evtProcTrab
match = re.search(r'<evtProcTrab[^>]*>(.{0,500})', conteudo, re.DOTALL)
if match:
    print(match.group(0))
    print("...")
else:
    print("❌ Não foi possível extrair estrutura")

print()
print("="*80)
print("POSSÍVEIS CAUSAS DO ERRO 102")
print("="*80)
print()
print("1. ❌ Ambiente Produção Restrita não suporta S-2500")
print("   → Alguns eventos só funcionam em produção")
print()
print("2. ❌ Falta evento S-1000 (Informações do Empregador)")
print("   → eSocial pode exigir cadastro prévio do empregador")
print()
print("3. ❌ Versão do layout incompatível")
print("   → Produção Restrita pode estar em S-1.2, não S-1.3")
print()
print("4. ❌ Namespace ou estrutura XML incorreta")
print("   → Mesmo sem xmlns, pode haver erro estrutural")
print()
