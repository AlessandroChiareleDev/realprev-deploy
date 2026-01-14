"""
Teste de geração XML S-2501 com todos os novos campos incluídos
Data: 07/01/2026
"""

import sys
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
from esocial.xml_generator import generate_s2501_xml

def criar_dados_teste_completo(db: Session):
    """Cria dados de teste incluindo TODOS os novos campos"""
    
    # Limpar dados anteriores do teste
    cpf_teste = "12345678901"
    processo_teste = "0001234-56.2025.5.09.0001"
    
    # Remover dados anteriores se existirem
    trab_antigo = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cpf_teste).first()
    if trab_antigo:
        db.delete(trab_antigo)
        db.commit()
    
    # 1. Criar Empregador
    empregador = db.query(models.IdeEmpregador).first()
    if not empregador:
        empregador = models.IdeEmpregador(
            tplnsc=1,
            nrinsc="12345678000199"
        )
        db.add(empregador)
        db.commit()
    
    # 2. Criar IdeEvento
    ide_evento = models.IdeEvento(
        indRetif=1,
        tpAmb=2,
        procEmi=1,
        verProc="1.0"
    )
    db.add(ide_evento)
    db.commit()
    
    # 3. Criar IdeProc
    ide_proc = models.IdeProc(
        nrProc=processo_teste,
        tpProc=2
    )
    db.add(ide_proc)
    db.commit()
    
    # 4. Criar EvtContProc
    evt_cont_proc = models.EvtContProc(
        tpProc=2,
        nrProcTrab=processo_teste,
        perApurPgto="2025-12",
        obs="Teste com todos os campos do S-2501",
        ide_empregador_id=empregador.id,
        ide_proc_id=ide_proc.id,
        ide_evento_id=ide_evento.id
    )
    db.add(evt_cont_proc)
    db.commit()
    
    # 5. Criar IdeTrab
    ide_trab = models.IdeTrab(
        cpfTrab=cpf_teste,
        observacao="Trabalhador teste completo",
        evt_cont_proc_id=evt_cont_proc.id
    )
    db.add(ide_trab)
    db.commit()
    
    # 6. Criar CalcTrib e InfoCRContrib
    calc_trib = models.CalcTrib(
        perRef="2025-01",
        vrBcCpMensal=Decimal("5000.00"),
        vrBcCp13=Decimal("0.00"),
        vrinss=Decimal("550.00"),
        vrinss13=Decimal("0.00"),
        ide_trab_id=ide_trab.id
    )
    db.add(calc_trib)
    db.commit()
    
    # Códigos de receita de contribuição
    cr_contrib_1 = models.InfoCRContrib(
        tpCR=108251,
        vrCR=Decimal("400.00"),
        calc_trib_id=calc_trib.id
    )
    cr_contrib_2 = models.InfoCRContrib(
        tpCR=113851,
        vrCR=Decimal("150.00"),
        calc_trib_id=calc_trib.id
    )
    db.add_all([cr_contrib_1, cr_contrib_2])
    db.commit()
    
    # 7. Criar InfoCRIRRF
    info_cr_irrf = models.InfoCRIRRF(
        tpCR=188951,
        vrCR=Decimal("250.00"),
        vrCR13=Decimal("0.00"),
        ide_trab_id=ide_trab.id
    )
    db.add(info_cr_irrf)
    db.commit()
    
    # 8. Criar InfoIR
    info_ir = models.InfoIR(
        vrRendTrib=Decimal("5000.00"),
        vrRendTrib13=Decimal("0.00"),
        vrJurosMora=Decimal("50.00"),
        vrJurosMora13=Decimal("0.00"),
        vrPrevOficial=Decimal("400.00"),
        vrPrevOficial13=Decimal("0.00"),
        vrRendIsen65=Decimal("100.00"),
        vrRendIsen65Dec=Decimal("50.00"),
        info_crirrf_id=info_cr_irrf.id
    )
    db.add(info_ir)
    db.commit()
    
    # 9. ✨ NOVO: Criar RendIsen0561
    rend_isen = models.RendIsen0561(
        vlrDiarias=Decimal("200.00"),
        vlrAjudaCusto=Decimal("150.00"),
        vlrindResContrato=Decimal("1000.00"),
        vlrAbonoPec=Decimal("500.00"),
        vlrAuxMoradia=Decimal("800.00"),
        info_ir_id=info_ir.id
    )
    db.add(rend_isen)
    db.commit()
    
    # 10. Criar InfoRRA e dependências
    info_rra = models.InfoRRA(
        descRRA="Rendimentos recebidos acumuladamente",
        qtdMesesRRA=24,
        info_crirrf_id=info_cr_irrf.id
    )
    db.add(info_rra)
    db.commit()
    
    desp_proc_jud = models.DespProcJud(
        vlrDespCustas=Decimal("300.00"),
        vlrDespAdvogados=Decimal("2000.00"),
        info_rra_id=info_rra.id
    )
    db.add(desp_proc_jud)
    db.commit()
    
    ide_adv = models.IdeAdv(
        tplnsc=1,
        nrlnsc="123.456.789-00",  # CPF formatado que deve ser limpo
        vlrAdv=Decimal("2000.00"),
        info_rra_id=info_rra.id
    )
    db.add(ide_adv)
    db.commit()
    
    # 11. ✨ NOVO: Criar DedDepen
    ded_depen = models.DedDepen(
        tpRend=11,
        cpfDep="987.654.321-00",  # CPF formatado que deve ser limpo
        vlrDeducao=Decimal("189.59"),
        info_crirrf_id=info_cr_irrf.id
    )
    db.add(ded_depen)
    db.commit()
    
    # 12. ✨ NOVO: Criar PenAlim
    pen_alim = models.PenAlim(
        tpRend=11,
        cpfDep="111.222.333-44",  # CPF formatado que deve ser limpo
        vlrPensao=Decimal("500.00"),
        info_crirrf_id=info_cr_irrf.id
    )
    db.add(pen_alim)
    db.commit()
    
    # 13. ✨ NOVO: Criar InfoProcRet e InfoValores
    info_proc_ret = models.InfoProcRet(
        tpProcRet=1,
        nrProcRet="1234567890123456789",
        codSusp="12345678901234",
        info_crirrf_id=info_cr_irrf.id
    )
    db.add(info_proc_ret)
    db.commit()
    
    info_valores = models.InfoValores(
        indApuracao=1,
        vlrNRetido=Decimal("100.00"),
        vlrDepJud=Decimal("50.00"),
        vlrCmpAnoCal=Decimal("200.00"),
        vlrCmpAnoAnt=Decimal("150.00"),
        vlrRendSusp=Decimal("300.00"),
        info_proc_ret_id=info_proc_ret.id
    )
    db.add(info_valores)
    db.commit()
    
    # 14. ✨ NOVO: Criar DedSusp e BenefPen
    ded_susp = models.DedSusp(
        indTpDeducao=1,
        vlrDedSusp=Decimal("50.00"),
        info_valores_id=info_valores.id
    )
    db.add(ded_susp)
    db.commit()
    
    benef_pen = models.BenefPen(
        cpfDep="555.666.777-88",  # CPF formatado que deve ser limpo
        vlrDepenSusp=Decimal("30.00"),
        ded_susp_id=ded_susp.id
    )
    db.add(benef_pen)
    db.commit()
    
    # 15. ✨ NOVO: Criar InfoIRComplem e InfoDep
    info_ir_complem = models.InfoIRComplem(
        dtLaudo=date(2024, 6, 15),
        ide_trab_id=ide_trab.id
    )
    db.add(info_ir_complem)
    db.commit()
    
    info_dep_1 = models.InfoDep(
        cpfDep="222.333.444-55",  # CPF formatado que deve ser limpo
        dtNascto=date(2010, 5, 20),
        nome="João Silva Dependente",
        depIRRF="S",
        tpDep="01",
        descrDep="Filho menor de idade",
        info_ir_complem_id=info_ir_complem.id
    )
    info_dep_2 = models.InfoDep(
        cpfDep="333.444.555-66",  # CPF formatado que deve ser limpo
        dtNascto=date(2015, 8, 10),
        nome="Maria Silva Dependente",
        depIRRF="S",
        tpDep="01",
        descrDep="Filha menor de idade",
        info_ir_complem_id=info_ir_complem.id
    )
    db.add_all([info_dep_1, info_dep_2])
    db.commit()
    
    print("✅ Dados de teste completo criados com sucesso!")
    return cpf_teste, processo_teste


def testar_geracao_xml():
    """Testa a geração do XML S-2501 com todos os novos campos"""
    
    db = SessionLocal()
    
    try:
        print("\n" + "="*80)
        print("🧪 TESTE: Geração XML S-2501 com TODOS os novos campos")
        print("="*80 + "\n")
        
        # Criar dados de teste
        cpf_teste, processo_teste = criar_dados_teste_completo(db)
        
        # Gerar XML
        print("\n📝 Gerando XML S-2501...")
        xml_string, dados_dict = generate_s2501_xml(
            cpf_trab=cpf_teste,
            processo=processo_teste,
            db=db,
            ind_retif="1",
            nr_recibo=""
        )
        
        print("\n✅ XML gerado com sucesso!\n")
        print("📊 Resumo dos dados:")
        print(f"   - Evento ID: {dados_dict['evento_id']}")
        print(f"   - CPF Trabalhador: {dados_dict['cpf_trabalhador']}")
        print(f"   - CNPJ Empregador: {dados_dict['cnpj_empregador']}")
        print(f"   - Processo: {dados_dict['processo']}")
        print(f"   - Total de períodos: {dados_dict['total_periodos']}")
        print(f"   - Total CR IRRF: {dados_dict['total_cr_irrf']}")
        
        # Salvar XML em arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"S2501_TESTE_COMPLETO_{timestamp}.xml"
        filepath = f"Repositorio_XML/{filename}"
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(xml_string)
        
        print(f"\n💾 XML salvo em: {filepath}")
        
        # Verificar campos no XML
        print("\n🔍 Verificando presença dos novos campos no XML:")
        verificacoes = {
            "ideAdv com CPF sem formatação": 'nrInsc="12345678900"' in xml_string,
            "rendIsen0561": "<rendIsen0561" in xml_string,
            "dedDepen": "<dedDepen" in xml_string,
            "penAlim": "<penAlim" in xml_string,
            "infoProcRet": "<infoProcRet" in xml_string,
            "infoValores": "<infoValores" in xml_string,
            "dedSusp": "<dedSusp" in xml_string,
            "benefPen": "<benefPen" in xml_string,
            "infoIRComplem": "<infoIRComplem" in xml_string,
            "infoDep": "<infoDep" in xml_string,
            "CPF dependente sem formatação": 'cpfDep="98765432100"' in xml_string,
            "dtLaudo": 'dtLaudo="2024-06-15"' in xml_string
        }
        
        todos_ok = True
        for campo, presente in verificacoes.items():
            status = "✅" if presente else "❌"
            print(f"   {status} {campo}")
            if not presente:
                todos_ok = False
        
        # Exibir parte do XML
        print("\n📄 Trecho do XML gerado:")
        print("-" * 80)
        linhas = xml_string.split('\n')
        for i, linha in enumerate(linhas[:50]):  # Primeiras 50 linhas
            print(linha)
        if len(linhas) > 50:
            print(f"\n... (mais {len(linhas) - 50} linhas) ...\n")
        print("-" * 80)
        
        if todos_ok:
            print("\n✅ TESTE PASSOU! Todos os novos campos foram incluídos no XML.")
        else:
            print("\n⚠️ ATENÇÃO! Alguns campos não foram encontrados no XML.")
        
        return xml_string, todos_ok
        
    except Exception as e:
        print(f"\n❌ ERRO durante o teste: {str(e)}")
        import traceback
        traceback.print_exc()
        return None, False
        
    finally:
        db.close()


if __name__ == "__main__":
    xml, sucesso = testar_geracao_xml()
    
    if sucesso:
        print("\n🎉 Teste concluído com sucesso!")
        sys.exit(0)
    else:
        print("\n❌ Teste falhou!")
        sys.exit(1)
