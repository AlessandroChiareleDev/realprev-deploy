"""
Teste completo de processamento do retorno S-5501
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal
import models
import glob

CPF_TRAB = "80804799253"
PROCESSO = "0000389-04.2025.5.08.0117"

def main():
    db = SessionLocal()
    
    try:
        print("="*70)
        print("TESTE DE PROCESSAMENTO S-5501")
        print("="*70)
        
        # 1. Buscar registro do ReposWebService
        record = db.query(models.ReposWebService).filter(
            models.ReposWebService.cpfTrab == CPF_TRAB,
            models.ReposWebService.processo == PROCESSO
        ).order_by(models.ReposWebService.dtenvio.desc()).first()
        
        if not record:
            print("\n❌ Registro não encontrado no ReposWebService")
            return
        
        print(f"\n📄 Registro encontrado:")
        print(f"   ID: {record.id}")
        print(f"   CPF: {record.cpfTrab}")
        print(f"   Processo: {record.processo}")
        print(f"   XML: {record.xml_path}")
        
        # 2. Procurar arquivo S-5501
        xml_dir = "Repositorio_XML"
        base_name = record.xml_path.replace('.xml', '').replace('_ASSINADO', '') if record.xml_path else ''
        retorno_pattern = os.path.join(xml_dir, f"{base_name}_RETORNO_S5501_*.xml")
        retorno_files = glob.glob(retorno_pattern)
        
        if not retorno_files:
            print(f"\n⚠️  Arquivo S-5501 não encontrado")
            print(f"   Padrão procurado: {retorno_pattern}")
            return
        
        retorno_file = max(retorno_files, key=os.path.getctime)
        print(f"\n📥 Arquivo S-5501 encontrado:")
        print(f"   {os.path.basename(retorno_file)}")
        
        # 3. Parsear XML
        from esocial.s5501_parser import S5501Parser
        
        with open(retorno_file, 'r', encoding='utf-8') as f:
            xml_content = f.read()
        
        parser = S5501Parser(xml_content)
        dados = parser.parse()
        resumo = parser.get_resumo()
        
        print(f"\n📊 Dados extraídos:")
        print(f"   Recibo base: {resumo['nr_rec_arq_base']}")
        print(f"   Processo: {resumo['nr_proc_trab']}")
        print(f"   Período apuração: {resumo['per_apur']}")
        print(f"   Total períodos: {resumo['total_periodos']}")
        print(f"   Total contribuições: {resumo['total_contribuicoes']}")
        print(f"   Total IRRF: {resumo['total_irrf']}")
        print(f"   Valor contrib: R$ {resumo['valor_total_contrib']:.2f}")
        print(f"   Valor IRRF: R$ {resumo['valor_total_irrf']:.2f}")
        print(f"   Valor total: R$ {resumo['valor_total_geral']:.2f}")
        
        # 4. Verificar se já existe retorno processado
        retorno_existente = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.repos_webservice_id == record.id
        ).first()
        
        if retorno_existente:
            print(f"\n⚠️  Retorno já processado anteriormente (ID: {retorno_existente.id})")
            print(f"   Será deletado e reprocessado...")
            db.delete(retorno_existente)
            db.commit()
        
        # 5. Salvar no banco
        print(f"\n💾 Salvando no banco de dados...")
        
        novo_retorno = models.RetornoS5501(
            repos_webservice_id=record.id,
            nr_rec_arq_base=resumo['nr_rec_arq_base'],
            tp_insc=dados['ide_empregador']['tp_insc'],
            nr_insc=dados['ide_empregador']['nr_insc'],
            nr_proc_trab=resumo['nr_proc_trab'],
            per_apur=resumo['per_apur'],
            total_periodos=resumo['total_periodos'],
            total_contribuicoes=resumo['total_contribuicoes'],
            total_irrf=resumo['total_irrf'],
            valor_total_contrib=resumo['valor_total_contrib'],
            valor_total_irrf=resumo['valor_total_irrf'],
            valor_total_geral=resumo['valor_total_geral'],
            xml_path=os.path.basename(retorno_file)
        )
        
        db.add(novo_retorno)
        db.flush()
        
        print(f"   ✓ Retorno principal salvo (ID: {novo_retorno.id})")
        
        # Salvar tributos
        total_contrib_salvas = 0
        total_irrf_salvo = 0
        
        for info_trib in dados['ide_proc']['info_tributos']:
            tributo = models.RetornoS5501Tributo(
                retorno_s5501_id=novo_retorno.id,
                per_ref=info_trib['per_ref']
            )
            db.add(tributo)
            db.flush()
            
            # Contribuições
            for contrib in info_trib['info_cr_contrib']:
                db_contrib = models.RetornoS5501Contrib(
                    tributo_id=tributo.id,
                    tp_cr=contrib['tp_cr'],
                    vr_cr=float(contrib['vr_cr'])
                )
                db.add(db_contrib)
                total_contrib_salvas += 1
            
            # IRRF
            for irrf in info_trib['info_cr_irrf']:
                db_irrf = models.RetornoS5501IRRF(
                    tributo_id=tributo.id,
                    tp_cr=irrf['tp_cr'],
                    vr_cr=float(irrf['vr_cr'])
                )
                db.add(db_irrf)
                total_irrf_salvo += 1
        
        db.commit()
        db.refresh(novo_retorno)
        
        print(f"   ✓ {len(dados['ide_proc']['info_tributos'])} períodos salvos")
        print(f"   ✓ {total_contrib_salvas} contribuições salvas")
        print(f"   ✓ {total_irrf_salvo} IRRF salvos")
        
        # 6. Verificar dados salvos
        print(f"\n🔍 Verificando dados no banco...")
        
        retorno_verificado = db.query(models.RetornoS5501).filter(
            models.RetornoS5501.id == novo_retorno.id
        ).first()
        
        total_tributos_db = len(retorno_verificado.tributos)
        total_contrib_db = sum(len(t.contribuicoes) for t in retorno_verificado.tributos)
        total_irrf_db = sum(len(t.irrf) for t in retorno_verificado.tributos)
        
        print(f"   Tributos: {total_tributos_db}")
        print(f"   Contribuições: {total_contrib_db}")
        print(f"   IRRF: {total_irrf_db}")
        
        # Resultado
        print("\n" + "="*70)
        print("✅ TESTE CONCLUÍDO COM SUCESSO!")
        print(f"   Retorno S-5501 ID: {novo_retorno.id}")
        print(f"   Arquivo: {novo_retorno.xml_path}")
        print(f"   Valor total: R$ {float(novo_retorno.valor_total_geral):.2f}")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ ERRO: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    
    finally:
        db.close()

if __name__ == "__main__":
    main()
