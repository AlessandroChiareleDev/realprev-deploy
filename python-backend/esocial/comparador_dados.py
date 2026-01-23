"""
Comparador de dados para detecção de alterações em retificações S-2501
"""
from sqlalchemy.orm import Session
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import models
from decimal import Decimal
from lxml import etree
import os


def comparar_dados_s2501(cpf_trab: str, processo: str, db: Session, xml_anterior_path: str = None) -> dict:
    """
    Compara dados atuais do banco com o último envio bem-sucedido
    
    Args:
        cpf_trab: CPF do trabalhador
        processo: Número do processo
        db: Sessão do banco de dados
        xml_anterior_path: Caminho do XML anterior (opcional)
        
    Returns:
        dict com informações sobre alterações:
        {
            'tem_alteracoes': bool,
            'diferencas': list,
            'resumo': str,
            'detalhes': dict
        }
    """
    
    # Buscar último envio com sucesso
    ultimo_envio = db.query(models.ReposWebService).filter(
        models.ReposWebService.cpfTrab == cpf_trab,
        models.ReposWebService.processo == processo,
        models.ReposWebService.status == 'S'
    ).order_by(models.ReposWebService.dtenvio.desc()).first()
    
    if not ultimo_envio:
        return {
            'tem_alteracoes': True,
            'diferencas': ['Primeiro envio - não há dados anteriores'],
            'resumo': 'Primeiro envio (não há dados anteriores para comparar)',
            'detalhes': {
                'periodos_count': 0,
                'irrf_count': 0,
                'ultimo_envio': 'N/A'
            }
        }
    
    # Buscar dados atuais do trabalhador
    trabalhador = db.query(models.IdeTrab).filter(
        models.IdeTrab.cpfTrab == cpf_trab
    ).first()
    
    if not trabalhador:
        raise ValueError(f"Trabalhador {cpf_trab} não encontrado")
    
    # Extrair dados do XML anterior se disponível
    dados_anteriores = None
    if xml_anterior_path and os.path.exists(xml_anterior_path):
        dados_anteriores = extrair_dados_xml(xml_anterior_path)
    
    # Se não conseguiu extrair dados do XML, retornar como "tem alterações"
    if not dados_anteriores:
        periodos_atuais = db.query(models.CalcTrib).filter(
            models.CalcTrib.ide_trab_id == trabalhador.id
        ).count()
        
        irrf_atuais = db.query(models.InfoCRIRRF).filter(
            models.InfoCRIRRF.ide_trab_id == trabalhador.id
        ).count()
        
        return {
            'tem_alteracoes': True,
            'diferencas': ['XML anterior não disponível para comparação'],
            'resumo': 'XML anterior não encontrado - será gerado como retificação',
            'detalhes': {
                'periodos_count': periodos_atuais,
                'irrf_count': irrf_atuais,
                'ultimo_envio': ultimo_envio.dtenvio.strftime('%d/%m/%Y %H:%M') if ultimo_envio.dtenvio else 'N/A'
            }
        }
    
    # Coletar dados atuais do banco
    dados_atuais = coletar_dados_atuais(trabalhador.id, db)
    
    # Comparar dados
    diferencas = []
    
    # 1. Comparar contribuições por período
    contrib_anteriores = dados_anteriores.get('contribuicoes', {})
    contrib_atuais = dados_atuais.get('contribuicoes', {})
    
    # Verificar períodos adicionados
    periodos_novos = set(contrib_atuais.keys()) - set(contrib_anteriores.keys())
    if periodos_novos:
        diferencas.append(f"Períodos adicionados: {', '.join(sorted(periodos_novos))}")
    
    # Verificar períodos removidos
    periodos_removidos = set(contrib_anteriores.keys()) - set(contrib_atuais.keys())
    if periodos_removidos:
        diferencas.append(f"Períodos removidos: {', '.join(sorted(periodos_removidos))}")
    
    # Verificar alterações em períodos existentes
    for periodo in set(contrib_anteriores.keys()) & set(contrib_atuais.keys()):
        crs_anteriores = contrib_anteriores[periodo]
        crs_atuais = contrib_atuais[periodo]
        
        # Comparar cada código de receita
        for tpcr in set(crs_anteriores.keys()) | set(crs_atuais.keys()):
            valor_anterior = crs_anteriores.get(tpcr, '0.00')
            valor_atual = crs_atuais.get(tpcr, '0.00')
            
            if valor_anterior != valor_atual:
                diferencas.append(
                    f"Período {periodo}, CR {tpcr}: {valor_anterior} → {valor_atual}"
                )
    
    # 2. Comparar IRRF
    irrf_anteriores = dados_anteriores.get('irrf', {})
    irrf_atuais = dados_atuais.get('irrf', {})
    
    for tpcr in set(irrf_anteriores.keys()) | set(irrf_atuais.keys()):
        valor_anterior = irrf_anteriores.get(tpcr, '0.00')
        valor_atual = irrf_atuais.get(tpcr, '0.00')
        
        if valor_anterior != valor_atual:
            diferencas.append(
                f"IRRF CR {tpcr}: {valor_anterior} → {valor_atual}"
            )
    
    # 3. Comparar bases de cálculo
    bases_anteriores = dados_anteriores.get('bases_calculo', {})
    bases_atuais = dados_atuais.get('bases_calculo', {})
    
    for periodo in set(bases_anteriores.keys()) | set(bases_atuais.keys()):
        base_ant = bases_anteriores.get(periodo, {})
        base_atual = bases_atuais.get(periodo, {})
        
        for campo in ['vrBcCp13', 'vrBcCpMensal']:
            valor_ant = base_ant.get(campo, '0.00')
            valor_atual = base_atual.get(campo, '0.00')
            
            if valor_ant != valor_atual:
                diferencas.append(
                    f"Período {periodo}, {campo}: {valor_ant} → {valor_atual}"
                )
    
    # 4. Comparar InfoIR (Informações de Imposto de Renda)
    info_ir_anterior = dados_anteriores.get('info_ir', {})
    info_ir_atual = dados_atuais.get('info_ir', {})
    
    campos_ir = [
        'vrRendTrib', 'vrRendTrib13', 'vrRendMoleGrave', 'vrRendMoleGrave13',
        'vrRendIsen65', 'vrJurosMora', 'vrJurosMora13', 'vlrRendIsenNTrib',
        'vrPrevOficial', 'vrPrevOficial13'
    ]
    
    for campo in campos_ir:
        valor_ant = info_ir_anterior.get(campo, '0.00')
        valor_atual = info_ir_atual.get(campo, '0.00')
        
        if valor_ant != valor_atual:
            nome_campo = {
                'vrRendTrib': 'Rendimento Tributável',
                'vrRendTrib13': 'Rendimento Tributável 13º',
                'vrRendMoleGrave': 'Rendimento Moléstia Grave',
                'vrRendMoleGrave13': 'Rendimento Moléstia Grave 13º',
                'vrRendIsen65': 'Rendimento Isento 65+',
                'vrJurosMora': 'Juros de Mora',
                'vrJurosMora13': 'Juros de Mora 13º',
                'vlrRendIsenNTrib': 'Rendimento Isento Não Tributável',
                'vrPrevOficial': 'Previdência Oficial',
                'vrPrevOficial13': 'Previdência Oficial 13º'
            }.get(campo, campo)
            
            diferencas.append(
                f"InfoIR {nome_campo}: {valor_ant} → {valor_atual}"
            )
    
    # 5. Comparar InfoRRA
    info_rra_anterior = dados_anteriores.get('info_rra', {})
    info_rra_atual = dados_atuais.get('info_rra', {})
    
    if info_rra_anterior.get('descRRA') != info_rra_atual.get('descRRA'):
        diferencas.append(
            f"InfoRRA Descrição: {info_rra_anterior.get('descRRA', '')} → {info_rra_atual.get('descRRA', '')}"
        )
    
    if info_rra_anterior.get('qtdMesesRRA') != info_rra_atual.get('qtdMesesRRA'):
        diferencas.append(
            f"InfoRRA Qtd Meses: {info_rra_anterior.get('qtdMesesRRA', '')} → {info_rra_atual.get('qtdMesesRRA', '')}"
        )
    
    # Determinar se há alterações significativas
    tem_alteracoes = len(diferencas) > 0
    
    # Preparar resumo
    if tem_alteracoes:
        resumo = f"Detectadas {len(diferencas)} alteração(ões) nos dados"
    else:
        resumo = "⚠️ NENHUMA ALTERAÇÃO detectada - retificação pode ser desnecessária"
    
    return {
        'tem_alteracoes': tem_alteracoes,
        'diferencas': diferencas,
        'resumo': resumo,
        'detalhes': {
            'periodos_count': len(contrib_atuais),
            'irrf_count': len(irrf_atuais),
            'ultimo_envio': ultimo_envio.dtenvio.strftime('%d/%m/%Y %H:%M') if ultimo_envio.dtenvio else 'N/A',
            'total_diferencas': len(diferencas)
        }
    }


def coletar_dados_atuais(ide_trab_id: int, db: Session) -> dict:
    """
    Coleta dados atuais do banco de dados
    
    Args:
        ide_trab_id: ID do trabalhador
        db: Sessão do banco
        
    Returns:
        dict com dados estruturados
    """
    dados = {
        'contribuicoes': {},
        'irrf': {},
        'bases_calculo': {},
        'info_ir': {},
        'info_rra': {}
    }
    
    # Buscar períodos de cálculo
    periodos = db.query(models.CalcTrib).filter(
        models.CalcTrib.ide_trab_id == ide_trab_id
    ).all()
    
    for periodo in periodos:
        per_ref = periodo.perRef
        
        # Armazenar bases de cálculo
        dados['bases_calculo'][per_ref] = {
            'vrBcCp13': f"{float(periodo.vrBcCp13 or 0):.2f}",
            'vrBcCpMensal': f"{float(periodo.vrBcCpMensal or 0):.2f}"
        }
        
        # Buscar CRs deste período
        crs = db.query(models.InfoCRContrib).filter(
            models.InfoCRContrib.calc_trib_id == periodo.id
        ).all()
        
        if per_ref not in dados['contribuicoes']:
            dados['contribuicoes'][per_ref] = {}
        
        for cr in crs:
            tpcr = str(cr.tpCR).zfill(6)
            valor = f"{float(cr.vrCR or 0):.2f}"
            dados['contribuicoes'][per_ref][tpcr] = valor
    
    # Buscar IRRF
    irrf_list = db.query(models.InfoCRIRRF).filter(
        models.InfoCRIRRF.ide_trab_id == ide_trab_id
    ).all()
    
    for irrf in irrf_list:
        tpcr = str(irrf.tpCR).zfill(6)
        valor = f"{float(irrf.vrCR or 0):.2f}"
        dados['irrf'][tpcr] = valor
        
        # Buscar InfoIR se existir
        if irrf.infoIR:
            info_ir = irrf.infoIR
            dados['info_ir'] = {
                'vrRendTrib': f"{float(info_ir.vrRendTrib or 0):.2f}",
                'vrRendTrib13': f"{float(info_ir.vrRendTrib13 or 0):.2f}",
                'vrRendMoleGrave': f"{float(info_ir.vrRendMoleGrave or 0):.2f}",
                'vrRendMoleGrave13': f"{float(info_ir.vrRendMoleGrave13 or 0):.2f}",
                'vrRendIsen65': f"{float(info_ir.vrRendIsen65 or 0):.2f}",
                'vrJurosMora': f"{float(info_ir.vrJurosMora or 0):.2f}",
                'vrJurosMora13': f"{float(info_ir.vrJurosMora13 or 0):.2f}",
                'vlrRendIsenNTrib': f"{float(info_ir.vlrRendIsenNTrib or 0):.2f}",
                'vrPrevOficial': f"{float(info_ir.vrPrevOficial or 0):.2f}",
                'vrPrevOficial13': f"{float(info_ir.vrPrevOficial13 or 0):.2f}"
            }
        
        # Buscar InfoRRA se existir
        if irrf.infoRRA:
            info_rra = irrf.infoRRA
            dados['info_rra'] = {
                'descRRA': info_rra.descRRA or '',
                'qtdMesesRRA': str(info_rra.qtdMesesRRA or '')
            }
    
    return dados


def extrair_dados_xml(xml_path: str) -> dict:
    """
    Extrai dados de um XML S-2501 para comparação
    
    Args:
        xml_path: Caminho do arquivo XML
        
    Returns:
        dict com dados estruturados:
        {
            'contribuicoes': {periodo: {tpCR: valor}},
            'irrf': {tpCR: valor},
            'bases_calculo': {periodo: {vrBcCp13: valor, vrBcCpMensal: valor}}
        }
    """
    import os
    
    if not os.path.exists(xml_path):
        return None
    
    try:
        # Parse do XML
        tree = etree.parse(xml_path)
        root = tree.getroot()
        
        # Namespace do eSocial
        ns = {'esocial': 'http://www.esocial.gov.br/schema/evt/evtInfoContribProc/v_S_01_03_00'}
        
        dados = {
            'contribuicoes': {},
            'irrf': {},
            'bases_calculo': {},
            'info_ir': {},
            'info_rra': {}
        }
        
        # Extrair dados de contribuições por período
        # ATENÇÃO: Usar atributos, não elementos filhos
        calc_tribs = root.xpath('//esocial:calcTrib', namespaces=ns)
        
        for calc in calc_tribs:
            # Período de referência - ATRIBUTO
            per_ref = calc.get('perRef')
            if not per_ref:
                continue
            
            # Bases de cálculo - ATRIBUTOS
            vr_bc_cp13 = calc.get('vrBcCp13', '0.00')
            vr_bc_cp_mensal = calc.get('vrBcCpMensal', '0.00')
            
            dados['bases_calculo'][per_ref] = {
                'vrBcCp13': vr_bc_cp13,
                'vrBcCpMensal': vr_bc_cp_mensal
            }
            
            # Códigos de receita - ATRIBUTOS
            info_crs = calc.xpath('esocial:infoCRContrib', namespaces=ns)
            
            if per_ref not in dados['contribuicoes']:
                dados['contribuicoes'][per_ref] = {}
            
            for info_cr in info_crs:
                tpcr = info_cr.get('tpCR')
                vrcr = info_cr.get('vrCR')
                
                if tpcr and vrcr:
                    dados['contribuicoes'][per_ref][tpcr] = vrcr
        
        # Extrair dados de IRRF - ATRIBUTOS
        info_irrf_list = root.xpath('//esocial:infoCRIRRF', namespaces=ns)
        
        for info_irrf in info_irrf_list:
            tpcr = info_irrf.get('tpCR')
            vrcr = info_irrf.get('vrCR')
            
            if tpcr and vrcr:
                dados['irrf'][tpcr] = vrcr
            
            # Extrair InfoIR se existir
            info_ir_elem = info_irrf.xpath('esocial:infoIR', namespaces=ns)
            if info_ir_elem:
                ir = info_ir_elem[0]
                dados['info_ir'] = {
                    'vrRendTrib': ir.get('vrRendTrib', '0.00'),
                    'vrRendTrib13': ir.get('vrRendTrib13', '0.00'),
                    'vrRendMoleGrave': ir.get('vrRendMoleGrave', '0.00'),
                    'vrRendMoleGrave13': ir.get('vrRendMoleGrave13', '0.00'),
                    'vrRendIsen65': ir.get('vrRendIsen65', '0.00'),
                    'vrJurosMora': ir.get('vrJurosMora', '0.00'),
                    'vrJurosMora13': ir.get('vrJurosMora13', '0.00'),
                    'vlrRendIsenNTrib': ir.get('vlrRendIsenNTrib', '0.00'),
                    'vrPrevOficial': ir.get('vrPrevOficial', '0.00'),
                    'vrPrevOficial13': ir.get('vrPrevOficial13', '0.00')
                }
            
            # Extrair InfoRRA se existir
            info_rra_elem = info_irrf.xpath('esocial:infoRRA', namespaces=ns)
            if info_rra_elem:
                rra = info_rra_elem[0]
                dados['info_rra'] = {
                    'descRRA': rra.get('descRRA', ''),
                    'qtdMesesRRA': rra.get('qtdMesesRRA', '')
                }
        
        return dados
        
    except Exception as e:
        print(f"Erro ao extrair dados do XML {xml_path}: {e}")
        return None
