import os
import logging
import calendar
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import distinct
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, date
from typing import Optional

import models
import schemas
from database import SessionLocal, engine

# --- Initial Setup ---

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def calculate_preview(data: 'schemas.S2501Create', params: 'schemas.CalculationParameters', db: Session):
    """
    Calculates tributary contributions based on in-memory form data without saving to the database.
    Returns the calculated results directly with detailed logging.
    """
    logging.info("="*80)
    logging.info(f"[PREVIEW-CALC] ▶️ INICIANDO CÁLCULO PREVIEW PARA CPF: {data.ideTrab.cpfTrab}")
    logging.info("="*80)
    
    cleaned_cpf = "".join(filter(str.isdigit, data.ideTrab.cpfTrab))
    if not cleaned_cpf:
        raise ValueError("Invalid CPF provided")

    try:
        # Get data from the 'data' object instead of DB
        ide_empregador = data.ideEmpregador
        evt_cont_proc = data.evtContProc
        ide_proc_nr = evt_cont_proc.nrProcTrab
        
        logging.info(f"")
        logging.info(f"📊 DADOS DO EMPREGADOR:")
        logging.info(f"   CNPJ/CPF: {ide_empregador.nrinsc}")
        logging.info(f"   CNAE: {ide_empregador.codCNAE}")
        logging.info(f"   FAE ID: {ide_empregador.fae_id}")
        logging.info(f"   Natureza Jurídica: {getattr(ide_empregador, 'natJur', 'N/A')}")
        logging.info(f"   Optante MEI: {getattr(ide_empregador, 'optante_mei', False)}")
        logging.info(f"   Optante Simples: {getattr(ide_empregador, 'optante_simples', False)}")
        
        logging.info(f"")
        logging.info(f"📝 CRITÉRIOS FPAS:")
        logging.info(f"   Cooperativa (coop): {getattr(ide_empregador, 'coop', 'N/A')}")
        logging.info(f"   Rural CCP (ccp): {getattr(ide_empregador, 'ccp', 'N/A')}")
        logging.info(f"   Agroindústria (agro): {getattr(ide_empregador, 'agro', 'N/A')}")
        logging.info(f"   Setor: {getattr(ide_empregador, 'setor', 'N/A')}")
        
        logging.info(f"")
        logging.info(f"⚖️ PROCESSO TRABALHISTA:")
        logging.info(f"   Número: {ide_proc_nr}")

        # Obter critérios FPAS do ideEmpregador
        coop = getattr(ide_empregador, 'coop', 'N') or 'N'
        ccp = getattr(ide_empregador, 'ccp', 'N') or 'N'
        agro = getattr(ide_empregador, 'agro', 'N') or 'N'
        setor = getattr(ide_empregador, 'setor', 'industria') or 'industria'
        
        # DB queries for auxiliary data are still needed
        cleaned_cnae = "".join(filter(str.isdigit, ide_empregador.codCNAE))
        
        # Verificar se o CNAE possui múltiplos FPAS
        cnae_records = db.query(models.Cnae).filter(models.Cnae.codcnae == cleaned_cnae).all()
        
        if not cnae_records:
            raise ValueError(f"CNAE data not found for code {cleaned_cnae}")
        
        # Lógica de seleção do CNAE/FPAS baseada nos critérios e coluna "tipo":
        # Ordem de prioridade:
        # 1. coop = 'S' → tipo contém 'Cooperativa'
        # 2. ccp = 'S' → tipo contém 'Rural (Folha de Pagamento)' # Anterior Rural CCP
        # 3. agro = 'S' → tipo contém 'Agroindústria'
        # 4. Todos = 'N' → tipo é NULL/vazio (padrão)
        # 
        # Quando há múltiplos registros do mesmo tipo, usar 'setor' para decidir:
        # - setor = 'industria' → FPAS 507 (Indústria/Construção Civil)
        # - setor = 'comercio' → FPAS 515 (Serviços/Outros)
        
        cnae_data = None
        target_fpas_by_setor = '507' if setor == 'industria' else '515'
        tipo_selecionado = None  # Para mensagem de erro
        
        if len(cnae_records) > 1:
            # CNAE tem múltiplos registros - aplicar lógica de seleção pelo campo "tipo"
            candidates = []
            
            if coop == 'S':
                candidates = [c for c in cnae_records if c.tipo and 'Cooperativa' in c.tipo]
                tipo_selecionado = 'Cooperativa'
                logging.info(f"[PREVIEW-CALC] >> Buscando CNAE com tipo='Cooperativa'")
            elif ccp == 'S':
                candidates = [c for c in cnae_records if c.tipo and 'Rural (Folha de Pagamento)' in c.tipo]
                tipo_selecionado = 'Rural (Folha de Pagamento)'
                logging.info(f"[PREVIEW-CALC] >> Buscando CNAE com tipo='Rural (Folha de Pagamento)'")
            elif agro == 'S':
                candidates = [c for c in cnae_records if c.tipo and 'Agroind' in c.tipo]
                tipo_selecionado = 'Agroindústria'
                logging.info(f"[PREVIEW-CALC] >> Buscando CNAE com tipo='Agroindústria'")
            else:
                # Todos = 'N' → buscar registros com tipo NULL/vazio (padrão)
                candidates = [c for c in cnae_records if not c.tipo or c.tipo.strip() == '']
                tipo_selecionado = 'Padrão'
                logging.info(f"[PREVIEW-CALC] >> Buscando CNAE com tipo=NULL (padrão)")
            
            # Verificar se encontrou candidatos para o tipo selecionado
            if not candidates:
                # Não existe registro com esse tipo - lançar erro
                tipos_disponiveis = list(set([c.tipo if c.tipo else 'Padrão' for c in cnae_records]))
                raise ValueError(f"O CNAE {cleaned_cnae} não possui enquadramento para '{tipo_selecionado}'. Tipos disponíveis: {tipos_disponiveis}")
            
            if len(candidates) > 1:
                # Múltiplos candidatos do mesmo tipo - tentar usar setor para decidir
                # Primeiro tenta o FPAS do setor selecionado
                cnae_data = next((c for c in candidates if c.codfpas == target_fpas_by_setor), None)
                if cnae_data:
                    logging.info(f"[PREVIEW-CALC] >> Múltiplos candidatos. Selecionado por setor='{setor}': FPAS={cnae_data.codfpas}")
                else:
                    # FPAS do setor não existe para esse tipo
                    # Para tipos especiais (Cooperativa, Rural (Folha de Pagamento), etc), usar lógica especial:
                    # - Indústria → preferir FPAS 507
                    # - Serviços/Outros → preferir FPAS 787 (atividades rurais)
                    if tipo_selecionado != 'Padrão':
                        fpas_disponiveis = [c.codfpas for c in candidates]
                        if setor == 'industria' and '507' in fpas_disponiveis:
                            cnae_data = next((c for c in candidates if c.codfpas == '507'), None)
                        elif setor == 'comercio' and '787' in fpas_disponiveis:
                            cnae_data = next((c for c in candidates if c.codfpas == '787'), None)
                        else:
                            cnae_data = candidates[0]
                        logging.info(f"[PREVIEW-CALC] >> Tipo especial '{tipo_selecionado}' sem FPAS {target_fpas_by_setor}. Usando FPAS={cnae_data.codfpas}")
                    else:
                        # Tipo padrão - lançar erro pois setor deve corresponder
                        fpas_disponiveis = [c.codfpas for c in candidates]
                        setor_label = 'Indústria/Construção Civil' if setor == 'industria' else 'Serviços/Outros'
                        raise ValueError(f"O CNAE {cleaned_cnae} com tipo '{tipo_selecionado}' não possui FPAS para '{setor_label}' (FPAS {target_fpas_by_setor}). FPAS disponíveis: {fpas_disponiveis}")
            else:
                # Apenas 1 candidato - verificar se o setor está de acordo
                cnae_data = candidates[0]
                # Se o usuário selecionou um setor específico e o FPAS não corresponde, avisar
                # Mas só validar se houver mais de um FPAS possível para o CNAE (ou seja, o setor importa)
                fpas_padroes = ['507', '515']
                if cnae_data.codfpas in fpas_padroes and cnae_data.codfpas != target_fpas_by_setor:
                    # Verificar se existe outro registro do mesmo CNAE com FPAS diferente (mesmo que tipo diferente)
                    outros_fpas = [c.codfpas for c in cnae_records if c.codfpas != cnae_data.codfpas]
                    if target_fpas_by_setor in outros_fpas:
                        setor_label = 'Indústria/Construção Civil' if setor == 'industria' else 'Serviços/Outros'
                        raise ValueError(f"O CNAE {cleaned_cnae} com tipo '{tipo_selecionado}' possui FPAS {cnae_data.codfpas}, não FPAS {target_fpas_by_setor} ({setor_label}).")
                logging.info(f"[PREVIEW-CALC] >> CNAE selecionado: tipo='{cnae_data.tipo}', FPAS={cnae_data.codfpas}")
        else:
            # CNAE tem apenas um registro
            cnae_data = cnae_records[0]
            logging.info(f"[PREVIEW-CALC] >> CNAE com registro único: FPAS={cnae_data.codfpas}")
        
        cod_fpas = cnae_data.codfpas
        rat_original = cnae_data.rat
        logging.info(f"[PREVIEW-CALC] >> CNAE selecionado: codfpas={cod_fpas}, RAT={rat_original}")
        
        fae_data = db.query(models.Fae).filter(models.Fae.id == ide_empregador.fae_id).first()
        aliquota_fae = fae_data.aliquota if fae_data else Decimal("0.0000")

        periods = [datetime.strptime(p.perRef, "%m/%Y").date() for p in data.calculoTributos]
        years_to_calculate = sorted(list({period.year for period in periods}))

        # Build adjustments mapping from payload (if provided) or fallback to DB
        adjustments_map = {}
        raw_adjustments = getattr(data, 'gilrat_adjustments', None)
        if raw_adjustments:
            # frontend may send either dict {"2024": "1"} or list [{"ano": 2024, "percentual": 1.5}]
            if isinstance(raw_adjustments, dict):
                adjustments_map = {str(k): str(v) for k, v in raw_adjustments.items()}
            elif isinstance(raw_adjustments, list):
                for item in raw_adjustments:
                    try:
                        ano = item.get('ano')
                        perc = item.get('percentual')
                        if ano is not None:
                            adjustments_map[str(ano)] = str(perc)
                    except Exception:
                        continue

        if not adjustments_map:
            # attempt to load persisted adjustments from DB for this CPF and requested years
            try:
                db_rows = db.query(models.AjusteGilrat).filter(models.AjusteGilrat.cpffuncionario == cleaned_cpf, models.AjusteGilrat.ano.in_(years_to_calculate)).all()
                for row in db_rows:
                    adjustments_map[str(row.ano)] = str(row.percentual)
            except Exception:
                adjustments_map = {}

        percentual_gilrat_ajustado_por_ano = {}
        for year in years_to_calculate:
            percentual_ajuste_str = adjustments_map.get(str(year), '1')
            percentual_ajuste = Decimal(str(percentual_ajuste_str).replace(',', '.'))
            # Converter RAT de percentual (ex: 3) para decimal (ex: 0.03)
            rat_decimal = rat_original / Decimal('100')
            gilrat_percentual_final = (rat_decimal * percentual_ajuste) + aliquota_fae
            percentual_gilrat_ajustado_por_ano[year] = gilrat_percentual_final.quantize(Decimal("0.000000"), rounding=ROUND_HALF_UP)

        logging.info(f"")
        logging.info(f"🔍 BUSCA DE CONTRIBUIÇÕES FPAS:")
        logging.info(f"   Critérios empregador: codfpas={cod_fpas}, cod_terc={cnae_data.cod_terc}, coop={coop}, ccp={ccp}, agro={agro}")
        
        # Buscar contribuições FPAS por codfpas, cod_terc (do CNAE) e coop
        # O filtro por cod_terc é essencial para evitar que registros individuais de terceiros
        # (com percentuais menores, ex: 2.5%) sobrescrevam a contribuição patronal correta (ex: 20%)
        fpas_contribuicoes = db.query(models.Fpas).filter(
            models.Fpas.codfpas == cod_fpas,
            models.Fpas.cod_terc == cnae_data.cod_terc,
            models.Fpas.coop == coop
        ).all()
        
        if not fpas_contribuicoes:
            logging.warning(f"   ⚠️ NENHUMA contribuição FPAS encontrada!")
        else:
            logging.info(f"   ✅ {len(fpas_contribuicoes)} contribuições encontradas:")
            for contrib in fpas_contribuicoes:
                logging.info(f"      • {contrib.tipo_contribuicao}: {contrib.percentual}% (Receita: {contrib.cod_receita})")
        
        all_result_calcs = []

        for idx, period in enumerate(periods, 1):
            period_str = period.strftime("%m/%Y")
            
            logging.info(f"")
            logging.info(f"{'='*80}")
            logging.info(f"📅 PERÍODO {idx}/{len(periods)}: {period_str}")
            logging.info(f"{'='*80}")
            
            calc_trib_period = next((p for p in data.calculoTributos if p.perRef == period_str), None)

            if not calc_trib_period:
                logging.warning(f"   ⚠️ Dados não encontrados para período {period_str}")
                continue

            vr_bc_cp_mensal = Decimal(str(calc_trib_period.vrBcCpMensal).replace(',','.')) if calc_trib_period.vrBcCpMensal else Decimal("0.00")
            vr_inss_mensal = Decimal(str(calc_trib_period.vrinss).replace(',','.')) if calc_trib_period.vrinss else Decimal("0.00")
            vr_bc_cp_13 = Decimal(str(calc_trib_period.vrBcCp13).replace(',','.')) if calc_trib_period.vrBcCp13 else Decimal("0.00")
            vr_inss_13 = Decimal(str(calc_trib_period.vrinss13).replace(',','.')) if calc_trib_period.vrinss13 else Decimal("0.00")
            base_calculo_total = vr_bc_cp_mensal + vr_bc_cp_13
            
            logging.info(f"")
            logging.info(f"💰 BASES DE CÁLCULO:")
            logging.info(f"   Mensal (vrBcCpMensal): R$ {vr_bc_cp_mensal:,.2f}")
            logging.info(f"   13º Salário (vrBcCp13): R$ {vr_bc_cp_13:,.2f}")
            logging.info(f"   TOTAL: R$ {base_calculo_total:,.2f}")
            
            logging.info(f"")
            logging.info(f"👤 INSS SEGURADO (informado):")
            logging.info(f"   Mensal: R$ {vr_inss_mensal:,.2f}")
            logging.info(f"   13º: R$ {vr_inss_13:,.2f}")
            logging.info(f"   Total: R$ {(vr_inss_mensal + vr_inss_13):,.2f}")
            
            # ========================================
            # DETERMINAÇÃO CÓDIGO DE RECEITA INSS via API SERPRO
            # ========================================
            # Verificar Simples Nacional e MEI (já consultado via API SERPRO)
            optante_simples = getattr(ide_empregador, 'optante_simples', None)
            optante_mei = getattr(ide_empregador, 'optante_mei', None)
            cnae_limpo = "".join(filter(str.isdigit, ide_empregador.codCNAE or ""))
            is_entidade_sem_fins_lucrativos = cnae_limpo == "9700500"
            
            # Extrair 3 primeiros dígitos do CNAE para verificação de CNAEs especiais
            cnae_3_digitos = cnae_limpo[:3] if len(cnae_limpo) >= 3 else ""
            
            # Lista de CNAEs especiais para Optantes Simples Nacional
            # (Construção Civil, Jurídico, Contábil, Serviços)
            cnaes_especiais_simples = ["411", "412", "421", "422", "429", "431", "432", "433", "439", "691", "692", "811", "812", "813"]
            is_cnae_especial_simples = cnae_3_digitos in cnaes_especiais_simples
            
            logging.info(f"")
            logging.info(f"⚠️ CONSULTA SIMPLES NACIONAL / MEI (SERPRO):")
            logging.info(f"   Optante Simples Nacional: {optante_simples if optante_simples is not None else 'NÃO CONSULTADO'}")
            logging.info(f"   Optante MEI: {optante_mei if optante_mei is not None else 'NÃO CONSULTADO'}")
            logging.info(f"   Situação: {'NAO_OPTANTE' if optante_simples is False and optante_mei is False else 'CONSULTAR'}")
            logging.info(f"   CNAE: {ide_empregador.codCNAE} (limpo: {cnae_limpo})")
            logging.info(f"   CNAE 3 primeiros dígitos: {cnae_3_digitos}")
            logging.info(f"   CNAE Especial Simples (411, 412, 421, etc.): {'SIM' if is_cnae_especial_simples else 'NÃO'}")
            logging.info(f"   Entidade sem fins lucrativos (CNAE 9700-5/00): {'SIM' if is_entidade_sem_fins_lucrativos else 'NÃO'}")
            
            # Código receita INSS
            # Prioridade:
            # 1. Entidade sem fins lucrativos (CNAE 9700-5/00) → 108253
            # 2. NÃO optante Simples + NÃO MEI → 108251
            # 3. Optante Simples + CNAE Especial (411-813) → 108251
            # 4. Optante Simples + CNAE Regular → 108251
            # 5. Padrão → 108251
            if is_entidade_sem_fins_lucrativos:
                cod_receita_inss = '108253'
                logging.info(f"   📝 Código Receita INSS (Entidade sem fins lucrativos CNAE 9700-5/00): {cod_receita_inss}")
            elif optante_simples is False and optante_mei is False:
                info_cr_contrib_inss = next((c for c in calc_trib_period.infoCRContrib if c.tpCR == "108251"), None)
                cod_receita_inss = info_cr_contrib_inss.descrRec if info_cr_contrib_inss and info_cr_contrib_inss.descrRec else '108251'
                logging.info(f"   📝 Código Receita INSS (NÃO Optante - via SERPRO): {cod_receita_inss}")
            elif optante_simples is True and is_cnae_especial_simples:
                cod_receita_inss = '108251'
                logging.info(f"")
                logging.info(f"🏗️ OPTANTE SIMPLES + CNAE ESPECIAL DETECTADO:")
                logging.info(f"   CNAE {cnae_3_digitos} está na lista de CNAEs especiais para Simples Nacional")
                logging.info(f"   📝 Código Receita INSS (Optante Simples + CNAE Especial): {cod_receita_inss}")
            else:
                info_cr_contrib_inss = next((c for c in calc_trib_period.infoCRContrib if c.tpCR == "108251"), None)
                cod_receita_inss = info_cr_contrib_inss.descrRec if info_cr_contrib_inss and info_cr_contrib_inss.descrRec else '108251'
                logging.info(f"   📝 Código Receita INSS (padrão): {cod_receita_inss}")
        
            result = {
                "cpf": cleaned_cpf,
                "proceso": ide_proc_nr,
                "periodo": period.replace(day=1),
                "codfpas": cod_fpas,
                "cod_terc": cnae_data.cod_terc if cnae_data.cod_terc else '',
                "basecal": vr_bc_cp_mensal,
                "basecaldec": vr_bc_cp_13,
                "insscal": vr_inss_mensal,
                "inssdec": vr_inss_13,
                "insstotal": (vr_inss_mensal + vr_inss_13),
                "codreceitainss": cod_receita_inss
            }
        
            ano_periodo = period.year
            gilrat_percentual_final = percentual_gilrat_ajustado_por_ano.get(ano_periodo, Decimal("0.0000"))
            
            gilrat_valor_monetario = base_calculo_total * gilrat_percentual_final
            result["gilrat"] = gilrat_valor_monetario.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
            
            logging.info(f"")
            logging.info(f"⚡ CÁLCULO GILRAT:")
            logging.info(f"   Ano: {ano_periodo}")
            logging.info(f"   RAT Original: {rat_original}%")
            logging.info(f"   FAE: {aliquota_fae}")
            logging.info(f"   Percentual Final: {gilrat_percentual_final}")
            logging.info(f"   Base: R$ {base_calculo_total:,.2f}")
            logging.info(f"   GILRAT = R$ {base_calculo_total:,.2f} × {gilrat_percentual_final} = R$ {result['gilrat']:,.2f}")
        
            # ========================================
            # DETERMINAÇÃO CÓDIGO DE RECEITA GILRAT via API SERPRO
            # ========================================
            # Código receita GILRAT baseado em Simples Nacional/MEI (API SERPRO)
            # 01=164651 (empresa normal), 02=164659 (doméstico), 03=164652 (SIMPLES concomitante), 04=114152 (adicional SIMPLES)
            # Prioridade:
            # 1. Entidade sem fins lucrativos → 164651
            # 2. NÃO optante → 164651
            # 3. Optante Simples + CNAE Especial → 164652
            # 4. Padrão → 164651
            if is_entidade_sem_fins_lucrativos:
                result["codreceitagilrat"] = '164651'
                logging.info(f"   📝 Código Receita GILRAT (Entidade sem fins lucrativos CNAE 9700-5/00): 164651")
            elif optante_simples is False and optante_mei is False:
                result["codreceitagilrat"] = '164651'
                logging.info(f"   📝 Código Receita GILRAT (NÃO Optante - via SERPRO): 164651")
            elif optante_simples is True and is_cnae_especial_simples:
                result["codreceitagilrat"] = '164652'
                logging.info(f"   📝 Código Receita GILRAT (Optante Simples + CNAE Especial): 164652")
            else:
                # Usar código padrão 164651 (codtp=01) para empresas normais
                result["codreceitagilrat"] = '164651'
                logging.info(f"   📝 Código Receita GILRAT (padrão): 164651")
            
            # ========================================
            # CÁLCULO ESPECIAL PARA MEI
            # ========================================
            # Se a empresa é MEI (optante_mei = True), aplicar cálculo simplificado:
            # - Contribuição patronal = (vrBcCpMensal + vrBcCp13) × 3%
            # - Código receita patronal = 113857
            # - Código receita INSS = 108257
            # - Não calcula contribuições de terceiros (FPAS)
            optante_mei = getattr(ide_empregador, 'optante_mei', False) or False
            
            if optante_mei:
                logging.info(f"")
                logging.info(f"🏪 EMPRESA MEI DETECTADA - CÁLCULO SIMPLIFICADO:")
                logging.info(f"   Percentual MEI: 3%")
                logging.info(f"   Base Total: R$ {base_calculo_total:,.2f}")
                
                # Cálculo MEI: 3% sobre a base de cálculo total
                percentual_mei = Decimal("0.03")
                contrib_patronal_mei = (base_calculo_total * percentual_mei).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                
                logging.info(f"   Contrib. Patronal MEI = R$ {base_calculo_total:,.2f} × 3% = R$ {contrib_patronal_mei:,.2f}")
                
                result["contribpatronal"] = contrib_patronal_mei
                result["contribpatrondecreceita"] = '113857'
                result["codreceitainss"] = '108257'
                result["insstotal"] = (vr_inss_mensal + vr_inss_13).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                
                # MEI não tem GILRAT nem contribuições de terceiros
                result["gilrat"] = Decimal("0.00")
                result["codreceitagilrat"] = ''
                
                logging.info(f"   📝 Código Receita Patronal: 113857")
                logging.info(f"   📝 Código Receita INSS: 108257")
                logging.info(f"   ✅ GILRAT: R$ 0,00 (MEI não paga)")
                logging.info(f"   ✅ Terceiros: R$ 0,00 (MEI não paga)")
                
                # Pular loop de contribuições FPAS para MEI
                all_result_calcs.append(result)
                logging.info(f"   ✅ Período {period_str} calculado (MEI)")
                continue
            
            # ========================================
            # CÁLCULO PADRÃO (NÃO MEI)
            # ========================================
            logging.info(f"")
            logging.info(f"🧮 CÁLCULO DAS CONTRIBUIÇÕES FPAS:")
            
            total_terceiros = Decimal("0.00")
            
            for contribuicao in fpas_contribuicoes:
                percentual_fpas = contribuicao.percentual / Decimal('100')
                valor_calculado_fpas = base_calculo_total * percentual_fpas
                
                # Mapeamento de tipo_contribuicao para campo do modelo
                # Inclui variações de case encontradas no banco de dados
                mapping = {
                    'Prev. Social': 'contribpatronal', 
                    'Salário- Educação': 'saleduc', 
                    'Incra': 'incra',
                    'SENAI': 'senai', 'Senai': 'senai', 
                    'SESI': 'sesi', 'Sesi': 'sesi', 
                    'Sebrae': 'sebrae', 
                    'SENAC': 'senac', 'Senac': 'senac', 
                    'SESC': 'sesc', 'Sesc': 'sesc',
                    'DPC': 'dpc', 
                    'Fundaerov': 'fundaerov', 'Fundo Aeroviário': 'fundaerov',
                    'Sest': 'sest', 
                    'Senat': 'senat', 
                    'SENAR': 'senar', 'Senar': 'senar', 
                    'SESCOOP': 'sescoop', 'Sescoop': 'sescoop'
                }
                receita_mapping = {
                    'Prev. Social': 'contribpatrondecreceita', 
                    'Salário- Educação': 'saleducreceita', 
                    'Incra': 'incrareceita',
                    'SENAI': 'senaireceita', 'Senai': 'senaireceita', 
                    'SESI': 'sesireceita', 'Sesi': 'sesireceita', 
                    'Sebrae': 'sebraireceita', 
                    'SENAC': 'senacreceita', 'Senac': 'senacreceita',
                    'SESC': 'sescreceita', 'Sesc': 'sescreceita', 
                    'DPC': 'dpcreceita', 
                    'Fundaerov': 'fundaerocreceita', 'Fundo Aeroviário': 'fundaerocreceita',
                    'Sest': 'sestreceita',
                    'Senat': 'senatreceita', 
                    'SENAR': 'senarreceita', 'Senar': 'senarreceita', 
                    'SESCOOP': 'sescoopreceita', 'Sescoop': 'sescoopreceita'
                }
                
                field_name = mapping.get(contribuicao.tipo_contribuicao.strip())
                receita_field_name = receita_mapping.get(contribuicao.tipo_contribuicao.strip())

                if field_name:
                    result[field_name] = valor_calculado_fpas.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                    logging.info(f"   • {contribuicao.tipo_contribuicao}: {contribuicao.percentual}% de R$ {base_calculo_total:,.2f} = R$ {valor_calculado_fpas:,.2f}")
                
                if receita_field_name:
                    result[receita_field_name] = contribuicao.cod_receita or ''
                    logging.info(f"     📝 Código Receita: {contribuicao.cod_receita or 'N/A'}")

            logging.info(f"\n🧮 CÁLCULO DAS CONTRIBUIÇÕES FPAS CONCLUÍDO")
            
            # ========== REGRA ESPECIAL: OPTANTE SIMPLES + CNAE ESPECIAL ==========
            # Para Optantes Simples Nacional com CNAEs especiais (411, 412, 421, etc.)
            # Aplicar códigos de receita diferenciados
            if optante_simples is True and is_cnae_especial_simples:
                logging.info(f"")
                logging.info(f"🏗️ APLICANDO CÓDIGOS ESPECIAIS - OPTANTE SIMPLES + CNAE {cnae_3_digitos}")
                logging.info(f"   ⚠️ Sobrescrevendo códigos de receita:")
                logging.info(f"   • INSS Segurado: {result.get('codreceitainss', 'N/A')} → 108251")
                logging.info(f"   • Contrib. Patronal: {result.get('contribpatrondecreceita', 'N/A')} → 113853")
                logging.info(f"   • GILRAT: {result.get('codreceitagilrat', 'N/A')} → 164652")
                
                # Aplicar códigos especiais
                result["codreceitainss"] = '108251'
                result["contribpatrondecreceita"] = '113853'
                result["codreceitagilrat"] = '164652'
                
                # TODO: FAE (Fundo de Apoio ao Trabalhador) - código 114152
                # Campos 'fae' e 'faereceita' não existem no modelo ResultCalc/parcelamento
                # Será necessário criar migration para adicionar esses campos
                # Por enquanto, apenas logando:
                aliquota_fae_empregador = getattr(ide_empregador, 'fae_id', None)
                if aliquota_fae_empregador and hasattr(aliquota_fae_empregador, 'aliquota'):
                    percentual_fae = Decimal(str(aliquota_fae_empregador.aliquota)) / Decimal('100')
                    valor_fae = (base_calculo_total * percentual_fae).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                    logging.info(f"   • FAE: {aliquota_fae_empregador.aliquota}% de R$ {base_calculo_total:,.2f} = R$ {valor_fae:,.2f}")
                    logging.info(f"     📝 Código Receita FAE: 114152 (campo não existe no modelo - TODO)")
                
                logging.info(f"   ✅ Códigos OPTANTE SIMPLES + CNAE ESPECIAL aplicados com sucesso")
            # ======================================================================
            
            # ========== REGRA ESPECIAL: DOMÉSTICO (CNAE 9700500) ==========
            # Para empregadores domésticos, usar códigos de receita específicos
            if cleaned_cnae == '9700500':
                logging.info(f"\n🏠 CNAE DOMÉSTICO DETECTADO (9700500)")
                logging.info(f"   ⚠️ Sobrescrevendo códigos de receita padrão:")
                logging.info(f"   • Contrib. Patronal: {result.get('contribpatrondecreceita', 'N/A')} → 113858")
                logging.info(f"   • GILRAT: {result.get('codreceitagilrat', 'N/A')} → 164659")
                logging.info(f"   • INSS Segurado: {result.get('codreceitainss', 'N/A')} → 108253")
                
                result["contribpatrondecreceita"] = '113858'
                result["codreceitagilrat"] = '164659'
                result["codreceitainss"] = '108253'
                
                logging.info(f"   ✅ Códigos DOMÉSTICO aplicados com sucesso")
            # ==============================================================

            all_result_calcs.append(result)
        
        logging.info(f"\n📋 RESULTADO DO PERÍODO ADICIONADO À LISTA")
        logging.info(f"   Total de períodos processados: {len(all_result_calcs)}")
        
        all_installments = []
        if params.has_installment:
            logging.info(f"\n💳 INICIANDO CÁLCULO DE PARCELAMENTO")
            logging.info(f"   Tipo: {params.installment_type}")
            logging.info(f"   Número de parcelas: {params.num_installments}")
            logging.info(f"   Período de pagamento: {params.per_apur_pgto or 'Usar período do cálculo'}")
            def get_payment_date(start_period: date, month_offset: int) -> date:
                year = start_period.year
                month = start_period.month + month_offset
                while month > 12:
                    month -= 12
                    year += 1
                return date(year, month, 1)

            numeric_fields_to_distribute = [
                "basecal", "basecaldec", "insscal", "inssdec", "insstotal",
                "gilrat", "contribpatronal", "saleduc", "incra", "senai", "sesi",
                "sebrae", "senac", "sesc", "dpc", "fundaerov", "sest", "senat",
                "senar", "sescoop"
            ]

            for rc in all_result_calcs:
                start_date_for_installments = datetime.strptime(params.per_apur_pgto, "%m/%Y").date() if params.per_apur_pgto else rc['periodo']
                
                rc_non_numeric_data = {key: rc.get(key) for key in rc if key not in numeric_fields_to_distribute}

                if params.installment_type == 'judicial':
                    logging.info(f"\n   📊 PARCELAMENTO JUDICIAL (Distribuição igualitária)")
                    effective_num_installments = params.num_installments if params.num_installments and params.num_installments > 0 else 1
                    logging.info(f"   Parcelas efetivas: {effective_num_installments}")
                    
                    # Calculate all installments; adjust last one for rounding
                    installments_for_this_rc = []
                    for i in range(effective_num_installments):
                        new_parcela = {**rc_non_numeric_data, 'parcela': i + 1, 'mesano_pagto': get_payment_date(start_date_for_installments, i)}
                        is_last = (i == effective_num_installments - 1)
                        for field in numeric_fields_to_distribute:
                            if is_last:
                                # For last installment, calculate what's needed to match original total
                                original_value = rc.get(field, Decimal("0.00"))
                                sum_of_previous = sum(p[field] for p in installments_for_this_rc)
                                new_parcela[field] = original_value - sum_of_previous
                            else:
                                new_parcela[field] = (rc.get(field, Decimal("0.00")) / effective_num_installments).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                        installments_for_this_rc.append(new_parcela)
                        logging.info(f"      Parcela {i+1}/{effective_num_installments}: Data={get_payment_date(start_date_for_installments, i)}")
                    
                    all_installments.extend(installments_for_this_rc)
                    logging.info(f"   ✅ {len(installments_for_this_rc)} parcelas judiciais criadas")

                elif params.installment_type == 'cpc916':
                    logging.info(f"\n   ⚖️ PARCELAMENTO ART. 916 CPC (30% entrada + saldo parcelado)")
                    # Para CPC916 (Art. 916), usar mínimo 6 parcelas para os 70% restantes (total 7: 30% + 6x)
                    # Se num_installments for menor que 2, usar padrão de 6
                    effective_num_installments_cpc = params.num_installments if params.num_installments and 2 <= params.num_installments <= 6 else 6
                    logging.info(f"   Entrada (30%): Data={start_date_for_installments}")
                    logging.info(f"   Saldo (70%): {effective_num_installments_cpc} parcelas")
                    
                    # Calculate down payment (30%)
                    down_payment_parcela = {**rc_non_numeric_data, 'parcela': 0, 'mesano_pagto': start_date_for_installments}
                    for field in numeric_fields_to_distribute:
                        down_payment_parcela[field] = (rc.get(field, Decimal("0.00")) * Decimal("0.30")).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                    all_installments.append(down_payment_parcela)
                    logging.info(f"      Parcela 0 (Entrada 30%): R$ {down_payment_parcela.get('insstotal', 0):,.2f}")

                    # Calculate remaining 70% in installments; adjust last one for rounding
                    installments_70_for_this_rc = []
                    for i in range(effective_num_installments_cpc):
                        new_parcela = {**rc_non_numeric_data, 'parcela': i + 1, 'mesano_pagto': get_payment_date(start_date_for_installments, i + 1)}
                        is_last = (i == effective_num_installments_cpc - 1)
                        for field in numeric_fields_to_distribute:
                            remaining_70_percent = rc.get(field, Decimal("0.00")) * Decimal("0.70")
                            if is_last:
                                # For last installment, calculate what's needed to match 70% total
                                sum_of_previous_70 = down_payment_parcela[field] + sum(p[field] for p in installments_70_for_this_rc)
                                new_parcela[field] = rc.get(field, Decimal("0.00")) - sum_of_previous_70
                            else:
                                new_parcela[field] = (remaining_70_percent / effective_num_installments_cpc).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                        installments_70_for_this_rc.append(new_parcela)
                        logging.info(f"      Parcela {i+1}/{effective_num_installments_cpc}: Data={get_payment_date(start_date_for_installments, i + 1)}")
                    
                    all_installments.extend(installments_70_for_this_rc)
                    logging.info(f"   ✅ Parcelamento CPC916 criado: 1 entrada + {len(installments_70_for_this_rc)} parcelas")
        
        logging.info(f"\n" + "="*80)
        logging.info(f"✅ CÁLCULO PREVIEW FINALIZADO COM SUCESSO")
        logging.info(f"   Total de períodos calculados: {len(all_result_calcs)}")
        logging.info(f"   Total de parcelas geradas: {len(all_installments)}")
        logging.info(f"="*80)
        
        return {"result_calcs": all_result_calcs, "parcelamentos": all_installments}

    except Exception as e:
        logging.error(f"[PREVIEW-CALC-ERROR] Ocorreu um erro: {e}", exc_info=True)
        raise e

def calculate_and_store(cpf: str, db: Session, has_installment: bool = False, installment_type: Optional[str] = None, num_installments: Optional[int] = None, per_apur_pgto: Optional[str] = None):
    """
    Calculates and stores the tributary contributions for a given CPF.
    This function will read the necessary data, perform calculations,
    and save the results into the ResultCalc table.
    """
    logging.info("="*50)
    logging.info(f"[CALC-STEP] INICIANDO CÁLCULO PARA CPF: {cpf}")
    logging.info(f"[CALC-STEP] Parâmetros de Parcelamento: has_installment={has_installment}, installment_type={installment_type}, num_installments={num_installments}")
    
    cleaned_cpf = "".join(filter(str.isdigit, cpf))
    if not cleaned_cpf:
        logging.error("[CALC-ERROR] CPF inválido fornecido.")
        raise ValueError("Invalid CPF provided")

    try:
        logging.info(f"[CALC-STEP] Buscando dados do trabalhador (IdeTrab) com CPF: {cleaned_cpf}")
        ide_trab = db.query(models.IdeTrab).filter(models.IdeTrab.cpfTrab == cleaned_cpf).first()
        if not ide_trab:
            logging.error(f"[CALC-ERROR] Nenhum trabalhador encontrado com CPF {cleaned_cpf}")
            raise ValueError(f"No worker found with CPF {cleaned_cpf}")
        logging.info("[CALC-STEP] >> Trabalhador encontrado.")
        
        evt_cont_proc = ide_trab.evtContProc
        if not evt_cont_proc:
            logging.error(f"[CALC-ERROR] Nenhum evento de processo encontrado para o trabalhador com CPF {cleaned_cpf}")
            raise ValueError(f"No process event found for worker with CPF {cleaned_cpf}")
        logging.info("[CALC-STEP] >> Evento de processo encontrado.")
        
        ide_empregador = evt_cont_proc.ideEmpregador
        if not ide_empregador:
            logging.error(f"[CALC-ERROR] Nenhum empregador encontrado para o trabalhador com CPF {cleaned_cpf}")
            raise ValueError(f"No employer found for worker with CPF {cleaned_cpf}")
        logging.info(f"[CALC-STEP] >> Empregador encontrado. CNAE: {ide_empregador.codCNAE}, FAE ID: {ide_empregador.fae_id}")
        
        ide_proc = evt_cont_proc.ideProc
        if not ide_proc:
            logging.error(f"[CALC-ERROR] Nenhum processo encontrado para o trabalhador com CPF {cleaned_cpf}")
            raise ValueError(f"No process found for worker with CPF {cleaned_cpf}")
        logging.info(f"[CALC-STEP] >> Processo encontrado: {ide_proc.nrProc}")
        
        # Obter critérios FPAS do ideEmpregador
        coop = getattr(ide_empregador, 'coop', 'N') or 'N'
        ccp = getattr(ide_empregador, 'ccp', 'N') or 'N'
        agro = getattr(ide_empregador, 'agro', 'N') or 'N'
        setor = getattr(ide_empregador, 'setor', 'industria') or 'industria'
        
        cleaned_cnae = "".join(filter(str.isdigit, ide_empregador.codCNAE))
        logging.info(f"[CALC-STEP] Buscando dados do CNAE com código: {cleaned_cnae}")
        
        # Verificar se o CNAE possui múltiplos registros
        cnae_records = db.query(models.Cnae).filter(models.Cnae.codcnae == cleaned_cnae).all()
        
        if not cnae_records:
            logging.error(f"[CALC-ERROR] Dados do CNAE não encontrados para o código {cleaned_cnae}")
            raise ValueError(f"CNAE data not found for code {cleaned_cnae}")
        
        # Lógica de seleção do CNAE/FPAS baseada nos critérios e coluna "tipo":
        # Ordem de prioridade:
        # 1. coop = 'S' → tipo contém 'Cooperativa'
        # 2. ccp = 'S' → tipo contém 'Rural (Folha de Pagamento)' #Rural (Folha de Pagamento)
        # 3. agro = 'S' → tipo contém 'Agroindústria'
        # 4. Todos = 'N' → tipo é NULL/vazio (padrão)
        # 
        # Quando há múltiplos registros do mesmo tipo, usar 'setor' para decidir:
        # - setor = 'industria' → FPAS 507 (Indústria/Construção Civil)
        # - setor = 'comercio' → FPAS 515 (Serviços/Outros)
        
        cnae_data = None
        target_fpas_by_setor = '507' if setor == 'industria' else '515'
        tipo_selecionado = None  # Para mensagem de erro
        
        if len(cnae_records) > 1:
            # CNAE tem múltiplos registros - aplicar lógica de seleção pelo campo "tipo"
            candidates = []
            
            if coop == 'S':
                candidates = [c for c in cnae_records if c.tipo and 'Cooperativa' in c.tipo]
                tipo_selecionado = 'Cooperativa'
                logging.info(f"[CALC-STEP] >> Buscando CNAE com tipo='Cooperativa'")
            elif ccp == 'S':
#                candidates = [c for c in cnae_records if c.tipo and 'Rural (Folha de Pagamento)' in c.tipo]
#                tipo_selecionado = 'Rural (Folha de Pagamento)'
#                logging.info(f"[CALC-STEP] >> Buscando CNAE com tipo='Rural (Folha de Pagamento)'")
                candidates = [c for c in cnae_records if c.tipo and 'Rural (Folha de Pagamento)' in c.tipo]
                tipo_selecionado = 'Rural (Folha de Pagamento)'
                logging.info(f"[CALC-STEP] >> Buscando CNAE com tipo='Rural (Folha de Pagamento)'")
            elif agro == 'S':
                candidates = [c for c in cnae_records if c.tipo and 'Agroind' in c.tipo]
                tipo_selecionado = 'Agroindústria'
                logging.info(f"[CALC-STEP] >> Buscando CNAE com tipo='Agroindústria'")
            else:
                # Todos = 'N' → buscar registros com tipo NULL/vazio (padrão)
                candidates = [c for c in cnae_records if not c.tipo or c.tipo.strip() == '']
                tipo_selecionado = 'Padrão'
                logging.info(f"[CALC-STEP] >> Buscando CNAE com tipo=NULL (padrão)")
            
            # Verificar se encontrou candidatos para o tipo selecionado
            if not candidates:
                # Não existe registro com esse tipo - lançar erro
                tipos_disponiveis = list(set([c.tipo if c.tipo else 'Padrão' for c in cnae_records]))
                raise ValueError(f"O CNAE {cleaned_cnae} não possui enquadramento para '{tipo_selecionado}'. Tipos disponíveis: {tipos_disponiveis}")
            
            if len(candidates) > 1:
                # Múltiplos candidatos do mesmo tipo - tentar usar setor para decidir
                # Primeiro tenta o FPAS do setor selecionado
                cnae_data = next((c for c in candidates if c.codfpas == target_fpas_by_setor), None)
                if cnae_data:
                    logging.info(f"[CALC-STEP] >> Múltiplos candidatos. Selecionado por setor='{setor}': FPAS={cnae_data.codfpas}")
                else:
                    # FPAS do setor não existe para esse tipo
                    # Para tipos especiais (Cooperativa, Rural (Folha de Pagamento), etc), usar lógica especial:
                    # - Indústria → preferir FPAS 507
                    # - Serviços/Outros → preferir FPAS 787 (atividades rurais)
                    if tipo_selecionado != 'Padrão':
                        fpas_disponiveis = [c.codfpas for c in candidates]
                        if setor == 'industria' and '507' in fpas_disponiveis:
                            cnae_data = next((c for c in candidates if c.codfpas == '507'), None)
                        elif setor == 'comercio' and '787' in fpas_disponiveis:
                            cnae_data = next((c for c in candidates if c.codfpas == '787'), None)
                        else:
                            cnae_data = candidates[0]
                        logging.info(f"[CALC-STEP] >> Tipo especial '{tipo_selecionado}' sem FPAS {target_fpas_by_setor}. Usando FPAS={cnae_data.codfpas}")
                    else:
                        # Tipo padrão - lançar erro pois setor deve corresponder
                        fpas_disponiveis = [c.codfpas for c in candidates]
                        setor_label = 'Indústria/Construção Civil' if setor == 'industria' else 'Serviços/Outros'
                        raise ValueError(f"O CNAE {cleaned_cnae} com tipo '{tipo_selecionado}' não possui FPAS para '{setor_label}' (FPAS {target_fpas_by_setor}). FPAS disponíveis: {fpas_disponiveis}")
            else:
                # Apenas 1 candidato - verificar se o setor está de acordo
                cnae_data = candidates[0]
                # Se o usuário selecionou um setor específico e o FPAS não corresponde, avisar
                # Mas só validar se houver mais de um FPAS possível para o CNAE (ou seja, o setor importa)
                fpas_padroes = ['507', '515']
                if cnae_data.codfpas in fpas_padroes and cnae_data.codfpas != target_fpas_by_setor:
                    # Verificar se existe outro registro do mesmo CNAE com FPAS diferente (mesmo que tipo diferente)
                    outros_fpas = [c.codfpas for c in cnae_records if c.codfpas != cnae_data.codfpas]
                    if target_fpas_by_setor in outros_fpas:
                        setor_label = 'Indústria/Construção Civil' if setor == 'industria' else 'Serviços/Outros'
                        raise ValueError(f"O CNAE {cleaned_cnae} com tipo '{tipo_selecionado}' possui FPAS {cnae_data.codfpas}, não FPAS {target_fpas_by_setor} ({setor_label}).")
                logging.info(f"[CALC-STEP] >> CNAE selecionado: tipo='{cnae_data.tipo}', FPAS={cnae_data.codfpas}")
        else:
            # CNAE tem apenas um registro
            cnae_data = cnae_records[0]
            logging.info(f"[CALC-STEP] >> CNAE com registro único: FPAS={cnae_data.codfpas}")
        
        cod_fpas = cnae_data.codfpas
        rat_original = cnae_data.rat
        logging.info(f"[CALC-STEP] >> Dados CNAE encontrados: codfpas={cod_fpas}, rat_original={rat_original}")
        
        logging.info(f"[CALC-STEP] Buscando dados da tabela FAE com id: {ide_empregador.fae_id}")
        fae_data = db.query(models.Fae).filter(models.Fae.id == ide_empregador.fae_id).first()
        aliquota_fae = fae_data.aliquota if fae_data else Decimal("0.0000")
        logging.info(f"[CALC-STEP] >> Alíquota FAE encontrada: {aliquota_fae}")

        logging.info("[CALC-STEP] Buscando períodos de cálculo (perRef).")
        periods_raw = db.query(distinct(models.CalcTrib.perRef)).filter(models.CalcTrib.ide_trab_id == ide_trab.id).all()
        if not periods_raw:
            logging.warning("[CALC-WARN] Nenhum período encontrado para calcular.")
            return
        logging.info(f"[CALC-STEP] >> {len(periods_raw)} períodos encontrados.")

        periods = [datetime.strptime(p[0], "%m/%Y").date() for p in periods_raw]
        years_to_calculate = sorted(list({period.year for period in periods}))

        logging.info("[CALC-STEP] Calculando percentual GILRAT ajustado por ano...")
        percentual_gilrat_ajustado_por_ano = {}
        for year in years_to_calculate:
            logging.info(f"  [SUB-STEP] Verificando ajuste para o ano: {year}")
            ajuste_gilrat_data = db.query(models.AjusteGilrat).filter(
                models.AjusteGilrat.ano == year,
                models.AjusteGilrat.cpffuncionario == cleaned_cpf
            ).first()
            percentual_ajuste = ajuste_gilrat_data.percentual if ajuste_gilrat_data else Decimal('1.0000')
            logging.info(f"    [DETAIL] Percentual de ajuste encontrado: {percentual_ajuste}")

            # Fórmula: (RAT * FAP) + FAE
            # Converter RAT de percentual (ex: 3) para decimal (ex: 0.03)
            rat_decimal = rat_original / Decimal('100')
            gilrat_percentual_final = (rat_decimal * percentual_ajuste) + aliquota_fae
            percentual_gilrat_ajustado_por_ano[year] = gilrat_percentual_final.quantize(Decimal("0.000000"), rounding=ROUND_HALF_UP)
            
            logging.info(f"  [SUB-STEP] CÁLCULO PERCENTUAL GILRAT FINAL PARA {year}:")
            logging.info(f"    [DETAIL] RAT Original (de CNAE): {rat_original}")
            logging.info(f"    [DETAIL] Percentual Ajuste (FAP): {percentual_ajuste}")
            logging.info(f"    [DETAIL] Alíquota FAE: {aliquota_fae}")
            logging.info(f"    [FORMULA] ({rat_original} * {percentual_ajuste}) + {aliquota_fae} = {gilrat_percentual_final}")
            logging.info(f"  [SUB-STEP] >> Percentual final para {year}: {gilrat_percentual_final}")
        
        logging.info("[CALC-STEP] Buscando contribuições FPAS...")
        logging.info(f"[CALC-STEP] >> Critérios empregador: codfpas={cod_fpas}, cod_terc={cnae_data.cod_terc}, coop={coop}, ccp={ccp}, agro={agro}")
        
        # Buscar contribuições FPAS por codfpas, cod_terc (do CNAE) e coop
        # O filtro por cod_terc é essencial para evitar que registros individuais de terceiros
        # (com percentuais menores, ex: 2.5%) sobrescrevam a contribuição patronal correta (ex: 20%)
        fpas_contribuicoes = db.query(models.Fpas).filter(
            models.Fpas.codfpas == cod_fpas,
            models.Fpas.cod_terc == cnae_data.cod_terc,
            models.Fpas.coop == coop
        ).all()
        if not fpas_contribuicoes:
            logging.error(f"[CALC-ERROR] Nenhuma contribuição FPAS encontrada para o código {cod_fpas} com coop={coop}.")
            raise ValueError(f"No FPAS contributions found for code {cod_fpas} with coop={coop}.")
        logging.info(f"[CALC-STEP] >> {len(fpas_contribuicoes)} contribuições FPAS encontradas.")
        
        logging.info(f"[CALC-STEP] Deletando resultados de cálculos anteriores para CPF {cleaned_cpf} e processo {ide_proc.nrProc}")
        db.query(models.ResultCalc).filter(
            models.ResultCalc.cpf == cleaned_cpf,
            models.ResultCalc.proceso == ide_proc.nrProc
        ).delete(synchronize_session=False)
        logging.info(f"[CALC-STEP] >> Resultados anteriores deletados.")

        logging.info("="*20 + " INÍCIO DO LOOP DE CÁLCULO POR PERÍODO " + "="*20)
        for period in periods:
            period_str = period.strftime("%m/%Y")
            logging.info(f"\n[PERIOD-LOOP] Processando período: {period_str}")
            
            calc_trib_period = db.query(models.CalcTrib).filter(
                models.CalcTrib.ide_trab_id == ide_trab.id,
                models.CalcTrib.perRef == period_str
            ).first()

            if not calc_trib_period:
                logging.warning(f"[PERIOD-LOOP-WARN] Nenhum CalcTrib encontrado para {period_str}. Pulando.")
                continue

            vr_bc_cp_mensal = calc_trib_period.vrBcCpMensal or Decimal("0.00")
            vr_inss_mensal = calc_trib_period.vrinss or Decimal("0.00")
            vr_bc_cp_13 = calc_trib_period.vrBcCp13 or Decimal("0.00")
            vr_inss_13 = calc_trib_period.vrinss13 or Decimal("0.00")
            base_calculo_total = vr_bc_cp_mensal + vr_bc_cp_13
            logging.info(f"[PERIOD-LOOP] >> Bases de Cálculo: Mensal={vr_bc_cp_mensal}, 13º={vr_bc_cp_13}, Total={base_calculo_total}")
            logging.info(f"[PERIOD-LOOP] >> Valores INSS: Mensal={vr_inss_mensal}, 13º={vr_inss_13}")
            
            # ==========================================================================
            # CÁLCULO ESPECIAL PARA MEI (Microempreendedor Individual)
            # Se optante_mei = True, aplica 3% sobre a base de cálculo total
            # e não calcula contribuições FPAS nem terceiros
            # ==========================================================================
            optante_mei = getattr(ide_empregador, 'optante_mei', False) or False
            
            if optante_mei:
                logging.info(f"[PERIOD-LOOP] >> 🏪 EMPRESA MEI DETECTADA - Aplicando cálculo simplificado 3%")
                
                # Cálculo MEI: 3% sobre a base de cálculo total (mensal + 13º)
                percentual_mei = Decimal("0.03")
                contrib_patronal_mei = (base_calculo_total * percentual_mei).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                
                logging.info(f"[PERIOD-LOOP] >> Base de cálculo total: {base_calculo_total}")
                logging.info(f"[PERIOD-LOOP] >> Percentual MEI: 3%")
                logging.info(f"[PERIOD-LOOP] >> Contribuição patronal MEI: {contrib_patronal_mei}")
                
                # Criar resultado simplificado para MEI
                result = models.ResultCalc(
                    cpf=cleaned_cpf,
                    proceso=ide_proc.nrProc,
                    periodo=datetime.strptime(period_str, "%m/%Y").date().replace(day=1),
                    basecal=vr_bc_cp_mensal,
                    basecaldec=vr_bc_cp_13,
                    insscal=vr_inss_mensal,
                    inssdec=vr_inss_13,
                    insstotal=(vr_inss_mensal + vr_inss_13),
                    codreceitainss='108257',  # Código receita MEI
                    contribpatronal=contrib_patronal_mei,
                    contribpatrondecreceita='113857',  # Código receita patronal MEI
                    gilrat=Decimal("0.00"),  # MEI não tem GILRAT
                    codreceitagilrat=''  # MEI não tem código GILRAT
                )
                
                logging.info(f"[PERIOD-LOOP] >> Objeto ResultCalc MEI para o período {period_str}: contribpatronal={contrib_patronal_mei}, codreceitainss=108257, contribpatrondecreceita=113857")
                db.add(result)
                continue  # Pular para o próximo período (não calcula FPAS/terceiros)
            
            # ========================================
            # DETERMINAÇÃO CÓDIGO DE RECEITA INSS via API SERPRO
            # ========================================
            # Verificar Simples Nacional e MEI (já consultado via API SERPRO)
            optante_simples = getattr(ide_empregador, 'optante_simples', None)
            optante_mei_check = getattr(ide_empregador, 'optante_mei', None)
            cnae_limpo = "".join(filter(str.isdigit, ide_empregador.codCNAE or ""))
            is_entidade_sem_fins_lucrativos = cnae_limpo == "9700500"
            
            logging.info(f"[PERIOD-LOOP] >> Simples Nacional: {optante_simples}, MEI: {optante_mei_check}, CNAE: {cnae_limpo}, Entidade sem fins lucrativos: {is_entidade_sem_fins_lucrativos}")
            
            # Código receita INSS
            # Se NÃO é optante Simples Nacional E NÃO é MEI E CNAE <> 9700-5/00 → código padrão
            # Se é entidade sem fins lucrativos (CNAE 9700-5/00) → código especial 108253
            if is_entidade_sem_fins_lucrativos:
                cod_receita_inss = '108253'
                logging.info(f"[PERIOD-LOOP] >> Código Receita INSS (Entidade sem fins lucrativos CNAE 9700-5/00): {cod_receita_inss}")
            elif optante_simples is False and optante_mei_check is False:
                info_cr_contrib_inss = db.query(models.InfoCRContrib).filter(
                    models.InfoCRContrib.calc_trib_id == calc_trib_period.id,
                    models.InfoCRContrib.tpCR == 108251
                ).first()
                cod_receita_inss = info_cr_contrib_inss.descrRec if info_cr_contrib_inss and info_cr_contrib_inss.descrRec else '108251'
                logging.info(f"[PERIOD-LOOP] >> Código Receita INSS (NÃO Optante - via SERPRO): {cod_receita_inss}")
            else:
                info_cr_contrib_inss = db.query(models.InfoCRContrib).filter(
                    models.InfoCRContrib.calc_trib_id == calc_trib_period.id,
                    models.InfoCRContrib.tpCR == 108251
                ).first()
                cod_receita_inss = info_cr_contrib_inss.descrRec if info_cr_contrib_inss and info_cr_contrib_inss.descrRec else '108251'
                logging.info(f"[PERIOD-LOOP] >> Código Receita INSS (padrão): {cod_receita_inss}")
        
            result = models.ResultCalc(
                cpf=cleaned_cpf,
                proceso=ide_proc.nrProc,
                periodo=datetime.strptime(period_str, "%m/%Y").date().replace(day=1),
                basecal=vr_bc_cp_mensal,
                basecaldec=vr_bc_cp_13,
                insscal=vr_inss_mensal,
                inssdec=vr_inss_13,
                insstotal=(vr_inss_mensal + vr_inss_13),
                codreceitainss=cod_receita_inss
            )
        
            logging.info("[PERIOD-LOOP] --- Calculando GILRAT ---")
            ano_periodo = period.year
            gilrat_percentual_final = percentual_gilrat_ajustado_por_ano.get(ano_periodo, Decimal("0.0000"))
            logging.info(f"[PERIOD-LOOP] >> Usando percentual GILRAT para o ano {ano_periodo}: {gilrat_percentual_final}")
            
            gilrat_valor_monetario = base_calculo_total * gilrat_percentual_final
            result.gilrat = gilrat_valor_monetario.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
            logging.info(f"[PERIOD-LOOP] >> Base de cálculo total ({base_calculo_total}) * Percentual ({gilrat_percentual_final}) = Valor ({result.gilrat})")
        
            # ========================================
            # DETERMINAÇÃO CÓDIGO DE RECEITA GILRAT via API SERPRO
            # ========================================
            # Código receita GILRAT baseado em Simples Nacional/MEI (API SERPRO)
            # 01=164651 (empresa normal), 02=164659 (doméstico), 03=164652 (SIMPLES concomitante), 04=114152 (adicional SIMPLES)
            # Se NÃO é optante Simples Nacional E NÃO é MEI E CNAE <> 9700-5/00 → código padrão 164651
            if is_entidade_sem_fins_lucrativos:
                result.codreceitagilrat = '164651'
                logging.info(f"[PERIOD-LOOP] >> Código Receita GILRAT (Entidade sem fins lucrativos CNAE 9700-5/00): {result.codreceitagilrat}")
            elif optante_simples is False and optante_mei_check is False:
                result.codreceitagilrat = '164651'
                logging.info(f"[PERIOD-LOOP] >> Código Receita GILRAT (NÃO Optante - via SERPRO): {result.codreceitagilrat}")
            else:
                # Usar código padrão 164651 (codtp=01) para empresas normais
                result.codreceitagilrat = '164651'
                logging.info(f"[PERIOD-LOOP] >> Código Receita GILRAT (padrão): 164651")
        
            logging.info("[PERIOD-LOOP] --- Calculando Outras Contribuições (Terceiros) ---")
            for contribuicao in fpas_contribuicoes:
                percentual_fpas = contribuicao.percentual / Decimal('100')
                valor_calculado_fpas = base_calculo_total * percentual_fpas
                
                mapping = {
                    'Prev. Social': 'contribpatronal', 'Salário- Educação': 'saleduc', 'Incra': 'incra',
                    'SENAI': 'senai', 'Senai': 'senai', 'SESI': 'sesi', 'Sesi': 'sesi', 
                    'Sebrae': 'sebrae', 'SENAC': 'senac', 'Senac': 'senac', 'SESC': 'sesc', 'Sesc': 'sesc',
                    'DPC': 'dpc', 'Fundaerov': 'fundaerov', 'Fundo Aeroviário': 'fundaerov', 
                    'Sest': 'sest', 'Senat': 'senat', 
                    'SENAR': 'senar', 'Senar': 'senar', 'SESCOOP': 'sescoop', 'Sescoop': 'sescoop'
                }
                receita_mapping = {
                    'Prev. Social': 'contribpatrondecreceita', 'Salário- Educação': 'saleducreceita', 'Incra': 'incrareceita',
                    'SENAI': 'senaireceita', 'Senai': 'senaireceita', 'SESI': 'sesireceita', 'Sesi': 'sesireceita', 
                    'Sebrae': 'sebraireceita', 'SENAC': 'senacreceita', 'Senac': 'senacreceita',
                    'SESC': 'sescreceita', 'Sesc': 'sescreceita', 'DPC': 'dpcreceita', 
                    'Fundaerov': 'fundaerocreceita', 'Fundo Aeroviário': 'fundaerocreceita', 
                    'Sest': 'sestreceita', 'Senat': 'senatreceita', 
                    'SENAR': 'senarreceita', 'Senar': 'senarreceita', 
                    'SESCOOP': 'sescoopreceita', 'Sescoop': 'sescoopreceita'
                }
                
                field_name = mapping.get(contribuicao.tipo_contribuicao.strip())
                receita_field_name = receita_mapping.get(contribuicao.tipo_contribuicao.strip())

                if field_name:
                    valor_final = valor_calculado_fpas.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                    setattr(result, field_name, valor_final)
                    logging.info(f"[PERIOD-LOOP] >> Calculado para '{contribuicao.tipo_contribuicao.strip()}': Base ({base_calculo_total}) * Percentual ({percentual_fpas}) = Valor ({valor_final})")
                if receita_field_name:
                    setattr(result, receita_field_name, contribuicao.cod_receita or '')

            # ========== REGRA ESPECIAL: DOMÉSTICO (CNAE 9700500) ==========
            # Para empregadores domésticos, usar códigos de receita específicos
            if cleaned_cnae == '9700500':
                logging.info(f"[PERIOD-LOOP] ⚠️ CNAE DOMÉSTICO detectado (9700500) - Aplicando códigos de receita especiais")
                result.contribpatrondecreceita = '113858'
                result.codreceitagilrat = '164659'
                result.codreceitainss = '108253'
                logging.info(f"[PERIOD-LOOP] >> DOMÉSTICO - contribpatrondecreceita=113858, codreceitagilrat=164659, codreceitainss=108253")
            # ==============================================================

            logging.info(f"[PERIOD-LOOP] >> Objeto ResultCalc final para o período {period_str}: {result.__dict__}")
            db.add(result)
        
        logging.info("="*20 + " FIM DO LOOP DE CÁLCULO " + "="*20)

        logging.info("[CALC-STEP] Tentando commitar as alterações no banco de dados.")
        db.commit()
        logging.info(f"[CALC-STEP] >> SUCESSO! Cálculo concluído e armazenado para o CPF {cleaned_cpf}.")

        logging.info("[SYNC-STEP] Sincronizando resultados do cálculo de volta para a tabela CalcTrib.")
        all_results = db.query(models.ResultCalc).filter(
            models.ResultCalc.cpf == cleaned_cpf,
            models.ResultCalc.proceso == ide_proc.nrProc
        ).all()
        
        for result in all_results:
            period_str = result.periodo.strftime("%m/%Y")
            calc_trib_to_update = db.query(models.CalcTrib).filter(
                models.CalcTrib.ide_trab_id == ide_trab.id,
                models.CalcTrib.perRef == period_str
            ).first()

            if calc_trib_to_update:
                calc_trib_to_update.vrinss = result.insscal
                calc_trib_to_update.vrinss13 = result.inssdec
                logging.info(f"[SYNC-STEP] >> Atualizado CalcTrib para o período {period_str}: vrinss={result.insscal}, vrinss13={result.inssdec}")
        
        db.commit()
        logging.info("[SYNC-STEP] >> Sincronização com CalcTrib concluída.")

        if has_installment:
            logging.info("[CALC-STEP] Iniciando cálculo de parcelas...")
            # O restante do código de parcelamento continua aqui...
            # (O código de parcelamento não foi alterado para manter o foco na adição de logs do cálculo principal)
            result_calcs = db.query(models.ResultCalc).filter(
                models.ResultCalc.cpf == cleaned_cpf,
                models.ResultCalc.proceso == ide_proc.nrProc
            ).all()

            if not result_calcs:
                logging.warning("No ResultCalc data found for this worker to create installments.")
                return

            db.query(models.parcelamento).filter(
                models.parcelamento.cpf == cleaned_cpf,
                models.parcelamento.proceso == ide_proc.nrProc
            ).delete(synchronize_session=False)
            logging.info(f"Existing parcelamento records deleted for CPF {cleaned_cpf}.")
            
            def get_payment_date(start_period: date, month_offset: int) -> date:
                """
                Calculates the payment date by adding a month offset to the start_period.
                Returns the first day of the resulting month.
                """
                year = start_period.year
                month = start_period.month + month_offset

                # Handle year rollover
                while month > 12:
                    month -= 12
                    year += 1
                
                return date(year, month, 1)

            logging.info("[CALC-STEP] Iniciando cálculo de parcelas...")
            
            result_calcs = db.query(models.ResultCalc).filter(
                models.ResultCalc.cpf == cleaned_cpf,
                models.ResultCalc.proceso == ide_proc.nrProc
            ).all()

            if not result_calcs:
                logging.warning("No ResultCalc data found for this worker to create installments.")
                db.commit() # Commit the main calculation before returning
                return

            db.query(models.parcelamento).filter(
                models.parcelamento.cpf == cleaned_cpf,
                models.parcelamento.proceso == ide_proc.nrProc
            ).delete(synchronize_session=False)
            logging.info(f"Existing parcelamento records deleted for CPF {cleaned_cpf}.")
            
            numeric_fields_to_distribute = [
                "basecal", "basecaldec", "insscal", "inssdec", "insstotal",
                "gilrat", "contribpatronal", "saleduc", "incra", "senai", "sesi",
                "sebrae", "senac", "sesc", "dpc", "fundaerov", "sest", "senat",
                "senar", "sescoop"
            ]

            parcelamento_records = []

            for rc in result_calcs:
                # Use per_apur_pgto as the starting month for installments if available, otherwise use the period of the ResultCalc
                start_date_for_installments = datetime.strptime(per_apur_pgto, "%m/%Y").date() if per_apur_pgto else rc.periodo

                # Copy relevant numeric fields for distribution
                rc_numeric_values = {field: getattr(rc, field) or Decimal("0.00") for field in numeric_fields_to_distribute}

                # ========== REGRA ESPECIAL: DOMÉSTICO (CNAE 9700500) ==========
                # Verificar se é DOMÉSTICO e sobrescrever códigos de receita
                codreceitainss_final = rc.codreceitainss
                codreceitagilrat_final = rc.codreceitagilrat
                contribpatrondecreceita_final = rc.contribpatrondecreceita
                
                if cleaned_cnae == '9700500':
                    logging.info(f"[PARCELAMENTO] ⚠️ CNAE DOMÉSTICO detectado (9700500) - Aplicando códigos de receita especiais")
                    contribpatrondecreceita_final = '113858'
                    codreceitagilrat_final = '164659'
                    codreceitainss_final = '108253'
                    logging.info(f"[PARCELAMENTO] >> DOMÉSTICO - contribpatrondecreceita=113858, codreceitagilrat=164659, codreceitainss=108253")
                # ==============================================================

                rc_non_numeric_data = {
                    'cpf': rc.cpf,
                    'proceso': rc.proceso,
                    'periodo': rc.periodo,
                    'codreceitainss': codreceitainss_final,
                    'codreceitagilrat': codreceitagilrat_final,
                    'contribpatrondecreceita': contribpatrondecreceita_final,
                    'saleducreceita': rc.saleducreceita,
                    'incrareceita': rc.incrareceita,
                    'senaireceita': rc.senaireceita,
                    'sesireceita': rc.sesireceita,
                    'sebraireceita': rc.sebraireceita,
                    'senacreceita': rc.senacreceita,
                    'sescreceita': rc.sescreceita,
                    'dpcreceita': rc.dpcreceita,
                    'fundaerocreceita': rc.fundaerocreceita,
                    'sestreceita': rc.sestreceita,
                    'senatreceita': rc.senatreceita,
                    'senarreceita': rc.senarreceita,
                    'sescoopreceita': rc.sescoopreceita,
                }

                if installment_type == 'judicial':
                    effective_num_installments = num_installments if num_installments and num_installments > 0 else 1
                    if effective_num_installments == 1:
                        logging.warning(f"num_installments for judicial is 0 or None, defaulting to 1 installment for CPF {cleaned_cpf}")
                    
                    temp_installment_values = []
                    for i in range(effective_num_installments):
                        current_installment_values = {}
                        for field, value in rc_numeric_values.items():
                            current_installment_values[field] = value / effective_num_installments
                        temp_installment_values.append(current_installment_values)

                    # Adjust the last installment for rounding discrepancies
                    for field in numeric_fields_to_distribute:
                        original_total = rc_numeric_values[field]
                        sum_of_quantized_previous_installments = Decimal("0.00")
                        for i in range(effective_num_installments - 1):
                            quantized_value = temp_installment_values[i][field].quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                            temp_installment_values[i][field] = quantized_value # Update with quantized value
                            sum_of_quantized_previous_installments += quantized_value
                        
                        # Calculate the last installment's value
                        if effective_num_installments > 0:
                            last_installment_value = original_total.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP) - sum_of_quantized_previous_installments
                            temp_installment_values[effective_num_installments - 1][field] = last_installment_value

                    for i, values in enumerate(temp_installment_values):
                        new_parcela = models.parcelamento(
                            parcela=i + 1,
                            mesano_pagto=get_payment_date(start_date_for_installments, i),
                            **rc_non_numeric_data
                        )
                        for field, value in values.items():
                            setattr(new_parcela, field, value)
                        parcelamento_records.append(new_parcela)
                    logging.info(f"  [PARCELAMENTO-JUDICIAL] Adicionada parcela {i+1} para período {rc.periodo}")
                    
                elif installment_type == 'cpc916':
                    # CPC 916: 30% down payment, remaining 70% in up to 6 installments
                    effective_num_installments_cpc = num_installments if num_installments and 1 <= num_installments <= 6 else 6
                    if not (num_installments and 1 <= num_installments <= 6):
                        logging.warning(f"num_installments for cpc916 is invalid or None, defaulting to 6 installments for CPF {cleaned_cpf}")
                    
                    logging.info(f"  [CPC916-DEBUG] effective_num_installments_cpc={effective_num_installments_cpc}, num_installments={num_installments}")
                    
                    # 1. Down Payment (30%)
                    down_payment_parcela = models.parcelamento(
                        parcela=0, # Use 0 to denote down payment
                        mesano_pagto=start_date_for_installments, # Down payment is due at the start
                        **rc_non_numeric_data
                    )
                    for field, value in rc_numeric_values.items():
                        setattr(down_payment_parcela, field, (value * Decimal("0.30")).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP))
                    parcelamento_records.append(down_payment_parcela)
                    logging.info(f"  [PARCELAMENTO-CPC916] Adicionada entrada (30%) para período {rc.periodo}")

                    # 2. Remaining installments (70%)
                    temp_installment_values = []
                    for i in range(effective_num_installments_cpc):
                        current_installment_values = {}
                        for field, value in rc_numeric_values.items():
                            remaining_70_percent = value * Decimal("0.70")
                            current_installment_values[field] = remaining_70_percent / effective_num_installments_cpc
                        temp_installment_values.append(current_installment_values)

                    # Adjust the last installment for rounding discrepancies for the 70% portion
                    for field in numeric_fields_to_distribute:
                        original_total_70_percent = rc_numeric_values[field] * Decimal("0.70")
                        sum_of_quantized_previous_installments = Decimal("0.00")
                        for i in range(effective_num_installments_cpc - 1):
                            quantized_value = temp_installment_values[i][field].quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
                            temp_installment_values[i][field] = quantized_value # Update with quantized value
                            sum_of_quantized_previous_installments += quantized_value
                        
                        # Calculate the last installment's value
                        if effective_num_installments_cpc > 0:
                            last_installment_value = original_total_70_percent.quantize(Decimal("0.00"), rounding=ROUND_HALF_UP) - sum_of_quantized_previous_installments
                            temp_installment_values[effective_num_installments_cpc - 1][field] = last_installment_value
                    
                    for i, values in enumerate(temp_installment_values):
                        new_parcela = models.parcelamento(
                            parcela=i + 1,
                            mesano_pagto=get_payment_date(start_date_for_installments, i + 1), # +1 because down payment is month 0
                            **rc_non_numeric_data
                        )
                        for field, value in values.items():
                            setattr(new_parcela, field, value)
                        parcelamento_records.append(new_parcela)
                        logging.info(f"  [PARCELAMENTO-CPC916] Adicionada parcela {i+1} (70%) para período {rc.periodo}")
                    
                    logging.info(f"  [CPC916-DEBUG] Total de parcelas para período {rc.periodo}: {len([p for p in parcelamento_records if p.periodo == rc.periodo])}")


            # Add all generated parcelamento records to the session
            db.add_all(parcelamento_records)
            db.commit() # Moved commit here
            logging.info(f"[PARCELAMENTO-TOTAL] Total de {len(parcelamento_records)} parcelas criadas para CPF {cleaned_cpf}")
            logging.info(f"Installment calculation completed and stored for CPF {cleaned_cpf}.")

    except Exception as e:
        db.rollback()
        logging.error(f"[CALC-ERROR] Ocorreu um erro durante o cálculo para o CPF {cleaned_cpf}: {e}", exc_info=True)
        raise e

def run_calculation_for_cpf(cpf: str):
    db = next(get_db())
    calculate_and_store(cpf, db)

if __name__ == '__main__':
    run_calculation_for_cpf('83833447915')
