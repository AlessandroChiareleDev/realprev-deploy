"""
Script para testar busca de Razão Social e Nome do Trabalhador
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from database import SessionLocal
from models import EvtContProc, CalcAuto100Correc
from mongodb_config import get_sync_db
from sqlalchemy.orm import joinedload

def testar_busca():
    db = SessionLocal()
    
    try:
        # Buscar último processo calculado
        calc = db.query(CalcAuto100Correc).order_by(CalcAuto100Correc.id.desc()).first()
        
        if not calc:
            print("❌ Nenhum cálculo encontrado")
            return
        
        print(f"✅ Cálculo encontrado: ID={calc.id}")
        print(f"   CPF: {calc.cpf}")
        print(f"   evt_cont_proc_id: {calc.evt_cont_proc_id}")
        print()
        
        # Buscar processo
        processo = db.query(EvtContProc).options(
            joinedload(EvtContProc.ideEmpregador)
        ).filter(EvtContProc.id == calc.evt_cont_proc_id).first()
        
        if not processo:
            print("❌ Processo não encontrado")
            return
        
        print(f"✅ Processo encontrado:")
        print(f"   nrProcTrab: {processo.nrProcTrab}")
        print(f"   ideEmpregador: {processo.ideEmpregador}")
        print()
        
        # Verificar empresa no SQLite
        empresa = processo.ideEmpregador
        if empresa:
            print(f"📊 EMPRESA NO SQLITE:")
            print(f"   ID: {empresa.id}")
            print(f"   nrinsc: {empresa.nrinsc}")
            print(f"   razao_social: {empresa.razao_social}")
            print(f"   nome_fantasia: {empresa.nome_fantasia}")
            print(f"   nome: {empresa.nome}")
            print()
        else:
            print("⚠️  Empresa não encontrada no SQLite")
            print()
        
        # Buscar no MongoDB
        print("🔍 BUSCANDO NO MONGODB...")
        db_mongo = get_sync_db()
        s2500_collection = db_mongo['s2500_drafts']
        
        draft = s2500_collection.find_one({'nrProcTrab': processo.nrProcTrab})
        
        if draft:
            print(f"✅ Draft encontrado no MongoDB")
            print(f"   _id: {draft.get('_id')}")
            print(f"   nrProcTrab: {draft.get('nrProcTrab')}")
            print(f"   Campos raiz: {list(draft.keys())}")
            print()
            
            # Verificar formData
            if 'formData' in draft:
                form_data = draft['formData']
                print(f"📋 formData encontrado")
                print(f"   Campos: {list(form_data.keys())}")
                print()
                
                # Verificar ideEmpregador
                if 'ideEmpregador' in form_data:
                    ide_emp = form_data['ideEmpregador']
                    print(f"🏢 ideEmpregador encontrado:")
                    print(f"   Tipo: {type(ide_emp)}")
                    if isinstance(ide_emp, dict):
                        print(f"   Campos: {list(ide_emp.keys())}")
                        print(f"   nmRazao: {ide_emp.get('nmRazao')}")
                        print(f"   nmEmpresa: {ide_emp.get('nmEmpresa')}")
                        print(f"   nrInsc: {ide_emp.get('nrInsc')}")
                    print()
                else:
                    print("❌ ideEmpregador NÃO encontrado em formData")
                    print()
                
                # Verificar ideTrab
                if 'ideTrab' in form_data:
                    ide_trab = form_data['ideTrab']
                    print(f"👤 ideTrab encontrado:")
                    print(f"   Tipo: {type(ide_trab)}")
                    if isinstance(ide_trab, list):
                        print(f"   Tamanho: {len(ide_trab)}")
                        if len(ide_trab) > 0:
                            print(f"   Primeiro elemento: {ide_trab[0]}")
                            print(f"   nmTrab: {ide_trab[0].get('nmTrab')}")
                            print(f"   cpfTrab: {ide_trab[0].get('cpfTrab')}")
                    elif isinstance(ide_trab, dict):
                        print(f"   Campos: {list(ide_trab.keys())}")
                        print(f"   nmTrab: {ide_trab.get('nmTrab')}")
                        print(f"   cpfTrab: {ide_trab.get('cpfTrab')}")
                    print()
                else:
                    print("❌ ideTrab NÃO encontrado em formData")
                    print()
            else:
                print("❌ formData NÃO encontrado no draft")
                print()
                
                # Verificar estrutura antiga (campos diretos)
                if 'ideEmpregador' in draft:
                    print(f"🏢 ideEmpregador encontrado na raiz:")
                    print(f"   {draft['ideEmpregador']}")
                    print()
                
                if 'ideTrab' in draft:
                    print(f"👤 ideTrab encontrado na raiz:")
                    print(f"   {draft['ideTrab']}")
                    print()
        else:
            print(f"❌ Draft NÃO encontrado no MongoDB para processo: {processo.nrProcTrab}")
            print()
            
            # Tentar buscar por CPF
            print(f"🔍 Tentando buscar por CPF: {calc.cpf}")
            draft_cpf = s2500_collection.find_one({'ideTrab.cpfTrab': calc.cpf})
            if draft_cpf:
                print(f"✅ Draft encontrado por CPF:")
                print(f"   nrProcTrab: {draft_cpf.get('nrProcTrab')}")
            else:
                print(f"❌ Draft não encontrado por CPF")
            print()
            
            # Listar todos os processos no MongoDB
            print("📋 Processos no MongoDB:")
            all_drafts = s2500_collection.find({}, {'nrProcTrab': 1, '_id': 0}).limit(10)
            for d in all_drafts:
                print(f"   - {d.get('nrProcTrab')}")
    
    finally:
        db.close()

if __name__ == '__main__':
    testar_busca()
