"""
Comparador de dados para detecção de alterações em retificações S-2501 e S-2500
"""
from sqlalchemy.orm import Session
import sys
import os
import hashlib
import json
import logging
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import models
from decimal import Decimal
from lxml import etree


# ============================================================================
# COMPARADOR S-2500 — Snapshot de tabelas normalizadas vs XML gerado
# ============================================================================

def _coletar_snapshot_s2500(draft_id: int, db: Session) -> dict:
    """
    Coleta um snapshot completo dos dados normalizados S-2500 para comparação.
    Retorna um dict determinístico (sem campos voláteis como IDs, timestamps, evento_id).
    """
    ide_evento = db.query(models.S2500IdeEvento).filter(
        models.S2500IdeEvento.processo_id == draft_id
    ).first()
    
    ide_empregador = db.query(models.S2500IdeEmpregador).filter(
        models.S2500IdeEmpregador.processo_id == draft_id
    ).first()
    
    info_processo = db.query(models.S2500InfoProcesso).filter(
        models.S2500InfoProcesso.processo_id == draft_id
    ).first()
    
    ide_trab = db.query(models.S2500IdeTrab).filter(
        models.S2500IdeTrab.processo_id == draft_id
    ).first()
    
    contratos = db.query(models.S2500InfoContr).filter(
        models.S2500InfoContr.processo_id == draft_id
    ).order_by(models.S2500InfoContr.id).all()

    snapshot = {
        "ideEvento": {
            "tpAmb": getattr(ide_evento, 'tpAmb', '') or '',
            "procEmi": getattr(ide_evento, 'procEmi', '') or '',
            "verProc": getattr(ide_evento, 'verProc', '') or '',
        } if ide_evento else {},
        "ideEmpregador": {
            "tpInsc": getattr(ide_empregador, 'tpInsc', '') or '',
            "nrInsc": getattr(ide_empregador, 'nrInsc', '') or '',
            "ideResp_tpInsc": getattr(ide_empregador, 'ideResp_tpInsc', '') or '',
            "ideResp_nrInsc": getattr(ide_empregador, 'ideResp_nrInsc', '') or '',
        } if ide_empregador else {},
        "infoProcesso": {
            "origem": getattr(info_processo, 'origem', '') or '',
            "nrProcTrab": getattr(info_processo, 'nrProcTrab', '') or '',
            "obsProcTrab": getattr(info_processo, 'obsProcTrab', '') or '',
            "dtSent": getattr(info_processo, 'dtSent', '') or '',
            "ufVara": getattr(info_processo, 'ufVara', '') or '',
            "codMunic": str(getattr(info_processo, 'codMunic', '') or ''),
            "idVara": str(getattr(info_processo, 'idVara', '') or ''),
            "dtCCP": getattr(info_processo, 'dtCCP', '') or '',
            "tpCCP": getattr(info_processo, 'tpCCP', '') or '',
            "cnpjCCP": getattr(info_processo, 'cnpjCCP', '') or '',
        } if info_processo else {},
        "ideTrab": {
            "cpfTrab": getattr(ide_trab, 'cpfTrab', '') or '',
            "nmTrab": getattr(ide_trab, 'nmTrab', '') or '',
            "dtNascto": getattr(ide_trab, 'dtNascto', '') or '',
        } if ide_trab else {},
        "contratos": [],
    }

    for contr in contratos:
        contr_data = {
            "tpContr": contr.tpContr or '',
            "indContr": contr.indContr or '',
            "indUnic": contr.indUnic or '',
            "dtAdmOrig": contr.dtAdmOrig or '',
            "indReint": contr.indReint or '',
            "indCateg": contr.indCateg or '',
            "indNatAtiv": contr.indNatAtiv or '',
            "indMotDeslig": contr.indMotDeslig or '',
            "matricula": contr.matricula or '',
            "codCateg": contr.codCateg or '',
            "dtInicio": contr.dtInicio or '',
            "codCBO": contr.codCBO or '',
            "natAtividade": contr.natAtividade or '',
            "tpRegTrab": contr.tpRegTrab or '',
            "tpRegPrev": contr.tpRegPrev or '',
            "dtAdm": contr.dtAdm or '',
            "tmpParc": contr.tmpParc or '',
            "dur_tpContr": contr.dur_tpContr or '',
            "dur_dtTerm": contr.dur_dtTerm or '',
            "dur_clauAssec": contr.dur_clauAssec or '',
            "dur_objDet": contr.dur_objDet or '',
            "dtDeslig": contr.dtDeslig or '',
            "mtvDeslig": contr.mtvDeslig or '',
            "dtProjFimAPI": contr.dtProjFimAPI or '',
            "pensAlim": contr.pensAlim or '',
            "percAliment": contr.percAliment or '',
            "vrAlim": contr.vrAlim or '',
        }

        # Estabelecimento
        estab = contr.ide_estab
        if estab:
            contr_data["ideEstab"] = {
                "tpInsc": estab.tpInsc or '',
                "nrInsc": estab.nrInsc or '',
                "compIni": estab.compIni or '',
                "compFim": estab.compFim or '',
                "indReperc": estab.indReperc or '',
                "indenSD": estab.indenSD or '',
                "indenAbono": estab.indenAbono or '',
                "abonos": [{"anoBase": a.anoBase or ''} for a in estab.abonos] if estab.abonos else [],
            }

        # Períodos
        periodos = db.query(models.S2500IdePeriodo).filter(
            models.S2500IdePeriodo.info_contr_id == contr.id
        ).order_by(models.S2500IdePeriodo.perRef).all()

        contr_data["periodos"] = []
        for per in periodos:
            contr_data["periodos"].append({
                "perRef": per.perRef or '',
                "vrBcCpMensal": per.vrBcCpMensal or '',
                "vrInss": per.vrInss or '',
                "vrBcCp13": per.vrBcCp13 or '',
                "vrInss13": per.vrInss13 or '',
                "infoAgNocivo": per.infoAgNocivo or '',
                "vrBcFGTSProcTrab": per.vrBcFGTSProcTrab or '',
                "vrBcFGTSSefip": per.vrBcFGTSSefip or '',
                "vrBcFGTSDecAnt": per.vrBcFGTSDecAnt or '',
                "vrBcCPrev": per.vrBcCPrev or '',
            })

        snapshot["contratos"].append(contr_data)

    return snapshot


def _hash_snapshot(snapshot: dict) -> str:
    """Gera um hash SHA-256 determinístico de um snapshot."""
    canonical = json.dumps(snapshot, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()


def comparar_dados_s2500(draft_id: int, db: Session, xml_gerado_existente: str = None) -> dict:
    """
    Compara dados atuais das tabelas normalizadas S-2500 com o XML já gerado.
    
    Estratégia: gera um snapshot dos dados atuais e compara com o snapshot
    derivado do XML existente (ou do hash armazenado).
    
    Se o XML já existe e os dados não mudaram ⇒ bloqueia regeneração.
    Se o XML não existe ⇒ permite geração (primeiro XML).
    Se os dados mudaram ⇒ permite regeneração.
    
    Args:
        draft_id: ID do draft S-2500
        db: Sessão SQLAlchemy
        xml_gerado_existente: Conteúdo do XML gerado anteriormente
    
    Returns:
        dict: {tem_alteracoes, diferencas, resumo, detalhes}
    """
    # 1. Primeiro XML? → Permitir
    if not xml_gerado_existente:
        return {
            'tem_alteracoes': True,
            'diferencas': ['Primeiro XML - nenhum XML anterior gerado'],
            'resumo': 'Primeiro XML (nenhum anterior para comparar)',
            'detalhes': {}
        }

    # 2. Coletar snapshot atual das tabelas
    snapshot_atual = _coletar_snapshot_s2500(draft_id, db)
    hash_atual = _hash_snapshot(snapshot_atual)

    # 3. Extrair snapshot do XML existente (re-parsear a árvore)
    try:
        snapshot_xml = _extrair_snapshot_do_xml_s2500(xml_gerado_existente)
        hash_xml = _hash_snapshot(snapshot_xml)
    except Exception as e:
        logging.warning(f"Erro ao extrair snapshot do XML S-2500: {e}")
        # Na dúvida, permitir regeneração
        return {
            'tem_alteracoes': True,
            'diferencas': [f'Não foi possível comparar com XML anterior: {e}'],
            'resumo': 'XML anterior incompatível — regeneração permitida',
            'detalhes': {}
        }

    # 4. Comparar hashes
    if hash_atual == hash_xml:
        return {
            'tem_alteracoes': False,
            'diferencas': [],
            'resumo': 'Nenhuma alteração detectada nos dados desde o último XML gerado.',
            'detalhes': {
                'hash_atual': hash_atual[:12],
                'hash_anterior': hash_xml[:12],
            }
        }

    # 5. Detalhar diferenças campo a campo
    diferencas = _detalhar_diferencas_s2500(snapshot_xml, snapshot_atual)

    return {
        'tem_alteracoes': True,
        'diferencas': diferencas,
        'resumo': f'{len(diferencas)} alteração(ões) detectada(s) nos dados.',
        'detalhes': {
            'hash_atual': hash_atual[:12],
            'hash_anterior': hash_xml[:12],
            'total_diferencas': len(diferencas),
        }
    }


def _extrair_snapshot_do_xml_s2500(xml_content: str) -> dict:
    """
    Extrai um snapshot comparável a partir do XML S-2500 gerado anteriormente.
    Mapeia os elementos XML de volta para a mesma estrutura dict do snapshot de tabelas.
    """
    root = etree.fromstring(xml_content.encode('utf-8') if isinstance(xml_content, str) else xml_content)
    ns = {'e': 'http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00'}

    def txt(parent, tag):
        el = parent.find(f'e:{tag}', ns)
        return (el.text or '') if el is not None else ''

    evt = root.find('e:evtProcTrab', ns)
    if evt is None:
        raise ValueError("Elemento evtProcTrab não encontrado no XML")

    ide_evt = evt.find('e:ideEvento', ns)
    ide_emp = evt.find('e:ideEmpregador', ns)
    info_proc = evt.find('e:infoProcesso', ns)
    ide_trab = evt.find('e:ideTrab', ns)

    snapshot = {
        "ideEvento": {},
        "ideEmpregador": {},
        "infoProcesso": {},
        "ideTrab": {},
        "contratos": [],
    }

    if ide_evt is not None:
        snapshot["ideEvento"] = {
            "tpAmb": txt(ide_evt, 'tpAmb'),
            "procEmi": txt(ide_evt, 'procEmi'),
            "verProc": txt(ide_evt, 'verProc'),
        }

    if ide_emp is not None:
        ide_resp = ide_emp.find('e:ideResp', ns)
        snapshot["ideEmpregador"] = {
            "tpInsc": txt(ide_emp, 'tpInsc'),
            "nrInsc": txt(ide_emp, 'nrInsc'),
            "ideResp_tpInsc": txt(ide_resp, 'tpInsc') if ide_resp is not None else '',
            "ideResp_nrInsc": txt(ide_resp, 'nrInsc') if ide_resp is not None else '',
        }

    if info_proc is not None:
        dados_compl = info_proc.find('e:dadosCompl', ns)
        info_proc_jud = dados_compl.find('e:infoProcJud', ns) if dados_compl is not None else None
        info_ccp = dados_compl.find('e:infoCCP', ns) if dados_compl is not None else None

        snapshot["infoProcesso"] = {
            "origem": txt(info_proc, 'origem'),
            "nrProcTrab": txt(info_proc, 'nrProcTrab'),
            "obsProcTrab": txt(info_proc, 'obsProcTrab'),
            "dtSent": txt(info_proc_jud, 'dtSent') if info_proc_jud is not None else '',
            "ufVara": txt(info_proc_jud, 'ufVara') if info_proc_jud is not None else '',
            "codMunic": txt(info_proc_jud, 'codMunic') if info_proc_jud is not None else '',
            "idVara": txt(info_proc_jud, 'idVara') if info_proc_jud is not None else '',
            "dtCCP": txt(info_ccp, 'dtCCP') if info_ccp is not None else '',
            "tpCCP": txt(info_ccp, 'tpCCP') if info_ccp is not None else '',
            "cnpjCCP": txt(info_ccp, 'cnpjCCP') if info_ccp is not None else '',
        }

    if ide_trab is not None:
        snapshot["ideTrab"] = {
            "cpfTrab": txt(ide_trab, 'cpfTrab'),
            "nmTrab": txt(ide_trab, 'nmTrab'),
            "dtNascto": txt(ide_trab, 'dtNascto'),
        }

        for info_contr in ide_trab.findall('e:infoContr', ns):
            contr_data = {
                "tpContr": txt(info_contr, 'tpContr'),
                "indContr": txt(info_contr, 'indContr'),
                "indUnic": txt(info_contr, 'indUnic'),
                "dtAdmOrig": txt(info_contr, 'dtAdmOrig'),
                "indReint": txt(info_contr, 'indReint'),
                "indCateg": txt(info_contr, 'indCateg'),
                "indNatAtiv": txt(info_contr, 'indNatAtiv'),
                "indMotDeslig": txt(info_contr, 'indMotDeslig'),
                "matricula": txt(info_contr, 'matricula'),
                "codCateg": txt(info_contr, 'codCateg'),
                "dtInicio": txt(info_contr, 'dtInicio'),
                "codCBO": '',
                "natAtividade": '',
                "tpRegTrab": '',
                "tpRegPrev": '',
                "dtAdm": '',
                "tmpParc": '',
                "dur_tpContr": '',
                "dur_dtTerm": '',
                "dur_clauAssec": '',
                "dur_objDet": '',
                "dtDeslig": '',
                "mtvDeslig": '',
                "dtProjFimAPI": '',
                "pensAlim": '',
                "percAliment": '',
                "vrAlim": '',
            }

            # infoCompl
            info_compl = info_contr.find('e:infoCompl', ns)
            if info_compl is not None:
                contr_data["codCBO"] = txt(info_compl, 'codCBO')
                contr_data["natAtividade"] = txt(info_compl, 'natAtividade')
                info_vinc = info_compl.find('e:infoVinc', ns)
                if info_vinc is not None:
                    contr_data["tpRegTrab"] = txt(info_vinc, 'tpRegTrab')
                    contr_data["tpRegPrev"] = txt(info_vinc, 'tpRegPrev')
                    contr_data["dtAdm"] = txt(info_vinc, 'dtAdm')
                    contr_data["tmpParc"] = txt(info_vinc, 'tmpParc')
                    duracao = info_vinc.find('e:duracao', ns)
                    if duracao is not None:
                        contr_data["dur_tpContr"] = txt(duracao, 'tpContr')
                        contr_data["dur_dtTerm"] = txt(duracao, 'dtTerm')
                        contr_data["dur_clauAssec"] = txt(duracao, 'clauAssec')
                        contr_data["dur_objDet"] = txt(duracao, 'objDet')
                    info_deslig = info_vinc.find('e:infoDeslig', ns)
                    if info_deslig is not None:
                        contr_data["dtDeslig"] = txt(info_deslig, 'dtDeslig')
                        contr_data["mtvDeslig"] = txt(info_deslig, 'mtvDeslig')
                        contr_data["dtProjFimAPI"] = txt(info_deslig, 'dtProjFimAPI')
                        contr_data["pensAlim"] = txt(info_deslig, 'pensAlim')
                        contr_data["percAliment"] = txt(info_deslig, 'percAliment')
                        contr_data["vrAlim"] = txt(info_deslig, 'vrAlim')

            # ideEstab / infoVlr
            ide_estab = info_contr.find('e:ideEstab', ns)
            if ide_estab is not None:
                info_vlr = ide_estab.find('e:infoVlr', ns)
                contr_data["ideEstab"] = {
                    "tpInsc": txt(ide_estab, 'tpInsc'),
                    "nrInsc": txt(ide_estab, 'nrInsc'),
                    "compIni": txt(info_vlr, 'compIni') if info_vlr is not None else '',
                    "compFim": txt(info_vlr, 'compFim') if info_vlr is not None else '',
                    "indReperc": txt(info_vlr, 'indReperc') if info_vlr is not None else '',
                    "indenSD": txt(info_vlr, 'indenSD') if info_vlr is not None else '',
                    "indenAbono": txt(info_vlr, 'indenAbono') if info_vlr is not None else '',
                    "abono": '',  # JSON — não é fácil comparar via XML, aceitar como está
                }

                # Períodos
                contr_data["periodos"] = []
                if info_vlr is not None:
                    for ide_per in info_vlr.findall('e:idePeriodo', ns):
                        per_data = {
                            "perRef": txt(ide_per, 'perRef'),
                            "vrBcCpMensal": '',
                            "vrInss": '',
                            "vrBcCp13": '',
                            "vrInss13": '',
                            "infoAgNocivo": '',
                            "vrBcFGTSProcTrab": '',
                            "vrBcFGTSSefip": '',
                            "vrBcFGTSDecAnt": '',
                            "vrBcCPrev": '',
                        }
                        bc = ide_per.find('e:baseCalculo', ns)
                        if bc is not None:
                            per_data["vrBcCpMensal"] = txt(bc, 'vrBcCpMensal')
                            per_data["vrBcCp13"] = txt(bc, 'vrBcCp13')
                            ag = bc.find('e:infoAgNocivo', ns)
                            if ag is not None:
                                per_data["infoAgNocivo"] = txt(ag, 'grauExp')
                            mud = bc.find('e:baseMudCateg', ns)
                            if mud is not None:
                                per_data["vrBcCPrev"] = txt(mud, 'vrBcCPrev')
                        fgts = ide_per.find('e:infoFGTS', ns)
                        if fgts is not None:
                            per_data["vrBcFGTSProcTrab"] = txt(fgts, 'vrBcFGTSProcTrab')
                            per_data["vrBcFGTSSefip"] = txt(fgts, 'vrBcFGTSSefip')
                            per_data["vrBcFGTSDecAnt"] = txt(fgts, 'vrBcFGTSDecAnt')
                        contr_data["periodos"].append(per_data)

            snapshot["contratos"].append(contr_data)

    return snapshot


def _detalhar_diferencas_s2500(snap_anterior: dict, snap_atual: dict) -> list:
    """Detecta diferenças campo a campo entre dois snapshots S-2500."""
    diferencas = []

    # Comparar seções flat
    for secao in ["ideEvento", "ideEmpregador", "infoProcesso", "ideTrab"]:
        ant = snap_anterior.get(secao, {})
        atu = snap_atual.get(secao, {})
        all_keys = set(ant.keys()) | set(atu.keys())
        for k in sorted(all_keys):
            v_ant = ant.get(k, '')
            v_atu = atu.get(k, '')
            if v_ant != v_atu:
                diferencas.append(f"{secao}.{k}: '{v_ant}' → '{v_atu}'")

    # Comparar contratos
    contrs_ant = snap_anterior.get("contratos", [])
    contrs_atu = snap_atual.get("contratos", [])

    if len(contrs_ant) != len(contrs_atu):
        diferencas.append(f"Número de contratos: {len(contrs_ant)} → {len(contrs_atu)}")

    for i, (ca, cu) in enumerate(zip(contrs_ant, contrs_atu)):
        prefix = f"contrato[{i}]"
        # Campos diretos
        for k in sorted(set(ca.keys()) | set(cu.keys())):
            if k in ("ideEstab", "periodos"):
                continue
            if ca.get(k, '') != cu.get(k, ''):
                diferencas.append(f"{prefix}.{k}: '{ca.get(k, '')}' → '{cu.get(k, '')}'")

        # ideEstab
        ea = ca.get("ideEstab", {})
        eu = cu.get("ideEstab", {})
        for k in sorted(set(ea.keys()) | set(eu.keys())):
            if ea.get(k, '') != eu.get(k, ''):
                diferencas.append(f"{prefix}.ideEstab.{k}: '{ea.get(k, '')}' → '{eu.get(k, '')}'")

        # Períodos
        pa = ca.get("periodos", [])
        pu = cu.get("periodos", [])
        if len(pa) != len(pu):
            diferencas.append(f"{prefix}.periodos: {len(pa)} → {len(pu)} períodos")
        for j, (pp_a, pp_u) in enumerate(zip(pa, pu)):
            for k in sorted(set(pp_a.keys()) | set(pp_u.keys())):
                if pp_a.get(k, '') != pp_u.get(k, ''):
                    diferencas.append(f"{prefix}.periodo[{j}].{k}: '{pp_a.get(k, '')}' → '{pp_u.get(k, '')}'")

    return diferencas


def comparar_dados_s2501(cpf_trab: str, processo: str, db: Session, xml_anterior_path: str = None) -> dict:
    """
    Compara dados atuais do banco com o último XML gerado (independente de envio).
    
    Regra:
    - Se NÃO existe XML anterior → permite geração (primeiro XML)
    - Se existe XML anterior E dados NÃO mudaram → BLOQUEIA regeneração
    - Se existe XML anterior E dados mudaram → permite regeneração
    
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
    
    # Buscar último envio com sucesso (para info de datas)
    ultimo_envio = db.query(models.ReposWebService).filter(
        models.ReposWebService.cpfTrab == cpf_trab,
        models.ReposWebService.processo == processo,
        models.ReposWebService.status == 'S'
    ).order_by(models.ReposWebService.dtenvio.desc()).first()
    
    # Buscar último XML gerado (qualquer status)
    ultimo_xml_qualquer = db.query(models.ReposWebService).filter(
        models.ReposWebService.cpfTrab == cpf_trab,
        models.ReposWebService.processo == processo
    ).order_by(models.ReposWebService.dtenvio.desc()).first()
    
    # Se não existe NENHUM XML anterior → primeiro XML, permitir
    if not ultimo_xml_qualquer and not xml_anterior_path:
        return {
            'tem_alteracoes': True,
            'diferencas': ['Primeiro XML - não há dados anteriores'],
            'resumo': 'Primeiro XML (não há dados anteriores para comparar)',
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
                'ultimo_envio': ultimo_envio.dtenvio.strftime('%d/%m/%Y %H:%M') if ultimo_envio and ultimo_envio.dtenvio else 'N/A'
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
            'ultimo_envio': ultimo_envio.dtenvio.strftime('%d/%m/%Y %H:%M') if ultimo_envio and ultimo_envio.dtenvio else 'N/A',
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
        ns = {'esocial': 'http://www.esocial.gov.br/schema/evt/evtContProc/v_S_01_03_00'}
        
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
