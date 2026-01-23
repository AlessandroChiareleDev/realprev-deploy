"""
Script para importar dados das tabelas CNAE e FPAS
Substitui todos os registros existentes pelos novos dados dos arquivos TXT
"""

import sys
import os
from datetime import datetime
from decimal import Decimal
import re

# Adicionar o diretório pai ao path para importar os módulos
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)
os.chdir(backend_dir)

from sqlalchemy import create_engine, text, Column, Integer, String, Date, DECIMAL, PrimaryKeyConstraint, UniqueConstraint
from sqlalchemy.orm import sessionmaker, declarative_base

# Configuração do banco de dados
DATABASE_URL = "sqlite:///./s2501.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Definir modelos localmente para evitar problemas de importação
class Cnae(Base):
    __tablename__ = 'cnae'
    codcnae = Column(String(7), nullable=False)
    cnae_org = Column(String(9))
    codfpas = Column(String(3), nullable=False)
    rat = Column(DECIMAL(5, 4), nullable=False)
    descr_ativ = Column(String(200))
    cod_terc = Column(String(4), nullable=False)  # Parte da PK
    op_simples = Column(String(3))
    mei = Column(String(3))
    tipo = Column(String(40))
    dtinicio = Column(Date, nullable=False)  # Parte da PK
    dtfim = Column(Date)
    
    __table_args__ = (
        PrimaryKeyConstraint('codcnae', 'codfpas', 'cod_terc', 'dtinicio', name='pk_cnae_fpas_terc_dtini'),
    )

class Fpas(Base):
    __tablename__ = 'fpas'
    id = Column(Integer, primary_key=True, autoincrement=True)
    codfpas = Column(String(3), nullable=False)
    tipo_contribuicao = Column(String(70), nullable=False)
    percentual = Column(DECIMAL(5, 4), nullable=False)
    cod_receita = Column(String(6), nullable=False)
    cod_terc = Column(String(4))
    ini_per = Column(Date)
    fim_per = Column(Date)
    coop = Column(String(1), nullable=False)
    ccp = Column(String(1), nullable=False)
    agro = Column(String(1), nullable=False)
    dtinicio = Column(Date)
    dtfim = Column(Date)

    __table_args__ = (
        UniqueConstraint('codfpas', 'tipo_contribuicao', 'percentual', 'cod_receita', 'cod_terc', 'coop',
                         'ccp', 'agro', name='uq_fpas_comp'),
    )


def parse_date(date_str):
    """Converte string de data para objeto date"""
    if not date_str:
        return None
    # Remove caracteres extras
    date_str = re.sub(r'[",\s]+', '', str(date_str)).strip()
    if not date_str:
        return None
    # Tratar string 'NULL' como None
    if date_str.upper() == 'NULL':
        return None
    try:
        return datetime.strptime(date_str, '%d/%m/%Y').date()
    except ValueError:
        try:
            return datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return None


def parse_decimal(value_str):
    """Converte string para Decimal"""
    if not value_str:
        return Decimal('0')
    # Remove aspas e caracteres extras
    value_str = re.sub(r'["\s]+', '', str(value_str)).strip()
    if not value_str:
        return Decimal('0')
    try:
        return Decimal(value_str)
    except:
        return Decimal('0')


def clean_string(value):
    """Limpa string removendo aspas e espaços extras"""
    if value is None:
        return None
    result = re.sub(r'^["\s]+|["\s,]+$', '', str(value)).strip()
    return result if result else None


def parse_cnae_line(linha):
    """
    Parser específico para o formato do arquivo CNAE.txt
    O arquivo tem formato problemático com aspas duplas extras no final
    Exemplo: "Rural CCP"",01/01/2013",""
    """
    # Primeiro, limpar a linha
    linha = linha.strip()
    if not linha:
        return None
    
    # O problema é que o arquivo tem "valor"",data","" no final
    # Precisamos corrigir "" para ","
    # Substituir "", por "," (quando "" está no meio, separando campos)
    linha = re.sub(r'"",', '","', linha)
    
    # Dividir por vírgula, considerando campos entre aspas
    campos = []
    campo_atual = ''
    dentro_aspas = False
    
    for char in linha:
        if char == '"':
            dentro_aspas = not dentro_aspas
        elif char == ',' and not dentro_aspas:
            campos.append(campo_atual.strip().strip('"'))
            campo_atual = ''
        else:
            campo_atual += char
    campos.append(campo_atual.strip().strip('"'))  # Último campo
    
    if len(campos) < 6:  # Mínimo necessário
        return None
    
    # Preencher campos faltantes
    while len(campos) < 11:
        campos.append('')
    
    return {
        'codcnae': campos[0] if campos[0] else None,
        'cnae_org': campos[1] if campos[1] else None,
        'codfpas': campos[2] if campos[2] else None,
        'rat': campos[3] if campos[3] else '0',
        'descr_ativ': campos[4] if campos[4] else None,
        'cod_terc': campos[5] if campos[5] else None,
        'op_simples': campos[6] if len(campos) > 6 and campos[6] else None,
        'mei': campos[7] if len(campos) > 7 and campos[7] else None,
        'tipo': campos[8] if len(campos) > 8 and campos[8] else None,
        'dtinicio': campos[9] if len(campos) > 9 and campos[9] else None,
        'dtfim': campos[10] if len(campos) > 10 and campos[10] else None,
    }


def parse_fpas_line(linha):
    """
    Parser específico para o formato do arquivo fpas.txt
    """
    linha = linha.strip()
    if not linha:
        return None
    
    # Dividir por vírgula, considerando campos entre aspas
    campos = []
    campo_atual = ''
    dentro_aspas = False
    
    for char in linha:
        if char == '"':
            dentro_aspas = not dentro_aspas
        elif char == ',' and not dentro_aspas:
            campos.append(campo_atual.strip().strip('"'))
            campo_atual = ''
        else:
            campo_atual += char
    campos.append(campo_atual.strip().strip('"'))  # Último campo
    
    # Preencher campos faltantes
    while len(campos) < 12:
        campos.append('')
    
    return {
        'codfpas': campos[0] if campos[0] else None,
        'tipo_contribuicao': campos[1] if campos[1] else None,
        'percentual': campos[2] if campos[2] else '0',
        'cod_receita': campos[3] if campos[3] else None,
        'cod_terc': campos[4] if campos[4] else None,
        'ini_per': campos[5] if campos[5] else None,
        'fim_per': campos[6] if campos[6] else None,
        'coop': campos[7] if campos[7] else 'N',
        'ccp': campos[8] if campos[8] else 'N',
        'agro': campos[9] if campos[9] else 'N',
        'dtinicio': campos[10] if campos[10] else None,
        'dtfim': campos[11] if campos[11] else None,
    }


def importar_cnae(session, arquivo_path):
    """Importa dados da tabela CNAE"""
    print("\n" + "="*60)
    print("📥 IMPORTANDO TABELA CNAE")
    print("="*60)
    
    # Limpar tabela existente
    print("  🗑️  Removendo registros existentes...")
    session.execute(text("DELETE FROM cnae"))
    session.commit()
    print("  ✅ Tabela CNAE limpa")
    
    # Ler arquivo
    registros = []
    erros = 0
    duplicados = set()
    
    with open(arquivo_path, 'r', encoding='utf-8') as f:
        linhas = f.readlines()
    
    print(f"  📄 Lidas {len(linhas)} linhas do arquivo")
    
    # Pular cabeçalho
    for i, linha in enumerate(linhas[1:], start=2):
        try:
            dados = parse_cnae_line(linha)
            
            if not dados:
                continue
            
            # Validar campos obrigatórios
            if not dados['codcnae'] or not dados['codfpas'] or not dados['cod_terc']:
                erros += 1
                continue
            
            # Verificar duplicatas (chave: codcnae + codfpas + cod_terc)
            chave = f"{dados['codcnae']}_{dados['codfpas']}_{dados['cod_terc']}"
            if chave in duplicados:
                continue
            duplicados.add(chave)
            
            # Garantir que dtinicio tenha valor (padrão: 01/01/2013)
            dtinicio = parse_date(dados['dtinicio'])
            if not dtinicio:
                dtinicio = datetime(2013, 1, 1).date()
            
            cnae = Cnae(
                codcnae=dados['codcnae'],
                cnae_org=dados['cnae_org'],
                codfpas=dados['codfpas'],
                rat=parse_decimal(dados['rat']),
                descr_ativ=dados['descr_ativ'],
                cod_terc=dados['cod_terc'],
                op_simples=dados['op_simples'],
                mei=dados['mei'],
                tipo=dados['tipo'],
                dtinicio=dtinicio,
                dtfim=parse_date(dados['dtfim'])
            )
            registros.append(cnae)
            
        except Exception as e:
            erros += 1
            if erros <= 5:
                print(f"  ⚠️ Erro na linha {i}: {e}")
    
    # Inserir registros
    print(f"  📝 Inserindo {len(registros)} registros...")
    session.bulk_save_objects(registros)
    session.commit()
    
    print(f"  ✅ {len(registros)} registros importados com sucesso!")
    if erros > 0:
        print(f"  ⚠️ {erros} linhas com erros/incompletas foram ignoradas")
    
    return len(registros)


def importar_fpas(session, arquivo_path):
    """Importa dados da tabela FPAS"""
    print("\n" + "="*60)
    print("📥 IMPORTANDO TABELA FPAS")
    print("="*60)
    
    # Limpar tabela existente
    print("  🗑️  Removendo registros existentes...")
    session.execute(text("DELETE FROM fpas"))
    session.commit()
    print("  ✅ Tabela FPAS limpa")
    
    # Ler arquivo
    registros = []
    erros = 0
    
    with open(arquivo_path, 'r', encoding='utf-8') as f:
        linhas = f.readlines()
    
    print(f"  📄 Lidas {len(linhas)} linhas do arquivo")
    
    # Pular cabeçalho
    for i, linha in enumerate(linhas[1:], start=2):
        try:
            dados = parse_fpas_line(linha)
            
            if not dados:
                continue
            
            # Validar campos obrigatórios
            if not dados['codfpas'] or not dados['tipo_contribuicao']:
                erros += 1
                continue
            
            dtinicio_val = parse_date(dados['dtinicio']) or datetime(2013, 1, 1).date()
            
            fpas = Fpas(
                codfpas=dados['codfpas'],
                tipo_contribuicao=dados['tipo_contribuicao'],
                percentual=parse_decimal(dados['percentual']),
                cod_receita=dados['cod_receita'] or '000000',
                cod_terc=dados['cod_terc'],
                ini_per=parse_date(dados['ini_per']),
                fim_per=parse_date(dados['fim_per']),
                coop=dados['coop'] or 'N',
                ccp=dados['ccp'] or 'N',
                agro=dados['agro'] or 'N',
                dtinicio=dtinicio_val,
                dtfim=parse_date(dados['dtfim'])
            )
            registros.append(fpas)
            
        except Exception as e:
            erros += 1
            if erros <= 5:
                print(f"  ⚠️ Erro na linha {i}: {e}")
    
    # Inserir registros
    print(f"  📝 Inserindo {len(registros)} registros...")
    session.bulk_save_objects(registros)
    session.commit()
    
    print(f"  ✅ {len(registros)} registros importados com sucesso!")
    if erros > 0:
        print(f"  ⚠️ {erros} linhas com erros foram ignoradas")
    
    return len(registros)


def recriar_tabelas():
    """Recria as tabelas CNAE e FPAS com a nova estrutura"""
    print("\n" + "="*60)
    print("🔧 RECRIANDO ESTRUTURA DAS TABELAS")
    print("="*60)
    
    # Drop das tabelas existentes
    try:
        with engine.connect() as conn:
            conn.execute(text("DROP TABLE IF EXISTS cnae"))
            conn.execute(text("DROP TABLE IF EXISTS fpas"))
            conn.commit()
        print("  ✅ Tabelas antigas removidas")
    except Exception as e:
        print(f"  ⚠️ Aviso ao remover tabelas: {e}")
    
    # Criar tabelas com nova estrutura
    Cnae.__table__.create(engine, checkfirst=True)
    Fpas.__table__.create(engine, checkfirst=True)
    print("  ✅ Novas tabelas criadas com sucesso")


def main():
    """Função principal"""
    print("\n" + "="*60)
    print("🚀 IMPORTAÇÃO DE DADOS CNAE E FPAS")
    print("="*60)
    print(f"📅 Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    # Caminhos dos arquivos
    dir_imports = os.path.dirname(os.path.abspath(__file__))
    arquivo_cnae = os.path.join(dir_imports, 'CNAE.txt')
    arquivo_fpas = os.path.join(dir_imports, 'fpas.txt')
    
    # Verificar arquivos
    if not os.path.exists(arquivo_cnae):
        print(f"❌ Arquivo não encontrado: {arquivo_cnae}")
        return
    
    if not os.path.exists(arquivo_fpas):
        print(f"❌ Arquivo não encontrado: {arquivo_fpas}")
        return
    
    print(f"\n📁 Arquivos de origem:")
    print(f"   - CNAE: {arquivo_cnae}")
    print(f"   - FPAS: {arquivo_fpas}")
    
    # Recriar tabelas com nova estrutura
    recriar_tabelas()
    
    # Criar sessão
    session = SessionLocal()
    
    try:
        # Importar dados
        total_cnae = importar_cnae(session, arquivo_cnae)
        total_fpas = importar_fpas(session, arquivo_fpas)
        
        print("\n" + "="*60)
        print("✅ IMPORTAÇÃO CONCLUÍDA COM SUCESSO!")
        print("="*60)
        print(f"   📊 Total CNAE: {total_cnae} registros")
        print(f"   📊 Total FPAS: {total_fpas} registros")
        print("="*60 + "\n")
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Erro durante a importação: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
