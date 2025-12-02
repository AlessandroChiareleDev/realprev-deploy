# Projeto S-2501 - Processos Trabalhistas

Projeto com aplicação full-stack para gerenciar e registrar as informações do evento S-2501 do eSocial, referente a Processos Trabalhistas.

## Visão Geral

A aplicação permite a entrada de dados detalhados sobre processos trabalhistas, incluindo informações do empregador, do trabalhador, do processo, e os cálculos de tributos (Previdência Social e Imposto de Renda) decorrentes.

O objetivo é fornecer uma interface amigável para o preenchimento das informações, garantindo a conformidade com o layout e as regras de validação do eSocial.

## Estrutura do Projeto

O projeto é dividido em três componentes principais:

- **/frontend**: Uma aplicação em React que fornece a interface de usuário para a entrada e visualização dos dados do evento S-2501.
- **/python-backend**: Um microsserviço em Python com FastAPI, responsável pela autenticação de usuários e pelo fornecimento de dados auxiliares (como tabelas de códigos) para o frontend.

Cada diretório contém sua própria documentação (`README.md`) com instruções detalhadas sobre como configurar e executar cada parte da aplicação.
