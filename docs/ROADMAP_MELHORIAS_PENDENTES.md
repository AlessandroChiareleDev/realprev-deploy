# Roadmap de Melhorias Pendentes - Sistema S-2501

## 📋 Status Geral

**Data:** 02/02/2025  
**Prioridade Atual:** Relatório DCTFWeb ✅ CONCLUÍDO  

---

## ✅ Itens Concluídos Recentemente

### 1. Excel - Campos Completos (02/02/2025)
- ✅ Adicionado nome da empresa, CNPJ
- ✅ Adicionado nome do trabalhador, CPF
- ✅ Adicionado período do processo
- ✅ Adicionada coluna "Total" (Original + Juros)
- ✅ Corrigido cálculo "Total Geral" (Total + Multa)
- ✅ Adicionados totais no final das planilhas
- ✅ Adicionado resumo previdenciário
- ✅ Formatação de bordas e cores aplicada
- ✅ Aplicado em todas as abas (Resumo e Parcelamento)

### 2. CSV - Campos Completos (02/02/2025)
- ✅ Mesmo conjunto de melhorias do Excel
- ✅ Cabeçalho completo com todos os dados
- ✅ Totais no final de cada seção
- ✅ Resumo previdenciário completo
- ✅ Formatação brasileira (vírgula decimal)

### 3. Relatório DCTFWeb (02/02/2025) ⭐ PRIORITÁRIO
- ✅ Backend: `relatorio_dctfweb_service.py` (450 linhas)
- ✅ Endpoint: `/api/relatorios/resumo/{id}/dctfweb`
- ✅ Frontend: Botão azul na tabela de processos
- ✅ Layout RFB oficial (cores #003366, #FFD966)
- ✅ Identificação de contribuinte e trabalhador
- ✅ Tabela de débitos confessados
- ✅ Resumo dos débitos com destaque
- ✅ Suporte a logotipo (parâmetro opcional)
- ✅ Timestamp automático
- ✅ Documentação completa: `RELATORIO_DCTFWEB_IMPLEMENTADO.md`

---

## 🔄 Melhorias em Andamento

### 4. Upload de Logotipo da Empresa/Cliente ⏳

**Objetivo:** Permitir que cada empresa/cliente tenha seu próprio logotipo nos relatórios

**Tarefas:**
- [ ] Criar tabela `company_settings` no banco
  ```sql
  CREATE TABLE company_settings (
      id INTEGER PRIMARY KEY,
      empresa_id INTEGER REFERENCES empresas(id),
      logo_path VARCHAR(500),
      logo_filename VARCHAR(255),
      logo_uploaded_at DATETIME,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
  );
  ```

- [ ] Backend: Endpoint de upload
  ```python
  # routers/settings.py
  @router.post("/company/{empresa_id}/logo")
  async def upload_logo(
      empresa_id: int,
      file: UploadFile = File(...),
      db: Session = Depends(get_db)
  ):
      # Validar formato (PNG, JPG, GIF)
      # Validar tamanho (< 2MB)
      # Salvar em /uploads/logos/{empresa_id}/
      # Atualizar company_settings
      # Retornar caminho do arquivo
  ```

- [ ] Backend: Modificar todos os serviços de relatório
  ```python
  # Antes:
  gerar_relatorio_dctfweb(db, evt_cont_proc_id)
  
  # Depois:
  empresa_id = processo.empresa_id
  settings = db.query(CompanySettings).filter_by(empresa_id=empresa_id).first()
  logo_path = settings.logo_path if settings else None
  gerar_relatorio_dctfweb(db, evt_cont_proc_id, logo_path=logo_path)
  ```

- [ ] Frontend: Componente de upload
  ```jsx
  // src/pages/Configuracoes/LogoUpload.jsx
  <input
    type="file"
    accept="image/png,image/jpeg,image/gif"
    onChange={handleLogoUpload}
  />
  <img src={logoPreview} alt="Preview" />
  <Button onClick={handleRemoveLogo}>Remover Logo</Button>
  ```

- [ ] Frontend: Página de configurações da empresa
  - Menu: Configurações → Logo da Empresa
  - Preview do logo atual
  - Botão para alterar/remover
  - Instruções: "Formato PNG/JPG/GIF, max 2MB, 4x2cm"

**Arquivos a criar:**
- `python-backend/routers/settings.py`
- `python-backend/models/company_settings.py`
- `frontend/src/pages/Configuracoes/LogoUpload.jsx`
- `frontend/src/pages/Configuracoes/ConfiguracoesEmpresa.jsx`

**Estimativa:** 4-6 horas

**Prioridade:** Alta ⭐

---

### 5. SELIC Automático (1ª e 2ª Semana do Mês) ⏳

**Objetivo:** Atualizar automaticamente as taxas SELIC sem intervenção manual

**Tarefas:**

- [ ] Criar tabela `selic_historico`
  ```sql
  CREATE TABLE selic_historico (
      id INTEGER PRIMARY KEY,
      data_referencia DATE NOT NULL,
      taxa_mensal DECIMAL(10, 6) NOT NULL,
      taxa_anual DECIMAL(10, 6) NOT NULL,
      data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP,
      fonte VARCHAR(100) DEFAULT 'Banco Central do Brasil',
      UNIQUE(data_referencia)
  );
  ```

- [ ] Backend: Integração com API do Banco Central
  ```python
  # services/selic_service.py
  import requests
  from apscheduler.schedulers.background import BackgroundScheduler
  
  def buscar_selic_banco_central(mes, ano):
      # API: https://api.bcb.gov.br/dados/serie/bcdata.sgs.11/dados
      # Série 11 = Taxa SELIC Mensal
      url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.11/dados?formato=json&dataInicial={mes:02d}/01/{ano}&dataFinal={mes:02d}/31/{ano}"
      response = requests.get(url)
      data = response.json()
      return data[-1]['valor']  # Última taxa do mês
  
  def atualizar_selic_automatico():
      hoje = date.today()
      # Atualizar mês atual e 3 meses anteriores
      for i in range(4):
          mes_ref = hoje - relativedelta(months=i)
          taxa = buscar_selic_banco_central(mes_ref.month, mes_ref.year)
          salvar_selic_db(mes_ref, taxa)
  ```

- [ ] Backend: Scheduler
  ```python
  # main.py
  scheduler = BackgroundScheduler()
  
  # Executar 1ª semana (dia 5) às 08:00
  scheduler.add_job(
      atualizar_selic_automatico,
      'cron',
      day=5,
      hour=8,
      minute=0
  )
  
  # Executar 2ª semana (dia 12) às 08:00
  scheduler.add_job(
      atualizar_selic_automatico,
      'cron',
      day=12,
      hour=8,
      minute=0
  )
  
  scheduler.start()
  ```

- [ ] Backend: Endpoint manual
  ```python
  @router.post("/selic/atualizar")
  def atualizar_selic_manual(
      mes: int = Query(..., ge=1, le=12),
      ano: int = Query(..., ge=2000),
      db: Session = Depends(get_db)
  ):
      taxa = buscar_selic_banco_central(mes, ano)
      salvar_selic_db(date(ano, mes, 1), taxa)
      return {"mes": mes, "ano": ano, "taxa": taxa}
  ```

- [ ] Frontend: Painel de controle SELIC
  ```jsx
  // src/pages/SELIC/GerenciadorSELIC.jsx
  <Card>
    <CardHeader title="Taxas SELIC" />
    <Table>
      <TableRow>
        <TableCell>Mês</TableCell>
        <TableCell>Taxa</TableCell>
        <TableCell>Última Atualização</TableCell>
        <TableCell>Ações</TableCell>
      </TableRow>
      {/* Listar últimos 12 meses */}
    </Table>
    <Button onClick={handleAtualizarManual}>
      Atualizar Agora
    </Button>
  </Card>
  ```

- [ ] Frontend: Indicador de atualização
  ```jsx
  // Exibir no dashboard
  <Chip
    label="SELIC atualizada"
    color="success"
    icon={<CheckCircle />}
  />
  // ou
  <Chip
    label="SELIC desatualizada (5 dias)"
    color="warning"
    icon={<Warning />}
  />
  ```

**Dependências:**
- `pip install apscheduler requests`
- Acesso à internet para API do Banco Central

**Arquivos a criar:**
- `python-backend/services/selic_service.py`
- `python-backend/routers/selic.py`
- `frontend/src/pages/SELIC/GerenciadorSELIC.jsx`

**Estimativa:** 6-8 horas

**Prioridade:** Média ⭐⭐

---

### 6. Gráficos nos Relatórios ⏳

**Objetivo:** Adicionar visualizações gráficas para facilitar análise

**Tarefas:**

- [ ] Backend: Gráficos em PDF (ReportLab)
  ```python
  # services/relatorio_graficos_service.py
  from reportlab.graphics.charts.piecharts import Pie
  from reportlab.graphics.charts.barcharts import VerticalBarChart
  from reportlab.graphics.shapes import Drawing
  
  def criar_grafico_pizza_tributos(total_original, total_juros, total_multa):
      drawing = Drawing(400, 200)
      pie = Pie()
      pie.x = 150
      pie.y = 50
      pie.data = [total_original, total_juros, total_multa]
      pie.labels = ['Principal', 'Juros SELIC', 'Multa']
      pie.slices[0].fillColor = colors.HexColor('#4CAF50')
      pie.slices[1].fillColor = colors.HexColor('#FFC107')
      pie.slices[2].fillColor = colors.HexColor('#F44336')
      drawing.add(pie)
      return drawing
  
  def criar_grafico_barras_competencias(detalhes):
      drawing = Drawing(400, 200)
      chart = VerticalBarChart()
      chart.x = 50
      chart.y = 50
      chart.height = 125
      chart.width = 300
      chart.data = [
          [det.vrCR_original for det in detalhes[:12]]  # Últimas 12
      ]
      chart.categoryAxis.categoryNames = [
          det.perApurPgto for det in detalhes[:12]
      ]
      drawing.add(chart)
      return drawing
  ```

- [ ] Modificar PDF service
  ```python
  # Em gerar_relatorio_pdf()
  # Após a tabela de detalhes:
  elements.append(Spacer(1, 0.5*inch))
  elements.append(Paragraph('Análise Gráfica', styles['Heading2']))
  elements.append(criar_grafico_pizza_tributos(
      calc_auto100.total_principal,
      calc_auto100.total_juros,
      calc_auto100.total_multa
  ))
  ```

- [ ] Frontend: Gráficos interativos (Chart.js)
  ```jsx
  // src/components/Graficos/GraficoPizzaTributos.jsx
  import { Pie } from 'react-chartjs-2';
  
  const GraficoPizzaTributos = ({ totalOriginal, totalJuros, totalMulta }) => {
    const data = {
      labels: ['Principal', 'Juros SELIC', 'Multa'],
      datasets: [{
        data: [totalOriginal, totalJuros, totalMulta],
        backgroundColor: ['#4CAF50', '#FFC107', '#F44336']
      }]
    };
    
    return <Pie data={data} />;
  };
  ```

- [ ] Tipos de gráficos:
  - [ ] Pizza: Distribuição Principal/Juros/Multa
  - [ ] Barras: Evolução por competência
  - [ ] Linha: Taxa SELIC ao longo do tempo
  - [ ] Área: Acumulado de débitos

**Dependências:**
- Backend: ReportLab já instalado
- Frontend: `npm install chart.js react-chartjs-2`

**Arquivos a modificar:**
- `python-backend/services/relatorio_pdf_service.py`
- `python-backend/services/relatorio_graficos_service.py` (novo)

**Arquivos frontend a criar:**
- `frontend/src/components/Graficos/GraficoPizzaTributos.jsx`
- `frontend/src/components/Graficos/GraficoBarrasCompetencias.jsx`
- `frontend/src/components/Graficos/GraficoLinhaSelec.jsx`

**Estimativa:** 8-10 horas

**Prioridade:** Média ⭐

---

### 7. Dashboard Monitoramento (Atualmente Offline) ⏳

**Objetivo:** Reativar e melhorar o dashboard de monitoramento

**Problemas Reportados:**
- Dashboard offline/inacessível
- Falta de métricas em tempo real
- Sem alertas de status

**Tarefas:**

- [ ] Investigar causa do offline
  - [ ] Verificar rotas no backend
  - [ ] Verificar componente no frontend
  - [ ] Verificar logs de erro

- [ ] Criar endpoint de métricas
  ```python
  # routers/dashboard.py
  @router.get("/metricas")
  def obter_metricas(db: Session = Depends(get_db)):
      return {
          "processos": {
              "total": db.query(EvtContProc).count(),
              "ultimos_30_dias": db.query(EvtContProc).filter(...).count(),
              "em_andamento": db.query(EvtContProc).filter(status='em_andamento').count(),
              "concluidos": db.query(EvtContProc).filter(status='concluido').count()
          },
          "calculos": {
              "total": db.query(CalculoAuto100).count(),
              "hoje": db.query(CalculoAuto100).filter(...).count(),
              "taxa_sucesso": calcular_taxa_sucesso()
          },
          "relatorios": {
              "gerados_hoje": obter_relatorios_gerados_hoje(),
              "pdf_count": obter_count_por_tipo('pdf'),
              "excel_count": obter_count_por_tipo('excel')
          },
          "sistema": {
              "uptime": obter_uptime(),
              "db_size_mb": obter_tamanho_db(),
              "mongodb_connected": verificar_mongodb()
          }
      }
  ```

- [ ] Frontend: Dashboard component
  ```jsx
  // src/pages/Dashboard/Dashboard.jsx
  import { Card, Grid, Typography, LinearProgress } from '@mui/material';
  
  const Dashboard = () => {
    const [metricas, setMetricas] = useState(null);
    
    useEffect(() => {
      const interval = setInterval(() => {
        axios.get('/api/dashboard/metricas')
          .then(res => setMetricas(res.data));
      }, 5000); // Atualizar a cada 5 segundos
      
      return () => clearInterval(interval);
    }, []);
    
    return (
      <Grid container spacing={3}>
        <Grid item xs={12} md={3}>
          <Card>
            <Typography variant="h6">Processos</Typography>
            <Typography variant="h3">{metricas?.processos?.total}</Typography>
          </Card>
        </Grid>
        {/* Mais cards... */}
      </Grid>
    );
  };
  ```

- [ ] Adicionar alertas
  - [ ] Banco de dados > 20MB → Warning
  - [ ] Banco de dados > 50MB → Critical
  - [ ] MongoDB desconectado → Critical
  - [ ] Taxa de erro > 10% → Warning

**Arquivos a criar/modificar:**
- `python-backend/routers/dashboard.py`
- `frontend/src/pages/Dashboard/Dashboard.jsx`

**Estimativa:** 4-6 horas

**Prioridade:** Média ⭐⭐

---

### 8. Procedimento de Arquivamento (BD 15.7MB) ⏳

**Objetivo:** Gerenciar crescimento do banco de dados

**Alerta Atual:** Banco atingiu 15.7MB

**Tarefas:**

- [ ] Análise de crescimento
  ```python
  # scripts/analisar_crescimento_db.py
  import sqlite3
  import os
  
  db_path = 'python-backend/s2501.db'
  tamanho_mb = os.path.getsize(db_path) / (1024 * 1024)
  
  conn = sqlite3.connect(db_path)
  cursor = conn.cursor()
  
  # Contar registros por tabela
  cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
  for table in cursor.fetchall():
      cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
      count = cursor.fetchone()[0]
      print(f"{table[0]}: {count} registros")
  ```

- [ ] Criar tabela de arquivo
  ```sql
  CREATE TABLE evt_cont_proc_arquivo (
      -- Mesma estrutura de evt_cont_proc
      -- Adicionar:
      arquivado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
      motivo_arquivo VARCHAR(255)
  );
  
  CREATE TABLE detalhes_calculo_arquivo (
      -- Mesma estrutura de detalhes_calculo
      arquivado_em DATETIME DEFAULT CURRENT_TIMESTAMP
  );
  ```

- [ ] Backend: Serviço de arquivamento
  ```python
  # services/arquivamento_service.py
  from datetime import datetime, timedelta
  
  def arquivar_processos_antigos(db: Session, meses: int = 12):
      """Arquiva processos com mais de X meses"""
      data_corte = datetime.now() - timedelta(days=meses*30)
      
      processos = db.query(EvtContProc).filter(
          EvtContProc.created_at < data_corte,
          EvtContProc.status == 'concluido'
      ).all()
      
      for proc in processos:
          # Copiar para tabela de arquivo
          proc_arquivo = EvtContProcArquivo(**proc.__dict__)
          proc_arquivo.arquivado_em = datetime.now()
          proc_arquivo.motivo_arquivo = f"Arquivamento automático - {meses} meses"
          db.add(proc_arquivo)
          
          # Arquivar detalhes relacionados
          detalhes = db.query(DetalheCalculo).filter_by(evt_cont_proc_id=proc.id).all()
          for det in detalhes:
              det_arquivo = DetalheCalculoArquivo(**det.__dict__)
              db.add(det_arquivo)
              db.delete(det)
          
          # Deletar processo original
          db.delete(proc)
      
      db.commit()
      return len(processos)
  ```

- [ ] Backend: Endpoint de arquivamento
  ```python
  @router.post("/admin/arquivar")
  def arquivar_processos(
      meses: int = Query(12, ge=1, le=60),
      db: Session = Depends(get_db)
  ):
      total = arquivar_processos_antigos(db, meses)
      
      # Executar VACUUM para liberar espaço
      db.execute("VACUUM")
      
      novo_tamanho = os.path.getsize('s2501.db') / (1024 * 1024)
      
      return {
          "processos_arquivados": total,
          "tamanho_anterior_mb": 15.7,
          "tamanho_atual_mb": round(novo_tamanho, 2)
      }
  ```

- [ ] Frontend: Página de administração
  ```jsx
  // src/pages/Admin/GerenciamentoDB.jsx
  <Card>
    <CardHeader title="Gerenciamento do Banco de Dados" />
    <Typography>
      Tamanho atual: {dbSize} MB
    </Typography>
    <LinearProgress
      variant="determinate"
      value={(dbSize / 50) * 100}
      color={dbSize > 20 ? 'warning' : 'success'}
    />
    
    <Button onClick={handleArquivar}>
      Arquivar Processos Antigos (>12 meses)
    </Button>
    
    <Alert severity="warning">
      {dbSize > 20 && "Banco de dados acima de 20MB. Considere arquivar."}
    </Alert>
  </Card>
  ```

- [ ] Scheduler automático
  ```python
  # Executar 1x por mês (dia 1 às 02:00)
  scheduler.add_job(
      lambda: arquivar_processos_antigos(db, meses=12),
      'cron',
      day=1,
      hour=2,
      minute=0
  )
  ```

**Política de Arquivamento Recomendada:**
- Arquivar processos concluídos com mais de 12 meses
- Manter processos em andamento sempre na base ativa
- Manter últimos 3 meses sempre na base ativa
- Executar VACUUM após arquivamento
- Backup completo antes de arquivar

**Arquivos a criar:**
- `python-backend/services/arquivamento_service.py`
- `python-backend/routers/admin.py`
- `frontend/src/pages/Admin/GerenciamentoDB.jsx`
- `scripts/analisar_crescimento_db.py`

**Estimativa:** 6-8 horas

**Prioridade:** Alta ⭐⭐ (banco crescendo)

---

## 📊 Resumo de Prioridades

| # | Item | Prioridade | Estimativa | Status |
|---|------|------------|------------|--------|
| 1 | Excel Completo | ⭐⭐⭐ Alta | - | ✅ Concluído |
| 2 | CSV Completo | ⭐⭐⭐ Alta | - | ✅ Concluído |
| 3 | DCTFWeb | ⭐⭐⭐ Crítica | - | ✅ Concluído |
| 4 | Upload Logo | ⭐⭐ Alta | 4-6h | ⏳ Pendente |
| 5 | SELIC Auto | ⭐ Média | 6-8h | ⏳ Pendente |
| 6 | Gráficos | ⭐ Média | 8-10h | ⏳ Pendente |
| 7 | Dashboard | ⭐ Média | 4-6h | ⏳ Pendente |
| 8 | Arquivamento | ⭐⭐ Alta | 6-8h | ⏳ Pendente |

**Total Estimado:** 28-38 horas de desenvolvimento

---

## 🎯 Sugestão de Ordem de Implementação

### Fase 1 (Urgente - 1 semana)
1. ✅ **DCTFWeb** (concluído)
2. **Upload de Logo** (4-6h)
3. **Arquivamento DB** (6-8h)

### Fase 2 (Importante - 2 semanas)
4. **SELIC Automático** (6-8h)
5. **Dashboard** (4-6h)

### Fase 3 (Nice to have - 1 mês)
6. **Gráficos** (8-10h)

---

## 📝 Notas Adicionais

- Todos os itens devem seguir o padrão de código existente
- Testes devem ser criados para cada feature
- Documentação deve ser atualizada
- Validar com usuário antes de considerar concluído

---

**Última atualização:** 02/02/2025  
**Desenvolvedor:** Sistema eSocial S-2501
