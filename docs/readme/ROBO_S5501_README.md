# 🤖 Robô Automático de Download S-5501

## O que faz

O robô automático verifica periodicamente se há retornos S-5501 pendentes no eSocial e baixa automaticamente.

## Características

- ⏰ **Execução automática**: Roda a cada 15 minutos em segundo plano
- 🚀 **Inicia sozinho**: Quando o backend sobe, o robô já começa a funcionar
- 📊 **Logging completo**: Todos os eventos são registrados em `s5501_scheduler.log`
- ✅ **Inteligente**: Só tenta baixar registros com protocolo e sem S-5501 já processado
- 🔄 **Executa na startup**: Faz a primeira verificação imediatamente ao iniciar

## Como funciona

1. A cada 15 minutos, o robô:
   - Busca registros com `protocolo` mas sem `retorno_s5501`
   - Consulta o eSocial para cada protocolo
   - Baixa e processa o XML S-5501 se disponível
   - Salva tudo no banco de dados automaticamente

2. Quando o backend reinicia:
   - O robô inicia automaticamente
   - Faz uma verificação imediata
   - Agenda as próximas verificações a cada 15 minutos

## Monitoramento

### Ver status do robô
```bash
# Endpoint API
GET /api/esocial/s5501/scheduler/status

# Resposta:
{
  "rodando": true,
  "nome": "Verificar S-5501 pendentes",
  "proxima_execucao": "07/01/2026 17:30:00",
  "intervalo": "15 minutos"
}
```

### Ver logs
```bash
# Windows
type s5501_scheduler.log

# Linux/Mac
tail -f s5501_scheduler.log
```

## Exemplo de log

```
2026-01-07 17:15:00 - S5501Scheduler - INFO - 🔄 Iniciando verificação de S-5501 pendentes...
2026-01-07 17:15:01 - S5501Scheduler - INFO - 📋 Encontrados 3 registro(s) pendente(s)
2026-01-07 17:15:02 - S5501Scheduler - INFO - 📄 Processando registro ID 22 - CPF: 01400756669
2026-01-07 17:15:03 - S5501Scheduler - INFO - ⏳ Registro 22: Lote processado, aguardando S-5501...
2026-01-07 17:15:04 - S5501Scheduler - INFO - 📄 Processando registro ID 20 - CPF: 01400756669
2026-01-07 17:15:10 - S5501Scheduler - INFO - ✅ Registro 20: S-5501 baixado com sucesso! Períodos: 10, Contribuições: 80, Valor: R$ 2063.17
2026-01-07 17:15:11 - S5501Scheduler - INFO - 📊 Resumo: 1 sucesso(s), 2 processando, 0 erro(s)
```

## Configuração

### Alterar intervalo de verificação
Edite `scheduler_s5501.py`:

```python
# Alterar de 15 para 30 minutos
scheduler.add_job(
    verificar_e_baixar_s5501_pendentes,
    'interval',
    minutes=30,  # ← Alterar aqui
    ...
)
```

### Desabilitar robô
Comente as linhas no `main.py`:

```python
# @app.on_event("startup")
# async def startup_event():
#     iniciar_scheduler()
```

## Vantagens

✅ **Nunca esquece**: Mesmo que você esqueça de clicar no botão 🔄
✅ **Trabalha sozinho**: Continua verificando mesmo quando você não está usando
✅ **Economia de tempo**: Baixa automaticamente assim que o eSocial disponibiliza
✅ **Resiliente**: Se der erro, tenta novamente na próxima execução

## Importante

⚠️ **Ambiente de Homologação**: O eSocial de testes pode demorar horas/dias para disponibilizar o S-5501. O robô continuará tentando até conseguir.

⚠️ **Certificado**: Certifique-se que há um certificado ativo no sistema para o robô funcionar.

⚠️ **Log**: O arquivo `s5501_scheduler.log` cresce com o tempo. Considere fazer limpeza periódica.
