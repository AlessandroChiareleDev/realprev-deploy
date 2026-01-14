*** REGRAS DE NAVEGAÇÃO DA APLICAÇÃO ***
Seguir a ordem das Abas
***Input de dados***
Dentro de cada Aba se movimentará por ** TAB ou SETA **
Ao efetuar o login o foco será no **1º Aba: Empregador** com a movimentação do **Botão Próximo ►** avançará para a próxima Aba ou se aplicar o TAB ou Seta foca no 1º campo da Aba: Empregador.
Caso o usuário não teclar no próximo e utilizar o ** TAB ou SETA **, o cursor retornará para o 1º campo da Aba em uso.
As Abas Empregador, Processo e Trabalhador deverão respeitar a ordem entre eles, pois são campos obrigatórios.
Os demais poderão ser por navegação aleatória, mas ao teclar na Aba o foco sempre será no primeiro campo daquela Aba.

*** 1)Regra de inclusão manual do PARCELAMENTO NO TOCANTE AO CADASTRAMENTO DE PROCESSOS, CPF E PERÍODOS DE PAGAMENTO. ***
*** A CONSTRAINT DEVE OBSERVAR COMO NÃO IMPEDITIVO SE O PERÍODO DE PAGAMENTO FOR MAIOR DO QUE O CADASTRADO.***
VALIDAÇÃO: Número de Inscrição | Número do Processo | Mês e Ano de Pagamento | CPF do Trabalhador
if campos de validação for igual ***não permitir a entrada de dados "Mensagem: JÁ EXISTE UM REGISTRO PARA O MESMO Número de Inscrição, Número do Processo,  Mês e Ano de Pagamento E CPF do Trabalhador CADASTRADO"***
elseif o campo de validação "Mês e Ano de Pagamento" for diferente permitir a entrada de dados ***"Mensagem: JÁ EXISTE UM REGISTRO CADASTRADO E O USUÁRIO OPTOU POR LANÇAMENTO PARCELADO"***

2)Criado calculation_imposto.py   *** DEVERÁ SER APARTADO DO CÁLCULO PREVIDENCIÁRIO ***
XML quando for parcelamento: *** IMPACTA NA REGRA DE NEGÓCIO, PORTANTO, NECESSITARÁ DE CRIAR CÁLCULO PARA POPULAR AS TABELAS A SEREM CRIADAS CONFORME ABAIXO:***
Quando ocorrer o *** PARCELAMENTO *** deve ser considerado as separações dos xmls por Mês/Ano de Pagamento, ou seja, para cada Mês de Pagamento 1 xml;
Os campos lançados em outros grupos abaixo *** devem acompanhar cada xml por Mês de Pagamento ***, sendo que para cada valor informado deverá respeitar o tipo de parcelamento no xml:
Para cada item deverá constar o *** botão de Cálculo Parcelado *** que será orientado pelo *** campo Opções de Parcelamento na Aba Cálculos de Tributos. ***
*** O botão somente aparecerá se o campo Opções de Parcelamento na Aba Cálculos de Tributos estiver com flag ***
Em cada campo com aplicação de cálculo dos itens abaixo deverá estampar em *** vermelho e bold "Orientação: Lançamentos dos valores totais (100%)" ***
** Ao concluir os lançamentos por TAB o foco deverá estar no botão Calcular e ao concluir abrir tela de visualização do cálculo com botão Fechar e com o TAB seguir para o próximo grupo de informações para lançamentos.
Exemplo: Grupo Informações de Imposto de Renda | Ao lado do botão + Adicionar Código de Receita considerar um botão Próximo que irá focar no botão Cálculo
Após a conclusão do cálculo abrir Visualização do Resultado automáticamente para o usuário avaliar o resultado e ao fechar a visualização o foco irá para o Grupo Imposto de Renda no 1º campo para lançamentos.
Considerar para todos os Grupos que tiverem botão Cálculo a mesma lógica.

** Se não houver a opção de parcelamento, não mostrar a Orientação.

**Exemplo:** Opção pelo parcelamento art. 916 **** CASO A OPÇÃO DE PARCELAMENTO SEJA JUDICIAL SEGUIR A MESMA LÓGICA CONSIDERADO QUE O DIVISOR SERÁ EM FRAÇÕES IGUAIS PELA QUANTIDADE DE PARCELAS INFORMADAS ****
Aba: Informações de Imposto de Renda | tabela no BD info_crirfs | *** Criar tabela no BD info_crirfsP *** com a mesmas estruturas da tabela original 
Código da Receita=593656
Valor do Imposto de Renda=10 (valor total) 
Valor do IR 13º=0 (valor total)
If o valor total > 0
1ª parcela: round(Valor Total * 30%,2) | 2ª parcela: round((Valor Total-1ª parcela)/6,2) | 3ª parcela: round((Valor Total-1ª parcela)/6,2) | 4ª parcela: round((Valor Total-1ª parcela)/6,2) |
 5ª parcela: round((Valor Total-1ª parcela)/6,2) | 6ª parcela: round((Valor Total-1ª parcela)/6,2) | 7ª parcela ( Valor Total - 1ª parcela - 2ª parcela - 3ª parcela - 4ª parcela - 5ª parcela - 6ª parcela)
** Assim para quantos códigos de receitas houverem e que os valores dos campos (Valor do Imposto de Renda;Valor do IR 13º) sejam > 0
Else Não faz nada
Aba: Imposto de Renda | tabela no BD info_irs | *** Criar tabela no BD info_irsP *** com a mesmas estruturas da tabela original
Rendimento Tributável=0 (valor total)
Rendimento Tributável 13°=0 (valor total)
Moléstia Grave=0 (valor Total)
Moléstia Grave 13°=0 (valor total)
Isenção 65 anos=0 (valor Total)
Isenção 65 anos 13°=0 (valor total)
Juros de Mora=0 (valor total)
Juros de Mora 13°=0 (valor total)
Previdência Oficial=0 (valor total)
Previdência Oficial 13°=0 (valor total)
Outros Rendimentos Isentos=0 (valor total)
Descrição Outros Rendimentos=0 (valor total)
If o valor total > 0
1ª parcela: round(Valor Total * 30%,2) | 2ª parcela: round((Valor Total-1ª parcela)/6,2) | 3ª parcela: round((Valor Total-1ª parcela)/6,2) | 4ª parcela: round((Valor Total-1ª parcela)/6,2) |
 5ª parcela: round((Valor Total-1ª parcela)/6,2) | 6ª parcela: round((Valor Total-1ª parcela)/6,2) | 7ª parcela ( Valor Total - 1ª parcela - 2ª parcela - 3ª parcela - 4ª parcela - 5ª parcela - 6ª parcela)
** Assim para quantos campos tiverem valores > 0
