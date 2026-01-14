"""
Script para deletar TODOS os registros do ReposWebService
CUIDADO: Isso vai limpar completamente o banco de dados!
"""
from database import SessionLocal
import models

def limpar_tudo():
    db = SessionLocal()
    try:
        # Contar registros antes
        total_repos = db.query(models.ReposWebService).count()
        total_s5501 = db.query(models.RetornoS5501).count()
        
        print(f"\n📊 Estado atual do banco:")
        print(f"   - {total_repos} registro(s) em ReposWebService")
        print(f"   - {total_s5501} registro(s) em RetornoS5501")
        
        if total_repos == 0 and total_s5501 == 0:
            print("\n✅ Banco já está vazio!")
            return
        
        print(f"\n⚠️  ATENÇÃO: Você vai deletar TUDO!")
        confirmacao = input("Digite 'SIM' para confirmar: ")
        
        if confirmacao.upper() != 'SIM':
            print("\n❌ Operação cancelada.")
            return
        
        # Deletar todos S5501 primeiro (chave estrangeira)
        print("\n🗑️  Deletando RetornoS5501...")
        db.query(models.RetornoS5501Contrib).delete()
        db.query(models.RetornoS5501IRRF).delete()
        db.query(models.RetornoS5501Tributo).delete()
        s5501_deletados = db.query(models.RetornoS5501).delete()
        
        # Deletar todos ReposWebService
        print("🗑️  Deletando ReposWebService...")
        repos_deletados = db.query(models.ReposWebService).delete()
        
        db.commit()
        
        print(f"\n✅ Sucesso! Banco limpo:")
        print(f"   - {s5501_deletados} retorno(s) S5501 deletado(s)")
        print(f"   - {repos_deletados} registro(s) ReposWebService deletado(s)")
        print("\n🎉 Banco zerado! Pronto para começar do zero.")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Erro: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("="*60)
    print("🗑️  LIMPEZA COMPLETA DO BANCO DE DADOS")
    print("="*60)
    limpar_tudo()

