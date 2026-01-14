"""
Script para testar as melhorias do XML S-2501
Popula o banco com dados do exemplo e gera o XML
"""

from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import Session
import database
import models
from esocial.xml_generator import generate_s2501_xml


def criar_dados_exemplo(db: Session):
    """Cria dados de exemplo no banco conforme o arquivo anexo"""
    
    # Limpar dados anteriores (opcional)
    print("🧹 Limpando dados anteriores...")
    db.query(models.InfoCRContrib).delete()
    db.query(models.CalcTrib).delete()
    db.query(models.IdeAdv).delete()
    db.query(models.DespProcJud).delete()
    db.query(models.InfoRRA).delete()
    db.query(models.InfoIR).delete()
    db.query(models.InfoCRIRRF).delete()
    db.query(models.IdeTrab).delete()
    db.query(models.EvtContProc).delete()
    db.query(models.IdeProc).delete()
    db.query(models.IdeEmpregador).delete()
    db.commit()
    
    # 1. Criar Empregador
    print("👔 Criando empregador...")
    empregador = models.IdeEmpregador(
        tplnsc=1,
        nrinsc="95591723000119"  # Os primeiros 8: 95591723
    )
    db.add(empregador)
    db.commit()
    db.refresh(empregador)
    
    # 2. Criar Processo (IdeProc)
    print("⚖️ Criando processo...")
    processo = models.IdeProc(
        nrProc="0000389-04.2025.5.08.0117",
        tpProc=1
    )
    db.add(processo)
    db.commit()
    db.refresh(processo)
    
    # 3. Criar EvtContProc com perApurPgto e obs
    print("📋 Criando EvtContProc...")
    evt_cont_proc = models.EvtContProc(
        tpProc=1,
        nrProcTrab="0000389-04.2025.5.08.0117",
        perApurPgto="2025-12",
        obs="",  # Vazio conforme exemplo
        ide_empregador_id=empregador.id,
        ide_proc_id=processo.id
    )
    db.add(evt_cont_proc)
    db.commit()
    db.refresh(evt_cont_proc)
    
    # 4. Criar Trabalhador
    print("👤 Criando trabalhador...")
    trabalhador = models.IdeTrab(
        cpfTrab="80804799253",
        observacao=None,
        evt_cont_proc_id=evt_cont_proc.id
    )
    db.add(trabalhador)
    db.commit()
    db.refresh(trabalhador)
    
    # 5. Criar períodos de cálculo (calcTrib)
    print("📊 Criando períodos de cálculo...")
    periodos_data = [
        ("2024-07", 0, 431.24, [
            (108251, 32.34), (164651, 14.93), (113851, 86.25), (117051, 10.78),
            (117651, 0.86), (120051, 2.59), (121851, 6.47), (122151, 4.31)
        ]),
        ("2024-08", 0, 199.42, [
            (108251, 14.94), (164651, 6.90), (113851, 39.84), (117051, 4.98),
            (117651, 0.40), (120051, 1.20), (121851, 2.99), (122151, 1.99)
        ]),
        ("2024-09", 0, 721.47, [
            (108251, 54.11), (164651, 24.98), (113851, 144.29), (117051, 18.04),
            (117651, 1.44), (120051, 4.33), (121851, 10.82), (122151, 7.21)
        ]),
        ("2024-10", 0, 151.21, [
            (108251, 11.34), (164651, 5.23), (113851, 30.24), (117051, 3.78),
            (117651, 0.30), (120051, 0.91), (121851, 2.27), (122151, 1.51)
        ]),
        ("2024-11", 0, 620.63, [
            (108251, 46.55), (164651, 21.49), (113851, 124.13), (117051, 15.52),
            (117651, 1.24), (120051, 3.72), (121851, 9.31), (122151, 6.21)
        ]),
        ("2024-12", 173.56, 857.95, [
            (108251, 77.37), (164651, 35.71), (113851, 206.30), (117051, 25.79),
            (117651, 2.06), (120051, 6.19), (121851, 15.47), (122151, 10.32)
        ]),
        ("2025-01", 0, 881.13, [
            (108251, 66.08), (164651, 34.91), (113851, 176.23), (117051, 22.03),
            (117651, 1.76), (120051, 5.29), (121851, 13.22), (122151, 8.81)
        ]),
        ("2025-02", 0, 342.66, [
            (108251, 25.70), (164651, 13.58), (113851, 68.53), (117051, 8.57),
            (117651, 0.69), (120051, 2.06), (121851, 5.14), (122151, 3.43)
        ]),
        ("2025-03", 0, 392.27, [
            (108251, 29.42), (164651, 15.54), (113851, 78.45), (117051, 9.81),
            (117651, 0.78), (120051, 2.35), (121851, 5.88), (122151, 3.92)
        ]),
        ("2025-04", 360.47, 438.33, [
            (108251, 60.58), (164651, 32.00), (113851, 161.56), (117051, 20.20),
            (117651, 1.62), (120051, 4.85), (121851, 12.12), (122151, 8.08)
        ]),
    ]
    
    for per_ref, vr_bc_cp13, vr_bc_cp_mensal, cr_contribs in periodos_data:
        calc_trib = models.CalcTrib(
            perRef=per_ref,
            vrBcCp13=Decimal(str(vr_bc_cp13)),
            vrBcCpMensal=Decimal(str(vr_bc_cp_mensal)),
            ide_trab_id=trabalhador.id
        )
        db.add(calc_trib)
        db.commit()
        db.refresh(calc_trib)
        
        # Adicionar códigos de receita de contribuição
        for tp_cr, vr_cr in cr_contribs:
            info_cr = models.InfoCRContrib(
                tpCR=tp_cr,
                vrCR=Decimal(str(vr_cr)),
                calc_trib_id=calc_trib.id
            )
            db.add(info_cr)
        
        db.commit()
    
    # 6. Criar InfoCRIRRF
    print("💰 Criando InfoCRIRRF...")
    info_cr_irrf = models.InfoCRIRRF(
        tpCR=188951,
        vrCR=Decimal("0"),
        vrCR13=Decimal("0"),
        ide_trab_id=trabalhador.id
    )
    db.add(info_cr_irrf)
    db.commit()
    db.refresh(info_cr_irrf)
    
    # 7. Criar InfoIR
    print("📄 Criando InfoIR...")
    info_ir = models.InfoIR(
        vrJurosMora=Decimal("327.67"),
        vrJurosMora13=Decimal("19.58"),
        vrPrevOficial=Decimal("377.70"),
        vrPrevOficial13=Decimal("40.73"),
        vrRendTrib=Decimal("818.99"),
        info_crirrf_id=info_cr_irrf.id
    )
    db.add(info_ir)
    db.commit()
    
    # 8. Criar InfoRRA
    print("📝 Criando InfoRRA...")
    info_rra = models.InfoRRA(
        descRRA="ADNOT+HE (50% e 100%)+DSR+13º+Feriado e DSR",
        qtdMesesRRA=7,
        info_crirrf_id=info_cr_irrf.id
    )
    db.add(info_rra)
    db.commit()
    db.refresh(info_rra)
    
    # 9. Criar DespProcJud
    print("⚖️ Criando DespProcJud...")
    desp_proc_jud = models.DespProcJud(
        vlrDespCustas=Decimal("351.58"),
        vlrDespAdvogados=Decimal("0"),
        info_rra_id=info_rra.id
    )
    db.add(desp_proc_jud)
    db.commit()
    
    # 10. Criar IdeAdv (apenas se vlrDespAdvogados > 0)
    # Como é 0, não criamos neste exemplo
    # Mas mantendo o código para referência:
    if desp_proc_jud.vlrDespAdvogados and float(desp_proc_jud.vlrDespAdvogados) > 0:
        print("👨‍⚖️ Criando IdeAdv...")
        ide_adv = models.IdeAdv(
            tplnsc=2,  # CPF
            nrlnsc="40927316803",
            vlrAdv=Decimal("0"),
            info_rra_id=info_rra.id
        )
        db.add(ide_adv)
        db.commit()
    
    print("✅ Dados de exemplo criados com sucesso!")
    return trabalhador.cpfTrab, evt_cont_proc.nrProcTrab


def main():
    """Função principal"""
    print("🚀 Iniciando teste de melhorias do XML S-2501...\n")
    
    # Criar sessão do banco
    db = database.SessionLocal()
    
    try:
        # Criar dados de exemplo
        cpf_trab, processo = criar_dados_exemplo(db)
        
        print(f"\n📝 Gerando XML para:")
        print(f"   CPF: {cpf_trab}")
        print(f"   Processo: {processo}\n")
        
        # Gerar XML
        xml_string, dados_dict = generate_s2501_xml(cpf_trab, processo, db)
        
        print("✅ XML gerado com sucesso!")
        print(f"\n📊 Resumo:")
        print(f"   Evento ID: {dados_dict['evento_id']}")
        print(f"   CNPJ Empregador (8 dígitos): {dados_dict['cnpj_empregador']}")
        print(f"   Total de Períodos: {dados_dict['total_periodos']}")
        print(f"   Total CR IRRF: {dados_dict['total_cr_irrf']}")
        
        # Salvar XML em arquivo
        filename = f"S2501_{cpf_trab}_{processo.replace('/', '-')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_NOVO.xml"
        filepath = f"Repositorio_XML/{filename}"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(xml_string)
        
        print(f"\n💾 XML salvo em: {filepath}")
        print("\n" + "="*80)
        print("📄 Conteúdo do XML:")
        print("="*80)
        print(xml_string)
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
