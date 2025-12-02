import os
import sys
import traceback
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import distinct
from decimal import Decimal, ROUND_HALF_UP
# Certifique-se de que FAE e AJUSTE_GILRAT estão importados
from create_tables import Funcionario, BaseCalc, CNAE, FPAS, ResultCalc, gilrat, CodReceitaINSS, FAE, AJUSTE_GILRAT, parcelamento
from datetime import datetime
from sqlalchemy import and_

# -------- Configuração da Sessão do Banco de Dados --------
base_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(base_dir, 'projesocial.db')
engine = create_engine(f'sqlite:///{db_path}')
Session = sessionmaker(bind=engine)


# -------- Funções de Operações CRUD (Create, Read, Update, Delete) --------

# -------- Insert Funcionario --------
def insert_funcionario(cpffuncionario, processofuncionario, nomefuncionario, codcnae, tipoempresa, cnpj,
                       tipocontriseg=None, periodoinicialp=None,
                       periodofinalp=None, mespagto=None, fae_id=None,
                       base_calc_data=None, ajuste_gilrat_data=None):
    print(f"Inserindo funcionário com dados: cpffuncionario={cpffuncionario}, processofuncionario={processofuncionario}, nomefuncionario={nomefuncionario}, codcnae={codcnae}, tipoempresa={tipoempresa}, cnpj={cnpj}, tipocontriseg={tipocontriseg}, periodoinicialp={periodoinicialp}, periodofinalp={periodofinalp}, mespagto={mespagto}, fae_id={fae_id}, base_calc_data={base_calc_data}, ajuste_gilrat_data={ajuste_gilrat_data}")
    """
    Permite inserir dados de um novo funcionário e, opcionalmente, um registro em BaseCalc e em AJUSTE_GILRAT.
    """
    session = Session()
    try:
        funcionario = session.query(Funcionario).filter(
            Funcionario.cpffuncionario == cpffuncionario,
            Funcionario.processofuncionario == processofuncionario
        ).first()

        if not funcionario:
            novo_funcionario = Funcionario(
                cpffuncionario=cpffuncionario,
                processofuncionario=processofuncionario,
                nomefuncionario=nomefuncionario,
                periodoinicialp=periodoinicialp,
                periodofinalp=periodofinalp,
                mespagto=mespagto,
                codcnae=codcnae,
                tipoempresa=tipoempresa,
                cnpj=cnpj,
                tipocontriseg=tipocontriseg,
                fae_id=fae_id
            )
            session.add(novo_funcionario)

        if base_calc_data:
            for item in base_calc_data:
                if item.get('periodop'):
                    basecalc_record = session.query(BaseCalc).filter(
                        BaseCalc.cpfbascal == cpffuncionario,
                        BaseCalc.periodop == item.get('periodop')
                    ).first()
                    if basecalc_record:
                        basecalc_record.basecalcsalp = item.get('basecalcsalp')
                        basecalc_record.basecaldecp = item.get('basecaldecp')
                        basecalc_record.insssalp = item.get('insssalp')
                        basecalc_record.inssdecp = item.get('inssdecp')
                    else:
                        novo_basecalc = BaseCalc(
                            cpfbascal=cpffuncionario,
                            periodop=item.get('periodop'),
                            basecalcsalp=item.get('basecalcsalp'),
                            basecaldecp=item.get('basecaldecp'),
                            insssalp=item.get('insssalp'),
                            inssdecp=item.get('inssdecp')
                        )
                        session.add(novo_basecalc)

        if ajuste_gilrat_data:
            for item in ajuste_gilrat_data:
                ano = item.get('ano')
                percentual = item.get('percentual')
                if ano is not None and percentual is not None:
                    ajuste_record = session.query(AJUSTE_GILRAT).filter(
                        AJUSTE_GILRAT.cpffuncionario == cpffuncionario,
                        AJUSTE_GILRAT.ano == ano
                    ).first()
                    if ajuste_record:
                        ajuste_record.percentual = percentual
                    else:
                        novo_ajuste = AJUSTE_GILRAT(
                            cpffuncionario=cpffuncionario,
                            ano=ano,
                            percentual=percentual
                        )
                        session.add(novo_ajuste)

        session.commit()
        return {"message": "Funcionário e dados de cálculo inseridos com sucesso!"}
    except Exception as e:
        session.rollback()
        return {"error": f"Erro ao inserir funcionário: {e}"}
    finally:
        session.close()


# -------- Select Funcionarios --------
def select_funcionarios():
    """Retorna todos os funcionários."""
    session = Session()
    try:
        return session.query(Funcionario).all()
    finally:
        session.close()


# -------- Update Funcionario --------
def atualizar_funcionario(cpffuncionario, processofuncionario, **kwargs):
    """
    Atualiza os dados de um funcionário existente e também cria ou atualiza o registro em BaseCalc.
    """
    session = Session()
    try:
        funcionario = session.query(Funcionario).filter(
            Funcionario.cpffuncionario == cpffuncionario,
            Funcionario.processofuncionario == processofuncionario
        ).first()

        if funcionario:
            # Atualiza os campos do funcionário
            for key, value in kwargs.items():
                if hasattr(funcionario, key):
                    setattr(funcionario, key, value)

            # Lógica de "upsert" para BaseCalc
            if 'base_calc_data' in kwargs:
                # Primeiro, remova todos os registros existentes para este funcionário
                session.query(BaseCalc).filter(BaseCalc.cpfbascal == cpffuncionario).delete(synchronize_session=False)

                # Agora, adicione os novos registros
                for item in kwargs['base_calc_data']:
                    if item.get('periodop'): # Garante que há um período para adicionar
                        novo_basecalc = BaseCalc(
                            cpfbascal=cpffuncionario,
                            periodop=item.get('periodop'),
                            basecalcsalp=item.get('basecalcsalp'),
                            basecaldecp=item.get('basecaldecp'),
                            insssalp=item.get('insssalp'),
                            inssdecp=item.get('inssdecp')
                        )
                        session.add(novo_basecalc)

            # Lógica de "upsert" para AJUSTE_GILRAT
            if 'ajuste_gilrat_data' in kwargs:
                ajuste_gilrat_list = kwargs['ajuste_gilrat_data']
                for item in ajuste_gilrat_list:
                    ano = item.get('ano')
                    percentual = item.get('percentual')
                    if ano is not None and percentual is not None:
                        ajuste_record = session.query(AJUSTE_GILRAT).filter(
                            AJUSTE_GILRAT.cpffuncionario == cpffuncionario,
                            AJUSTE_GILRAT.ano == ano
                        ).first()
                        if ajuste_record:
                            ajuste_record.percentual = Decimal(str(percentual))
                        else:
                            novo_ajuste = AJUSTE_GILRAT(
                                cpffuncionario=cpffuncionario,
                                ano=ano,
                                percentual=Decimal(str(percentual))
                            )
                            session.add(novo_ajuste)

            session.commit()
            return {"message": "Funcionário e dados de cálculo atualizados com sucesso!"}
        else:
            return {"error": "Funcionário não encontrado."}
    except Exception as e:
        session.rollback()
        return {"error": f"Erro ao atualizar funcionário: {e}"}
    finally:
        session.close()


# -------- Delete Funcionario --------
def delete_funcionario(cpffuncionario, processofuncionario):
    """
    Remove um funcionário e todos os seus registros associados em outras tabelas.
    """
    session = Session()
    try:
        # Remove registros de cálculo
        session.query(ResultCalc).filter(
            ResultCalc.cpf == cpffuncionario,
            ResultCalc.proceso == processofuncionario
        ).delete(synchronize_session=False)

        # Remove registros da base de cálculo
        session.query(BaseCalc).filter(
            BaseCalc.cpfbascal == cpffuncionario
        ).delete(synchronize_session=False)

        # Remove registros de ajuste GILRAT
        session.query(AJUSTE_GILRAT).filter(
            AJUSTE_GILRAT.cpffuncionario == cpffuncionario
        ).delete(synchronize_session=False)

        # Remove o funcionário
        rows_deleted = session.query(Funcionario).filter(
            Funcionario.cpffuncionario == cpffuncionario,
            Funcionario.processofuncionario == processofuncionario
        ).delete(synchronize_session=False)

        session.commit()

        if rows_deleted > 0:
            return {"message": "Funcionário e todos os seus registros foram removidos com sucesso."}
        else:
            return {"error": "Funcionário não encontrado."}
    except Exception as e:
        session.rollback()
        return {"error": f"Erro ao remover funcionário: {e}"}
    finally:
        session.close()


# -------- Select ResultCalc --------
def select_resultcalc(cpffuncionario, processofuncionario):
    """
    Retorna os resultados de cálculo para um funcionário específico.
    """
    session = Session()
    try:
        results = session.query(ResultCalc).filter(
            ResultCalc.cpf == cpffuncionario,
            ResultCalc.proceso == processofuncionario
        ).order_by(ResultCalc.periodo).all()
        return results
    finally:
        session.close()


def select_parcelamento(cpffuncionario, processofuncionario):
    """
    Retorna os resultados de parcelamento para um funcionário específico.
    """
    session = Session()
    try:
        results = session.query(parcelamento).filter(
            parcelamento.cpf == cpffuncionario,
            parcelamento.proceso == processofuncionario
        ).order_by(parcelamento.parcela).all()
        return results
    finally:
        session.close()


def get_ajuste_gilrat_for_funcionario(cpffuncionario, processofuncionario):
    """
    Retorna os registros de AJUSTE_GILRAT para um funcionário, com base no seu período de trabalho.
    Gera registros padrão com percentual 1.0 para anos sem dados.
    """
    session = Session()
    try:
        funcionario = session.query(Funcionario).filter(
            Funcionario.cpffuncionario == cpffuncionario,
            Funcionario.processofuncionario == processofuncionario
        ).first()

        if not funcionario or not funcionario.periodoinicialp or not funcionario.periodofinalp:
            return []

        start_year = funcionario.periodoinicialp.year
        end_year = funcionario.periodofinalp.year

        existing_adjustments = session.query(AJUSTE_GILRAT).filter(
            AJUSTE_GILRAT.cpffuncionario == cpffuncionario,
            AJUSTE_GILRAT.ano.between(start_year, end_year)
        ).all()

        adjustments_dict = {adj.ano: adj for adj in existing_adjustments}

        result_list = []
        for year in range(start_year, end_year + 1):
            if year in adjustments_dict:
                adj = adjustments_dict[year]
                result_list.append({
                    'ano': adj.ano,
                    'percentual': adj.percentual,
                    'cpffuncionario': adj.cpffuncionario
                })
            else:
                result_list.append({
                    'ano': year,
                    'percentual': Decimal('1.0'),
                    'cpffuncionario': cpffuncionario
                })
        
        return result_list

    finally:
        session.close()

def get_basecalc_for_funcionario(cpffuncionario, processofuncionario):
    """Retorna os registros de BaseCalc para um funcionário."""
    session = Session()
    try:
        return session.query(BaseCalc).filter(BaseCalc.cpfbascal == cpffuncionario).all()
    finally:
        session.close()


# -------- Função Principal de Cálculo --------
def calculate_and_store_results_for_all_periods(cpffuncionario_val, processofuncionario_val, coop='N', op_port='N',
                                                se_pf='N', pj='N', agro='N'):
    """
    Calcula as contribuições para um funcionário para TODOS os períodos disponíveis
    na tabela BaseCalc e armazena os resultados na tabela ResultCalc.
    Esta função é um gerador que retorna mensagens de progresso.
    """
    # Limpa o formato do CPF
    cpffuncionario_val = cpffuncionario_val.replace('.', '').replace('-', '')

    session = Session()
    try:
        yield "Limpando registros existentes..."
        session.query(ResultCalc).filter(
            ResultCalc.cpf == cpffuncionario_val,
            ResultCalc.proceso == processofuncionario_val
        ).delete(synchronize_session=False)
        session.commit()
        yield "Registros antigos removidos com sucesso."

        yield "Buscando dados do funcionário..."
        funcionario = session.query(Funcionario).filter(
            Funcionario.cpffuncionario == cpffuncionario_val,
            Funcionario.processofuncionario == processofuncionario_val
        ).first()

        if not funcionario:
            yield f"Funcionário com CPF {cpffuncionario_val} e processo {processofuncionario_val} não encontrado."
            return

        cod_cnae = funcionario.codcnae
        yield f"Período inicial do funcionário: {funcionario.periodoinicialp}"
        yield f"Período final do funcionário: {funcionario.periodofinalp}"
        if not cod_cnae:
            yield f"Funcionário {cpffuncionario_val} não possui CNAE cadastrado."
            return

        # ----------------------------------------------------
        # PRÉ-CÁLCULO DO GILRAT AJUSTADO POR ANO (LINHAS 279-290)
        # ----------------------------------------------------
        yield "Preparando cálculo do GilRAT Ajustado (Ajuste x RAT + FAE)..."

        # 1. Obter o RAT original do CNAE (percentual)
        cnae_data = session.query(CNAE).filter(CNAE.codcnae == funcionario.codcnae).first()
        rat_original = cnae_data.rat if cnae_data else Decimal('0.0000')

        # 2. Obter a Alíquota do FAE (percentual)
        # 🚨 CORREÇÃO: Usando FAE.id em vez de FAE.fae_id (provável nome da chave primária)
        fae_data = session.query(FAE).filter(FAE.id == funcionario.fae_id).first()  # <-- Linha corrigida
        aliquota_fae = fae_data.aliquota if fae_data else Decimal('0.0000')

        # 3. Determinar o GilRAT Ajustado (Percentual Final por Ano)

        # 3.1. Encontrar os anos únicos dos períodos que serão calculados
        anos_unicos_query = session.query(distinct(BaseCalc.periodop)).filter(
            BaseCalc.cpfbascal == cpffuncionario_val
        )
        if funcionario.periodoinicialp:
            anos_unicos_query = anos_unicos_query.filter(BaseCalc.periodop >= funcionario.periodoinicialp)
        if funcionario.periodofinalp:
            anos_unicos_query = anos_unicos_query.filter(BaseCalc.periodop <= funcionario.periodofinalp)

        # Extrai os anos únicos
        anos_a_calcular = {periodo.year for (periodo,) in anos_unicos_query.all()}

        # Mapeia o ano para o PERCENTUAL FINAL DO GILRAT AJUSTADO (Ajuste * RAT + FAE)
        percentual_gilrat_ajustado_por_ano = {}

        for ano in anos_a_calcular:
            # 3.2. Buscar o percentual de ajuste (fator multiplicador) para o ano e CPF específico
            ajuste_gilrat_data = session.query(AJUSTE_GILRAT).filter(
                AJUSTE_GILRAT.ano == ano,
                AJUSTE_GILRAT.cpffuncionario == cpffuncionario_val
            ).first()

            # Padrão: 1.00 (sem ajuste) se não encontrado
            percentual_ajuste = ajuste_gilrat_data.percentual if ajuste_gilrat_data else Decimal('1.0000')

            # FÓRMULA SOLICITADA: GilRAT Ajustado = (AJUSTE_GILRAT.percentual) * (CNAE.rat) + (FAE.aliquota)
            gilrat_percentual_final = (percentual_ajuste * rat_original)+aliquota_fae

            # Armazena o resultado final do percentual na forma Decimal
            percentual_gilrat_ajustado_por_ano[ano] = gilrat_percentual_final.quantize(Decimal('0.000000'),
                                                                                       rounding=ROUND_HALF_UP)

        yield "Cálculo GilRAT: Percentuais de ajuste por ano definidos."
        # ----------------------------------------------------
        # FIM DO PRÉ-CÁLCULO
        # ----------------------------------------------------

        yield "Buscando informações de GILRAT..."
        tipo_empresa_func = funcionario.tipoempresa
        cod_receita_gilrat = None
        if tipo_empresa_func:
            gilrat_info = session.query(gilrat).filter(gilrat.codtp == tipo_empresa_func).first()
            if gilrat_info:
                cod_receita_gilrat = gilrat_info.codreceita
                yield f"Código de receita GILRAT encontrado: {cod_receita_gilrat}"
            else:
                yield f"AVISO: Código de receita GILRAT não encontrado para o tipo de empresa: {tipo_empresa_func}"
        else:
            yield f"AVISO: Funcionário não possui tipo de empresa cadastrado."

        yield "Buscando informações de CNAE..."
        rat_percentual = rat_original  # Mantém o nome da variável para o log
        cod_fpas = cnae_data.codfpas  # Usa cnae_data obtido acima
        yield f"RAT original: {rat_percentual * 100:.2f}% e FPAS: {cod_fpas} encontrados."

        yield "Buscando contribuições FPAS..."
        fpas_contribuicoes = session.query(FPAS).filter(
            FPAS.codfpas == cod_fpas,
            FPAS.coop == coop,
            FPAS.op_port == op_port,
            FPAS.se_pf == se_pf,
            FPAS.pj == pj,
            FPAS.agro == agro
        ).all()
        if not fpas_contribuicoes:
            yield f"Nenhuma contribuição FPAS encontrada para o código {cod_fpas} com os critérios fornecidos."
            return
        yield f"Contribuições FPAS encontradas: {[c.tipo_contribuicao for c in fpas_contribuicoes]}"

        yield "Buscando bases de cálculo..."

        # Filtra os períodos que serão calculados
        periods_to_calculate_data = anos_unicos_query.all()
        periods_to_calculate = [p[0] for p in periods_to_calculate_data]  # Extrai apenas o objeto datetime.date

        yield f"{len(periods_to_calculate)} períodos únicos a serem calculados."

        for current_period in periods_to_calculate:
            yield f"Calculando para o período: {current_period.strftime('%m/%Y')}"

            bases_calculo = session.query(BaseCalc).filter(
                BaseCalc.cpfbascal == cpffuncionario_val,
                BaseCalc.periodop == current_period
            ).all()

            if not bases_calculo:
                yield f"Nenhuma base de cálculo encontrada para o período {current_period.strftime('%m/%Y')}."
                continue

            base_sal = sum(b.basecalcsalp for b in bases_calculo if b.basecalcsalp)
            base_dec = sum(b.basecaldecp for b in bases_calculo if b.basecaldecp)
            inss_sal = sum(b.insssalp for b in bases_calculo if b.insssalp)
            inss_dec = sum(b.inssdecp for b in bases_calculo if b.inssdecp)
            insstotal = inss_sal+inss_dec
            total_base_calculo = base_sal+base_dec

            # --------------------------------------------------------------------------------------
            # APLICAÇÃO DO NOVO CÁLCULO GILRAT: Usa o percentual ajustado pré-calculado
            # --------------------------------------------------------------------------------------
            ano_periodo = current_period.year
            # Pega o percentual final pré-calculado (Ajuste * RAT Original + FAE)
            gilrat_percentual_final = percentual_gilrat_ajustado_por_ano.get(ano_periodo, Decimal('0.0000'))

            # Valor monetário = Base de Cálculo * Percentual Final Ajustado
            # O percentual é a soma de todos os fatores (RAT + Ajuste + FAE)
            gilrat_valor = total_base_calculo * gilrat_percentual_final
            # --------------------------------------------------------------------------------------

            mapeamento_contribuicoes = {
                'PREV. SOCIAL': 'contribpatronal',
                'SALÁRIO- EDUCAÇÃO': 'saleduc',
                'INCRA': 'incra',
                'SENAI': 'senai',
                'SESI': 'sesi',
                'SEBRAE': 'sebrae',
                'SENAC': 'senac',
                'SESC': 'sesc',
                'FUNDAEROV': 'fundaerov',
                'SEST': 'sest',
                'SENAT': 'senat',
                'SENAR': 'senar',
                'SESCOOP': 'sescoop'
            }

            # Agora, resultados['gilrat'] usa o valor ajustado
            resultados = {'gilrat': gilrat_valor}

            for contribuicao in fpas_contribuicoes:
                nome_contribuicao = contribuicao.tipo_contribuicao.strip().upper()
                percentual = contribuicao.percentual  # Já deve estar em formato Decimal (ex: 2.5)

                # Assume que o percentual na tabela FPAS está em % (ex: 2.5) e deve ser convertido para decimal (ex: 0.025)
                percentual_decimal = percentual / Decimal('100')

                # Verifica o período de vigência e aplica a redução, se necessário
                if contribuicao.ini_per and contribuicao.fim_per:
                    # Converte ini_per e fim_per para o primeiro dia do mês correspondente ao current_period
                    data_periodo = current_period.replace(day=1)

                    # Converte o ini_per/fim_per para o primeiro dia do mês (se forem objetos date/datetime)
                    data_ini = contribuicao.ini_per.replace(day=1)
                    data_fim = contribuicao.fim_per.replace(day=1)

                    if data_ini <= data_periodo <= data_fim:
                        # Se a regra de redução em 50% para períodos de vigência for necessária, adicione aqui.
                        pass

                if nome_contribuicao in mapeamento_contribuicoes:
                    campo_resultado = mapeamento_contribuicoes[nome_contribuicao]
                    yield f"Mapeando: '{nome_contribuicao}' para campo '{campo_resultado}'"
                    valor_calculado = total_base_calculo * percentual_decimal
                    resultados[campo_resultado] = valor_calculado
                    resultados[f"{campo_resultado}receita"] = contribuicao.cod_receita

            cod_receita_inss_obj = session.query(CodReceitaINSS).filter(
                CodReceitaINSS.id == funcionario.tipocontriseg).first()
            codreceitainss = cod_receita_inss_obj.cod_receita if cod_receita_inss_obj else None

            two_places = Decimal('0.01')

            novo_resultado = ResultCalc(
                cpf=cpffuncionario_val,
                proceso=processofuncionario_val,
                periodo=current_period,
                basecal=(base_sal or Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                basecaldec=(base_dec or Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                insscal=(inss_sal or Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                inssdec=(inss_dec or Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                insstotal=(insstotal or Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                codreceitainss=codreceitainss,
                gilrat=resultados.get('gilrat', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                codreceitagilrat=cod_receita_gilrat,
                contribpatronal=resultados.get('contribpatronal', Decimal('0.00')).quantize(two_places,
                                                                                            rounding=ROUND_HALF_UP),
                contribpatrondecreceita=resultados.get('contribpatronalreceita'),
                saleduc=resultados.get('saleduc', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                saleducreceita=resultados.get('saleducreceita'),
                incra=resultados.get('incra', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                incrareceita=resultados.get('incrareceita'),
                senai=resultados.get('senai', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                senaireceita=resultados.get('senaireceita'),
                sesi=resultados.get('sesi', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                sesireceita=resultados.get('sesireceita'),
                sebrae=resultados.get('sebrae', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                sebraireceita=resultados.get('sebraereceita'),
                senac=resultados.get('senac', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                senacreceita=resultados.get('senacreceita'),
                sesc=resultados.get('sesc', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                sescreceita=resultados.get('sescreceita'),
                fundaerov=resultados.get('fundaerov', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                fundaerocreceita=resultados.get('fundaerovreceita'),
                sest=resultados.get('sest', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                sestreceita=resultados.get('sestreceita'),
                senat=resultados.get('senat', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                senatreceita=resultados.get('senatreceita'),
                senar=resultados.get('senar', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                senarreceita=resultados.get('senarreceita'),
                sescoop=resultados.get('sescoop', Decimal('0.00')).quantize(two_places, rounding=ROUND_HALF_UP),
                sescoopreceita=resultados.get('sescoopreceita')
            )

            session.add(novo_resultado)
            session.commit()
            yield f"Cálculo para {current_period.strftime('%m/%Y')} salvo com sucesso."
        yield "Cálculo finalizado."
    except Exception as e:
        session.rollback()
        exc_type, exc_value, exc_traceback = sys.exc_info()
        # O mais recente é o último no traceback
        if exc_traceback:
            file_name = os.path.basename(exc_traceback.tb_frame.f_code.co_filename)
            line_number = exc_traceback.tb_lineno
            yield f"Erro no arquivo '{file_name}', linha {line_number}: {e}"
        else:
            yield f"Ocorreu um erro: {e}"
    finally:
        session.close()


from dateutil.relativedelta import relativedelta





def calcular_parcelamento(cpffuncionario, processofuncionario, modo_parcelamento, num_parcelas=None):





    session = Session()





    try:





        funcionario = session.query(Funcionario).filter(





            Funcionario.cpffuncionario == cpffuncionario,





            Funcionario.processofuncionario == processofuncionario





        ).first()











        if not funcionario:





            return {"error": "Funcionário não encontrado."}











        mes_pagto_inicial = funcionario.mespagto











        results_calc = session.query(ResultCalc).filter(





            ResultCalc.cpf == cpffuncionario,





            ResultCalc.proceso == processofuncionario





        ).all()











        if not results_calc:





            return {"error": "Nenhum resultado de cálculo encontrado para este funcionário/processo."}











        session.query(parcelamento).filter(





            parcelamento.cpf == cpffuncionario,





            parcelamento.proceso == processofuncionario





        ).delete(synchronize_session=False)











        num_total_parcelas = 0





        if modo_parcelamento == 'cpc':





            num_total_parcelas = 7





        elif modo_parcelamento == 'sentenca':





            if not num_parcelas or num_parcelas <= 0:





                return {"error": "Número de parcelas inválido para o modo 'sentença'."}





            num_total_parcelas = num_parcelas











        for result_calc in results_calc:





            valores_periodo = {





                'basecal': result_calc.basecal, 'basecaldec': result_calc.basecaldec,





                'insscal': result_calc.insscal, 'inssdec': result_calc.inssdec,





                'insstotal': result_calc.insstotal, 'gilrat': result_calc.gilrat,





                'contribpatronal': result_calc.contribpatronal, 'saleduc': result_calc.saleduc,





                'incra': result_calc.incra, 'senai': result_calc.senai, 'sesi': result_calc.sesi,





                'sebrae': result_calc.sebrae, 'senac': result_calc.senac, 'sesc': result_calc.sesc,





                'fundaerov': result_calc.fundaerov, 'sest': result_calc.sest,





                'senat': result_calc.senat, 'senar': result_calc.senar, 'sescoop': result_calc.sescoop





            }











            parcelas_periodo = []





            if modo_parcelamento == 'cpc':





                parcela1 = {k: round(v * Decimal('0.3'), 2) for k, v in valores_periodo.items()}





                parcelas_periodo.append(parcela1)











                restante = {k: valores_periodo[k] - parcela1[k] for k in valores_periodo.keys()}





                





                for i in range(5):





                    parcela_i = {k: round(restante[k] / Decimal('6'), 2) for k, v in restante.items()}





                    parcelas_periodo.append(parcela_i)











                soma_parcelas_anteriores = {k: sum(p[k] for p in parcelas_periodo) for k in valores_periodo.keys()}





                ultima_parcela = {k: valores_periodo[k] - soma_parcelas_anteriores[k] for k in valores_periodo.keys()}





                parcelas_periodo.append(ultima_parcela)











            elif modo_parcelamento == 'sentenca':





                for i in range(num_total_parcelas - 1):





                    parcela_i = {k: round(v / Decimal(num_total_parcelas), 2) for k, v in valores_periodo.items()}





                    parcelas_periodo.append(parcela_i)











                soma_parcelas_anteriores = {k: sum(p[k] for p in parcelas_periodo) for k in valores_periodo.keys()}





                ultima_parcela = {k: valores_periodo[k] - soma_parcelas_anteriores[k] for k in valores_periodo.keys()}





                parcelas_periodo.append(ultima_parcela)











            for i, p in enumerate(parcelas_periodo):





                parcela_num = i + 1





                mesano_pagto = mes_pagto_inicial + relativedelta(months=i)











                nova_parcela = parcelamento(





                    parcela=parcela_num,





                    mesano_pagto=mesano_pagto,





                    cpf=cpffuncionario,





                    proceso=processofuncionario,





                    periodo=result_calc.periodo,





                    basecal=p['basecal'], basecaldec=p['basecaldec'],





                    insscal=p['insscal'], inssdec=p['inssdec'],





                    insstotal=p['insstotal'], codreceitainss=result_calc.codreceitainss,





                    gilrat=p['gilrat'], codreceitagilrat=result_calc.codreceitagilrat,





                    contribpatronal=p['contribpatronal'], contribpatrondecreceita=result_calc.contribpatrondecreceita,





                    saleduc=p['saleduc'], saleducreceita=result_calc.saleducreceita,





                    incra=p['incra'], incrareceita=result_calc.incrareceita,





                    senai=p['senai'], senaireceita=result_calc.senaireceita,





                    sesi=p['sesi'], sesireceita=result_calc.sesireceita,





                    sebrae=p['sebrae'], sebraireceita=result_calc.sebraireceita,





                    senac=p['senac'], senacreceita=result_calc.senacreceita,





                    sesc=p['sesc'], sescreceita=result_calc.sescreceita,





                    fundaerov=p['fundaerov'], fundaerocreceita=result_calc.fundaerocreceita,





                    sest=p['sest'], sestreceita=result_calc.sestreceita,





                    senat=p['senat'], senatreceita=result_calc.senatreceita,





                    senar=p['senar'], senarreceita=result_calc.senarreceita,





                    sescoop=p['sescoop'], sescoopreceita=result_calc.sescoopreceita





                )





                session.add(nova_parcela)





        





        total_parcelas_criadas = len(results_calc) * num_total_parcelas





        session.commit()





        return {"message": f"{total_parcelas_criadas} parcelas foram calculadas e salvas com sucesso em todos os períodos."}











    except Exception as e:





        session.rollback()





        return {"error": f"Erro ao calcular parcelamento: {e}"}





    finally:





        session.close()





if __name__ == '__main__':


    import sys





    if len(sys.argv) > 1:


        cpf_input = sys.argv[1]





        session = Session()


        try:


            # Busca todos os funcionários com o CPF fornecido


            funcionarios = session.query(Funcionario).filter(Funcionario.cpffuncionario == cpf_input).all()


            if not funcionarios:


                print(f"Nenhum funcionário encontrado com o CPF: {cpf_input}")


            else:


                for f in funcionarios:


                    processo_to_calculate = f.processofuncionario





                    # Os parâmetros de filtro COOP, OP_PORT, SE_PF, PJ, AGRO são 'N' (Não) por padrão no .py





                    print(


                        f"--- Iniciando cálculo para o funcionário CPF: {cpf_input}, Processo: {processo_to_calculate} ---")


                    # Chama a função de cálculo e itera sobre as mensagens de progresso


                    for message in calculate_and_store_results_for_all_periods(


                            cpffuncionario_val=cpf_input,


                            processofuncionario_val=processo_to_calculate,


                            coop='N', op_port='N', se_pf='N', pj='N', agro='N'


                    ):


                        print(message)


                    print(


                        f"--- Cálculo para o funcionário CPF: {cpf_input}, Processo: {processo_to_calculate} finalizado. ---")


        finally:


            session.close()

