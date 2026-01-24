"""
Script para importar dados dos arquivos CNAE.txt e FPAS.txt para as tabelas cnae e fpas.
Executar do diretório python-backend:
    python _scripts_migracao/import_cnae_fpas.py
"""

import csv
import os
import sys
from datetime import datetime
from decimal import Decimal

# Adicionar o diretório pai ao path para importar os módulos
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, engine, Base
from models import Cnae, Fpas
from sqlalchemy import text

def parse_date(date_str):
    """Converte string de data DD/MM/YYYY para objeto date ou None"""
    if not date_str or date_str.strip() == '':
        return None
    try:
        return datetime.strptime(date_str.strip(), '%d/%m/%Y').date()
    except ValueError:
        return None

def clean_value(value):
    """Remove aspas extras e espaços"""
    if value is None:
        return ''
    # Remove espaços e aspas, também remove datas e outros lixos
    cleaned = value.strip().strip('"').strip()
    # Remove padrões de data como ",01/01/2013" que podem ter ficado grudados
    import re
    cleaned = re.sub(r',?\d{2}/\d{2}/\d{4}$', '', cleaned)
    return cleaned.strip('"').strip(',')

def recreate_tables(session):
    """Recria as tabelas cnae e fpas com a nova estrutura"""
    print("Recriando tabelas...")
    
    # Drop e recria tabela cnae
    session.execute(text("DROP TABLE IF EXISTS cnae"))
    session.execute(text("""
        CREATE TABLE cnae (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codcnae VARCHAR(7) NOT NULL,
            cnae_org VARCHAR(9),
            codfpas VARCHAR(3) NOT NULL,
            rat DECIMAL(5,4) NOT NULL,
            descr_ativ VARCHAR(200),
            cod_terc VARCHAR(4) NOT NULL,
            op_simples VARCHAR(10),
            mei VARCHAR(10),
            tipo VARCHAR(40),
            dtinicio DATE,
            dtfim DATE
        )
    """)
    )
    
    # Drop e recria tabela fpas
    session.execute(text("DROP TABLE IF EXISTS fpas"))
    session.execute(text("""
        CREATE TABLE fpas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codfpas VARCHAR(3) NOT NULL,
            tipo_contribuicao VARCHAR(70) NOT NULL,
            percentual DECIMAL(5,4) NOT NULL,
            cod_receita VARCHAR(6) NOT NULL,
            cod_terc VARCHAR(4),
            ini_per DATE,
            fim_per DATE,
            coop VARCHAR(1) NOT NULL,
            op_port VARCHAR(1) NOT NULL,
            se_pf VARCHAR(1) NOT NULL,
            pj VARCHAR(1) NOT NULL,
            agro VARCHAR(1) NOT NULL,
            dtinicio DATE,
            dtfim DATE
        )
    """)
    )
    
    session.commit()
    print("✓ Tabelas recriadas com sucesso!")

def import_cnae(session, filepath):
    """Importa dados do arquivo CNAE.txt"""
    print(f"\n{'='*60}")
    print("Importando CNAE...")
    print(f"{'='*60}")
    
    count = 0
    errors = 0
    
    with open(filepath, 'r', encoding='utf-8') as f:
        # Ler como CSV com aspas
        reader = csv.reader(f, delimiter=',', quotechar='"')
        
        # Pular cabeçalho
        header = next(reader)
        print(f"Colunas do arquivo: {header[:9]}")
        
        for row in reader:
            try:
                if len(row) < 9:
                    continue
                
                codcnae = clean_value(row[0])
                cnae_org = clean_value(row[1])
                codfpas = clean_value(row[2])
                rat = clean_value(row[3])
                descr_ativ = clean_value(row[4])
                cod_terc = clean_value(row[5])
                op_simples = clean_value(row[6])
                mei = clean_value(row[7])
                tipo = clean_value(row[8])
                
                # Data de início (coluna 9 se existir) - padrão 01/01/2013
                dtinicio_str = clean_value(row[9]) if len(row) > 9 else ''
                dtinicio = parse_date(dtinicio_str) if dtinicio_str else datetime(2013, 1, 1).date()
                
                # Data de fim (coluna 10 se existir)
                dtfim_str = clean_value(row[10]) if len(row) > 10 else ''
                dtfim = parse_date(dtfim_str) if dtfim_str else None
                
                # Converter RAT para decimal
                try:
                    rat_decimal = Decimal(rat) if rat else Decimal('0')
                except:
                    rat_decimal = Decimal('0')
                
                cnae = Cnae(
                    codcnae=codcnae,
                    cnae_org=cnae_org,
                    codfpas=codfpas,
                    rat=rat_decimal,
                    descr_ativ=descr_ativ[:200] if descr_ativ else None,
                    cod_terc=cod_terc,
                    op_simples=op_simples,
                    mei=mei,
                    tipo=tipo[:40] if tipo else None,
                    dtinicio=dtinicio,
                    dtfim=dtfim
                )
                session.add(cnae)
                count += 1
                
                if count % 500 == 0:
                    session.commit()
                    print(f"  Importados {count} registros...")
                    
            except Exception as e:
                errors += 1
                if errors <= 5:
                    print(f"  Erro na linha {count + errors + 1}: {e}")
                    print(f"    Dados: {row[:5]}...")
    
    session.commit()
    print(f"\n✓ CNAE: {count} registros importados, {errors} erros")
    return count

def import_fpas(session, filepath):
    """Importa dados do arquivo FPAS.txt"""
    print(f"\n{'='*60}")
    print("Importando FPAS...")
    print(f"{'='*60}")
    
    count = 0
    errors = 0
    
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter=',', quotechar='"')
        
        # Pular cabeçalho
        header = next(reader)
        print(f"Colunas do arquivo: {header}")
        
        for row in reader:
            try:
                if len(row) < 10:
                    continue
                
                codfpas = clean_value(row[0])
                tipo_contribuicao = clean_value(row[1])
                percentual = clean_value(row[2])
                cod_receita = clean_value(row[3])
                cod_terc = clean_value(row[4])
                ini_per = parse_date(clean_value(row[5]))
                fim_per = parse_date(clean_value(row[6]))
                coop = clean_value(row[7])
                ccp = clean_value(row[8])
                agro = clean_value(row[9])
                
                # Data de início (coluna 10) - padrão 01/01/2013
                dtinicio_str = clean_value(row[10]) if len(row) > 10 else ''
                dtinicio = parse_date(dtinicio_str) if dtinicio_str else datetime(2013, 1, 1).date()
                
                # Data de fim (coluna 11)
                dtfim_str = clean_value(row[11]) if len(row) > 11 else ''
                dtfim = parse_date(dtfim_str) if dtfim_str else None
                
                # Converter percentual para decimal
                try:
                    percentual_decimal = Decimal(percentual) if percentual else Decimal('0')
                except:
                    percentual_decimal = Decimal('0')
                
                fpas = Fpas(
                    codfpas=codfpas,
                    tipo_contribuicao=tipo_contribuicao[:70] if tipo_contribuicao else '',
                    percentual=percentual_decimal,
                    cod_receita=cod_receita,
                    cod_terc=cod_terc,
                    ini_per=ini_per,
                    fim_per=fim_per,
                    coop=coop[0] if coop else 'N',
                    op_port=ccp[0] if ccp else 'N',
                    se_pf='N',
                    pj='N',
                    agro=agro[0] if agro else 'N',
                    dtinicio=dtinicio,
                    dtfim=dtfim
                )
                session.add(fpas)
                count += 1
                
                if count % 50 == 0:
                    session.commit()
                    print(f"  Importados {count} registros...")
                    
            except Exception as e:
                errors += 1
                if errors <= 5:
                    print(f"  Erro na linha {count + errors + 1}: {e}")
                    print(f"    Dados: {row}")
    
    session.commit()
    print(f"\n✓ FPAS: {count} registros importados, {errors} erros")
    return count

def main():
    print("\n" + "="*60)
    print("IMPORTAÇÃO DE CNAE E FPAS")
    print("="*60)
    
    # Caminhos dos arquivos
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cnae_path = os.path.join(base_dir, 'imports', 'CNAE.txt')
    fpas_path = os.path.join(base_dir, 'imports', 'FPAS.txt')
    
    # Verificar se arquivos existem
    if not os.path.exists(cnae_path):
        print(f"ERRO: Arquivo não encontrado: {cnae_path}")
        return
    if not os.path.exists(fpas_path):
        print(f"ERRO: Arquivo não encontrado: {fpas_path}")
        return
    
    print(f"CNAE: {cnae_path}")
    print(f"FPAS: {fpas_path}")
    
    # Criar sessão
    session = SessionLocal()
    
    try:
        # Recriar tabelas
        recreate_tables(session)
        
        # Importar CNAE
        cnae_count = import_cnae(session, cnae_path)
        
        # Importar FPAS
        fpas_count = import_fpas(session, fpas_path)
        
        print(f"\n{'='*60}")
        print("RESUMO DA IMPORTAÇÃO")
        print(f"{'='*60}")
        print(f"  CNAE: {cnae_count} registros (esperado: 2584)")
        print(f"  FPAS: {fpas_count} registros (esperado: 117)")
        
        if cnae_count == 2584:
            print("  ✓ CNAE: OK")
        else:
            print(f"  ⚠ CNAE: Diferença de {2584 - cnae_count} registros")
            
        if fpas_count == 117:
            print("  ✓ FPAS: OK")
        else:
            print(f"  ⚠ FPAS: Diferença de {117 - fpas_count} registros")
            
        print(f"{'='*60}")
        print("✓ Importação concluída!")
        
    except Exception as e:
        print(f"\nERRO durante importação: {e}")
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == '__main__':
    main()
