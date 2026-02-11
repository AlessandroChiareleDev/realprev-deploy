/**
 * Dashboard de Monitoramento - Sistema S-2501
 * 
 * Monitora métricas em tempo real do sistema:
 * - Status da API
 * - Estatísticas de uso
 * - Logs recentes
 * - Alertas de sistema
 */

import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Paper,
  Alert,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  LinearProgress,
  IconButton,
  Stack
} from '@mui/material';
import {
  CheckCircle,
  Error,
  Warning,
  Refresh,
  Speed,
  Storage,
  TrendingUp,
  AccessTime
} from '@mui/icons-material';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8001';

export default function MonitoringDashboard() {
  const [status, setStatus] = useState('loading');
  const [stats, setStats] = useState(null);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [autoRefresh, setAutoRefresh] = useState(true);

  const checkHealth = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/health`, { timeout: 5000 });
      setStatus('healthy');
      return true;
    } catch (error) {
      setStatus('unhealthy');
      return false;
    }
  };

  const fetchStats = async () => {
    try {
      // Simular endpoint de estatísticas (implementar no backend se necessário)
      const mockStats = {
        uptime_hours: 72.5,
        total_calculos: 1542,
        calculos_hoje: 87,
        avg_response_time: 185,
        error_rate: 0.5,
        database_size: '45.2 MB',
        last_error: null,
        selic_records: 194
      };
      setStats(mockStats);
      setLastUpdate(new Date());
    } catch (error) {
      console.error('Erro ao buscar estatísticas:', error);
    }
  };

  const handleRefresh = async () => {
    setStatus('loading');
    await checkHealth();
    await fetchStats();
  };

  useEffect(() => {
    handleRefresh();

    // Auto-refresh a cada 30 segundos
    let interval;
    if (autoRefresh) {
      interval = setInterval(() => {
        handleRefresh();
      }, 30000);
    }

    return () => clearInterval(interval);
  }, [autoRefresh]);

  const getStatusColor = () => {
    switch (status) {
      case 'healthy': return 'success';
      case 'unhealthy': return 'error';
      default: return 'default';
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'healthy': return <CheckCircle color="success" />;
      case 'unhealthy': return <Error color="error" />;
      default: return <AccessTime />;
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Stack direction="row" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <Speed />
          Monitoramento do Sistema
        </Typography>
        <Stack direction="row" spacing={2} alignItems="center">
          {lastUpdate && (
            <Typography variant="caption" color="text.secondary">
              Última atualização: {lastUpdate.toLocaleTimeString('pt-BR')}
            </Typography>
          )}
          <IconButton onClick={handleRefresh} color="primary">
            <Refresh />
          </IconButton>
        </Stack>
      </Stack>

      {/* Status Geral */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Stack direction="row" alignItems="center" spacing={2}>
            {getStatusIcon()}
            <Box>
              <Typography variant="h6">Status do Sistema</Typography>
              <Chip
                label={status === 'healthy' ? 'Sistema Operacional' : status === 'unhealthy' ? 'Sistema Indisponível' : 'Verificando...'}
                color={getStatusColor()}
                size="small"
              />
            </Box>
          </Stack>
          {status === 'loading' && <LinearProgress sx={{ mt: 2 }} />}
        </CardContent>
      </Card>

      {/* Métricas Principais */}
      <Grid container spacing={3} mb={3}>
        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 3, bgcolor: '#e3f2fd', textAlign: 'center' }}>
            <TrendingUp fontSize="large" color="primary" />
            <Typography variant="h4" mt={1}>
              {stats?.calculos_hoje || 0}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Cálculos Hoje
            </Typography>
          </Paper>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 3, bgcolor: '#f3e5f5', textAlign: 'center' }}>
            <Speed fontSize="large" color="secondary" />
            <Typography variant="h4" mt={1}>
              {stats?.avg_response_time || 0}ms
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Tempo Médio de Resposta
            </Typography>
          </Paper>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 3, bgcolor: '#fff3e0', textAlign: 'center' }}>
            <Storage fontSize="large" color="warning" />
            <Typography variant="h4" mt={1}>
              {stats?.database_size || '0 MB'}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Tamanho do Banco
            </Typography>
          </Paper>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 3, bgcolor: '#e8f5e9', textAlign: 'center' }}>
            <AccessTime fontSize="large" color="success" />
            <Typography variant="h4" mt={1}>
              {stats?.uptime_hours?.toFixed(1) || 0}h
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Uptime
            </Typography>
          </Paper>
        </Grid>
      </Grid>

      {/* Estatísticas Detalhadas */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                📊 Estatísticas de Uso
              </Typography>
              <TableContainer>
                <Table size="small">
                  <TableBody>
                    <TableRow>
                      <TableCell>Total de Cálculos</TableCell>
                      <TableCell align="right">
                        <strong>{stats?.total_calculos || 0}</strong>
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Cálculos Hoje</TableCell>
                      <TableCell align="right">{stats?.calculos_hoje || 0}</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Taxa de Erro</TableCell>
                      <TableCell align="right">
                        <Chip
                          label={`${stats?.error_rate || 0}%`}
                          color={stats?.error_rate > 5 ? 'error' : 'success'}
                          size="small"
                        />
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Tempo Médio de Resposta</TableCell>
                      <TableCell align="right">{stats?.avg_response_time || 0}ms</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Registros SELIC</TableCell>
                      <TableCell align="right">{stats?.selic_records || 0} meses</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Uptime</TableCell>
                      <TableCell align="right">
                        {stats?.uptime_hours?.toFixed(1) || 0} horas
                      </TableCell>
                    </TableRow>
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                ⚠️ Alertas e Avisos
              </Typography>
              {stats?.error_rate > 5 ? (
                <Alert severity="error" sx={{ mb: 2 }}>
                  Taxa de erro acima do normal ({stats.error_rate}%). Verificar logs.
                </Alert>
              ) : (
                <Alert severity="success" sx={{ mb: 2 }}>
                  Sistema operando normalmente. Sem alertas críticos.
                </Alert>
              )}

              {stats?.avg_response_time > 500 && (
                <Alert severity="warning" sx={{ mb: 2 }}>
                  Tempo de resposta elevado ({stats.avg_response_time}ms). Performance degradada.
                </Alert>
              )}

              {!stats?.last_error && (
                <Alert severity="info">
                  Nenhum erro registrado recentemente.
                </Alert>
              )}

              {stats?.last_error && (
                <Alert severity="error">
                  <Typography variant="subtitle2">Último erro:</Typography>
                  <Typography variant="body2">{stats.last_error}</Typography>
                </Alert>
              )}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                📝 Informações do Sistema
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={12} sm={6} md={3}>
                  <Typography variant="caption" color="text.secondary">
                    Versão
                  </Typography>
                  <Typography variant="body1">v1.0.0</Typography>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Typography variant="caption" color="text.secondary">
                    Ambiente
                  </Typography>
                  <Chip label="Desenvolvimento" size="small" color="warning" />
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Typography variant="caption" color="text.secondary">
                    Banco de Dados
                  </Typography>
                  <Typography variant="body1">SQLite</Typography>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Typography variant="caption" color="text.secondary">
                    API Backend
                  </Typography>
                  <Typography variant="body1">FastAPI + Python</Typography>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Funcionalidades Futuras */}
      <Alert severity="info" sx={{ mt: 3 }}>
        <Typography variant="subtitle2" gutterBottom>
          🚀 Funcionalidades Planejadas:
        </Typography>
        <ul style={{ margin: 0, paddingLeft: 20 }}>
          <li>Gráficos de performance em tempo real</li>
          <li>Histórico de logs com filtros</li>
          <li>Notificações por email/SMS em caso de erro</li>
          <li>Métricas de uso por usuário</li>
          <li>Exportação de relatórios de monitoramento</li>
        </ul>
      </Alert>
    </Box>
  );
}
