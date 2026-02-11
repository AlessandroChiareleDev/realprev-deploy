"""
Teste completo de geração de relatório com nomes
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from database import SessionLocal
from models import CalcAuto100Correc
from services.relatorio_pdf_service import gerar_relatorio_pdf
from services.relatorio_csv_service import gerar_relatorio_csv
from services.relatorio_excel_service import gerar_relatorio_excel

def testar_relatorios():
    db = SessionLocal()
    
    try:
        # Buscar último cálculo
        calc = db.query(CalcAuto100Correc).order_by(CalcAuto100Correc.id.desc()).first()
        
        if not calc:
            print("❌ Nenhum cálculo encontrado")
            return
        
        print(f"📊 Testando relatórios para:")
        print(f"   Processo ID: {calc.evt_cont_proc_id}")
        print(f"   CPF: {calc.cpf}")
        print()
        
        # Testar PDF
        print("📄 Gerando PDF...")
        try:
            pdf_bytes = gerar_relatorio_pdf(db, calc.evt_cont_proc_id)
            print(f"✅ PDF gerado: {len(pdf_bytes)} bytes")
        except Exception as e:
            print(f"❌ Erro PDF: {e}")
        print()
        
        # Testar CSV
        print("📝 Gerando CSV...")
        try:
            csv_content = gerar_relatorio_csv(db, calc.evt_cont_proc_id)
            # Extrair cabeçalho com nomes
            lines = csv_content.split('\n')
            for line in lines[:10]:
                if 'Razão Social' in line or 'Nome:' in line or 'CNPJ' in line or 'CPF' in line:
                    print(f"   {line}")
            print(f"✅ CSV gerado: {len(csv_content)} caracteres")
        except Exception as e:
            print(f"❌ Erro CSV: {e}")
        print()
        
        # Testar Excel
        print("📊 Gerando Excel...")
        try:
            excel_bytes = gerar_relatorio_excel(db, calc.evt_cont_proc_id)
            print(f"✅ Excel gerado: {len(excel_bytes)} bytes")
        except Exception as e:
            print(f"❌ Erro Excel: {e}")
    
    finally:
        db.close()

if __name__ == '__main__':
    testar_relatorios()
