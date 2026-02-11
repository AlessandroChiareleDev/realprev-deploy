"""
Script para verificar e adicionar cache de Nome do Trabalhador e Razão Social
"""
from database import SessionLocal
from models import IdeTrab, IdeEmpregador, EvtContProc
from mongodb_config import get_sync_db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

session = SessionLocal()
db_mongo = get_sync_db()
s2500_collection = db_mongo['s2500_drafts']

print("\n" + "="*80)
print("🔍 VERIFICAÇÃO DE CACHE - NOME TRABALHADOR E RAZÃO SOCIAL")
print("="*80)

# Verificar campo nmTrab em IdeTrab
from sqlalchemy import inspect
inspector = inspect(session.bind)
columns_ide_trab = [col['name'] for col in inspector.get_columns('ide_trabs')]

print("\n📊 COLUNAS DE ide_trabs:")
print(f"   {', '.join(columns_ide_trab)}")

if 'nmTrab' in columns_ide_trab or 'nm_trab' in columns_ide_trab or 'nome' in columns_ide_trab:
    print("   ✅ Campo de nome encontrado!")
else:
    print("   ❌ CAMPO DE NOME NÃO EXISTE - Precisa ser adicionado")
    print("   💡 Sugestão: Adicionar coluna 'nome_trabalhador' em IdeTrab")

# Verificar campo razao_social em IdeEmpregador
columns_ide_emp = [col['name'] for col in inspector.get_columns('ide_empregadors')]
print(f"\n📊 COLUNAS DE ide_empregadors:")
print(f"   {', '.join(columns_ide_emp)}")

if 'razao_social' in columns_ide_emp:
    print("   ✅ Campo razao_social existe!")
else:
    print("   ❌ Campo razao_social NÃO EXISTE")

print("\n" + "-"*80)
print("📋 VERIFICANDO DADOS ATUAIS:")
print("-"*80)

# Buscar alguns trabalhadores
trabalhadores = session.query(IdeTrab).limit(5).all()

for trab in trabalhadores:
    print(f"\n👤 Trabalhador ID: {trab.id}, CPF: {trab.cpfTrab}")
    
    # Verificar se tem nome em algum campo
    nome_sqlite = getattr(trab, 'nome', None) or getattr(trab, 'nm_trab', None) or getattr(trab, 'nome_trabalhador', None)
    
    if nome_sqlite:
        print(f"   ✅ Nome no SQLite: {nome_sqlite}")
    else:
        print(f"   ❌ Nome não encontrado no SQLite")
        
        # Buscar no MongoDB
        evt_cont_proc = session.query(EvtContProc).filter(
            EvtContProc.id == trab.evt_cont_proc_id
        ).first()
        
        if evt_cont_proc:
            draft = s2500_collection.find_one({'nrProcTrab': evt_cont_proc.nrProcTrab})
            
            if draft:
                nome_mongo = None
                
                # Tentar diferentes estruturas
                if 'formData' in draft and 'ideTrab' in draft['formData']:
                    ide_trab_data = draft['formData']['ideTrab']
                    if isinstance(ide_trab_data, list) and len(ide_trab_data) > 0:
                        nome_mongo = ide_trab_data[0].get('nmTrab')
                    elif isinstance(ide_trab_data, dict):
                        nome_mongo = ide_trab_data.get('nmTrab')
                
                if not nome_mongo and 'ideTrab' in draft:
                    ide_trab_data = draft['ideTrab']
                    if isinstance(ide_trab_data, list) and len(ide_trab_data) > 0:
                        nome_mongo = ide_trab_data[0].get('nmTrab')
                    elif isinstance(ide_trab_data, dict):
                        nome_mongo = ide_trab_data.get('nmTrab')
                
                if nome_mongo:
                    print(f"   🔍 Nome encontrado no MongoDB: {nome_mongo}")
                    print(f"   💡 PRECISA SER SALVO EM CACHE NO SQLITE")
                else:
                    print(f"   ⚠️  Nome não encontrado no MongoDB também")

# Verificar empresas
print("\n" + "-"*80)
print("🏢 VERIFICANDO EMPRESAS:")
print("-"*80)

empresas = session.query(IdeEmpregador).limit(5).all()

for empresa in empresas:
    print(f"\n🏢 Empresa ID: {empresa.id}, CNPJ: {empresa.nrinsc}")
    
    razao = empresa.razao_social or empresa.nome_fantasia or empresa.nome
    
    if razao:
        print(f"   ✅ Razão Social no SQLite: {razao}")
    else:
        print(f"   ❌ Razão Social NÃO ENCONTRADA no SQLite")
        print(f"   💡 PRECISA POPULAR ESSE CAMPO")

print("\n" + "="*80)
print("📝 RECOMENDAÇÕES:")
print("="*80)
print("""
1. NOME DO TRABALHADOR (IdeTrab):
   - Adicionar coluna 'nome_trabalhador' (String, nullable=True) em IdeTrab
   - Popular com dados do MongoDB ou consultar SERPRO
   - Atualizar ao salvar S-2500/S-2501

2. RAZÃO SOCIAL (IdeEmpregador):
   - Campo 'razao_social' já existe
   - Popular ao consultar Simples Nacional (SERPRO)
   - Atualizar ao salvar empresa

3. MIGRATION SQL:
   ALTER TABLE ide_trabs ADD COLUMN nome_trabalhador VARCHAR;
""")
print("="*80 + "\n")

session.close()
