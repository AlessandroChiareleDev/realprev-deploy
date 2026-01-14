"""
Script para criar dados de teste para geração de XML S-2501
"""
import sys
sys.path.append('.')

from database import SessionLocal
#import models
from . import models
from decimal import Decimal

def create_test_data():
    db = SessionLocal()
    
    try:
        # Verificar se já existe empregador
        empregador = db.query(models.IdeEmpregador).first()
        if not empregador:
            empregador = models.IdeEmpregador(
                tplnsc=1,
                nrinsc="95591723000119",  # CNPJ sem pontuação
                codCNAE="4930-2/02",
                natJur="204-6"
            )
            db.add(empregador)
            db.commit()
            print("✓ Empregador criado")
        else:
            print("✓ Empregador já existe")
        
        # Verificar se já existe processo
        processo = db.query(models.IdeProc).filter(
            models.IdeProc.nrProc == "1000348-86.2025.5.02.0052"
        ).first()
        
        if not processo:
            processo = models.IdeProc(
                nrProc="1000348-86.2025.5.02.0052",
                tpProc=1
            )
            db.add(processo)
            db.commit()
            print("✓ Processo criado")
        else:
            print("✓ Processo já existe")
        
        # Verificar se já existe trabalhador
        cpf_teste = "83833447915"
        trabalhador = db.query(models.IdeTrab).filter(
            models.IdeTrab.cpfTrab == cpf_teste
        ).first()
        
        if not trabalhador:
            # Criar evento primeiro
            evento = models.IdeEvento(
                indRetif=1,
                nrRecibo="",
                tpAmb=2,
                procEmi=1,
                verProc="1.0"
            )
            db.add(evento)
            db.commit()
            
            # Criar evt_cont_proc
            evt_cont_proc = models.EvtContProc(
                tpProc=1,
                nrProcTrab="1000348-86.2025.5.02.0052",
                perApurPgto="01/2025",
                ideSeqProc="1",
                ide_empregador_id=empregador.id,
                ide_proc_id=processo.id,
                ide_evento_id=evento.id
            )
            db.add(evt_cont_proc)
            db.commit()
            
            trabalhador = models.IdeTrab(
                cpfTrab=cpf_teste,
                observacao="Trabalhador de teste para XML S-2501",
                evt_cont_proc_id=evt_cont_proc.id
            )
            db.add(trabalhador)
            db.commit()
            print(f"✓ Trabalhador {cpf_teste} criado")
        else:
            print(f"✓ Trabalhador {cpf_teste} já existe")
        
        # Verificar se já existe período
        periodo_existente = db.query(models.CalcTrib).filter(
            models.CalcTrib.ide_trab_id == trabalhador.id
        ).first()
        
        if not periodo_existente:
            # Criar períodos de cálculo
            periodo1 = models.CalcTrib(
                perRef="01/2025",
                vrBcCpMensal=Decimal("1500.00"),
                vrBcCp13=Decimal("1000.00"),
                vrinss=Decimal("280.00"),
                vrinss13=Decimal("200.00"),
                ide_trab_id=trabalhador.id
            )
            db.add(periodo1)
            db.commit()
            
            # Adicionar código de receita de contribuição
            cr_contrib = models.InfoCRContrib(
                tpCR=113851,
                vrCR=Decimal("100.00"),
                descrRec="CP patronal a cargo da empresa",
                calc_trib_id=periodo1.id
            )
            db.add(cr_contrib)
            db.commit()
            print("✓ Período 01/2025 criado com código de receita")
            
            # Segundo período
            periodo2 = models.CalcTrib(
                perRef="02/2025",
                vrBcCpMensal=Decimal("1600.00"),
                vrBcCp13=Decimal("0.00"),
                vrinss=Decimal("300.00"),
                vrinss13=Decimal("0.00"),
                ide_trab_id=trabalhador.id
            )
            db.add(periodo2)
            db.commit()
            print("✓ Período 02/2025 criado")
        else:
            print("✓ Períodos já existem")
        
        # Verificar se já existe código de receita IRRF
        cr_irrf_existente = db.query(models.InfoCRIRRF).filter(
            models.InfoCRIRRF.ide_trab_id == trabalhador.id
        ).first()
        
        if not cr_irrf_existente:
            # Adicionar código de receita IRRF
            cr_irrf = models.InfoCRIRRF(
                tpCR=188951,
                vrCR=Decimal("1000.00"),
                vrCR13=Decimal("100.00"),
                ide_trab_id=trabalhador.id
            )
            db.add(cr_irrf)
            db.commit()
            print("✓ Código de receita IRRF criado")
        else:
            print("✓ Código de receita IRRF já existe")
        
        print("\n" + "="*50)
        print("✅ Dados de teste criados com sucesso!")
        print("="*50)
        print(f"CPF: {cpf_teste}")
        print(f"Processo: 1000348-86.2025.5.02.0052")
        print("\nPara testar, use o endpoint:")
        print(f"POST http://localhost:8001/api/esocial/s2501/generate")
        print(f"  cpf_trab: {cpf_teste}")
        print(f"  processo: 1000348-86.2025.5.02.0052")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_test_data()
