/**
 * Dashboard de Monitoramento - Sistema S-2501 (Redesign Moderno)
 * Versão com gradientes e ícones modernos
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
  CircularProgress,
  LinearProgress,
  Divider
} from '@mui/material';
import {
  Dashboard,
  Speed,
  Storage,
  TrendingUp,
  CheckCircle,
  Error,
  Timer,
  Calculate
} from '@mui/icons-material';
import axios from 'axios';

export default function MonitoringDashboard() {
  const [healthStatus, setHealthStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [autoRefresh] = useState(true);
  
  // Dados reais vindos da API /monitor/stats
  const [stats, setStats] = useState({
    uptime: '...',
    avgResponseTime: 0,
    errorRate: 0,
    dbSize: 0,
    performance: 0,
    memoryMB: 0,
    cpuPercent: 0,
    totalRequests: 0,
    totalErrors: 0,
    counts: {
      processos: 0,
      trabalhadores: 0,
      calculos: 0,
      retornos: 0,
      certificados: 0,
      usuarios: 0
    },
    lastUpdate: new Date().toLocaleTimeString('pt-BR')
  });

  useEffect(() => {
    fetchAll();
    if (autoRefresh) {
      const interval = setInterval(fetchAll, 30000); // 30s
      return () => clearInterval(interval);
    }
  }, [autoRefresh]);

  const fetchAll = async () => {
    await Promise.all([checkHealth(), fetchStats()]);
  };

  const checkHealth = async () => {
    try {
      const response = await axios.get('http://localhost:8001/health');
      setHealthStatus(response.data);
      setLoading(false);
    } catch (error) {
      setHealthStatus({ status: 'error', message: 'API offline' });
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await axios.get('http://localhost:8001/monitor/stats');
      const data = response.data;
      setStats({
        uptime: data.uptime || '0h 0m',
        avgResponseTime: data.avgResponseTime || 0,
        errorRate: data.errorRate || 0,
        dbSize: data.dbSizeMB || 0,
        dbType: data.dbType || 'SQLite',
        performance: data.performance || 0,
        memoryMB: data.memoryMB || 0,
        cpuPercent: data.cpuPercent || 0,
        totalRequests: data.totalRequests || 0,
        totalErrors: data.totalErrors || 0,
        counts: data.counts || {},
        lastUpdate: data.lastUpdate || new Date().toLocaleTimeString('pt-BR')
      });
    } catch (error) {
      console.error('Erro ao buscar stats:', error);
    }
  };

  const getHealthColor = (status) => {
    return status === 'ok' ? '#4caf50' : '#f44336';
  };

  const getHealthIcon = (status) => {
    return status === 'ok' ? <CheckCircle /> : <Error />;
  };

  const metricCards = [
    {
      title: 'Uptime',
      value: stats.uptime,
      icon: <Timer sx={{ fontSize: 40 }} />,
      gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      color: '#667eea'
    },
    {
      title: 'Tempo Médio Resposta',
      value: `${stats.avgResponseTime}ms`,
      icon: <Speed sx={{ fontSize: 40 }} />,
      gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
      color: '#f093fb',
      progress: Math.min(stats.avgResponseTime / 2, 100) // Normalizado para 200ms máximo
    },
    {
      title: 'Taxa de Erro',
      value: `${(stats.errorRate * 100).toFixed(2)}%`,
      icon: <Error sx={{ fontSize: 40 }} />,
      gradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
      color: '#fa709a',
      progress: Math.min(stats.errorRate * 100, 100)
    },
    {
      title: 'Tamanho do Banco',
      value: `${stats.dbSize}MB`,
      icon: <Storage sx={{ fontSize: 40 }} />,
      gradient: 'linear-gradient(135deg, #30cfd0 0%, #330867 100%)',
      color: '#30cfd0'
    },
    {
      title: 'Processos S-2500',
      value: stats.counts.processos ?? 0,
      icon: <Calculate sx={{ fontSize: 40 }} />,
      gradient: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
      color: '#a8edea'
    },
    {
      title: 'Performance Geral',
      value: `${stats.performance}%`,
      icon: <TrendingUp sx={{ fontSize: 40 }} />,
      gradient: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)',
      color: '#ff9a9e',
      progress: stats.performance
    }
  ];

  return (
    <Box sx={{ 
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      p: 3
    }}>
      {/* Header */}
      <Box sx={{ 
        mb: 4, 
        p: 3, 
        background: 'rgba(255, 255, 255, 0.95)',
        borderRadius: 3,
        boxShadow: '0 8px 32px rgba(0,0,0,0.1)',
        backdropFilter: 'blur(10px)'
      }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <Dashboard sx={{ fontSize: 40, color: '#667eea' }} />
            <Box>
              <Typography variant="h4" sx={{ 
                fontWeight: 'bold', 
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent'
              }}>
                Monitoramento do Sistema
              </Typography>
              <Typography variant="body2" sx={{ color: '#666', mt: 0.5 }}>
                Acompanhamento em tempo real • Última atualização: {stats.lastUpdate}
              </Typography>
            </Box>
          </Box>

          {healthStatus && (
            <Chip 
              icon={getHealthIcon(healthStatus.status)}
              label={healthStatus.status === 'ok' ? 'Sistema Online' : 'Sistema Offline'}
              sx={{ 
                bgcolor: getHealthColor(healthStatus.status),
                color: 'white',
                fontWeight: 'bold',
                px: 2,
                py: 2.5,
                '& .MuiChip-icon': { color: 'white', fontSize: 20 }
              }}
            />
          )}
        </Box>
      </Box>

      {/* Loading State */}
      {loading && (
        <Box sx={{ textAlign: 'center', py: 10 }}>
          <CircularProgress size={60} sx={{ color: 'white' }} />
          <Typography variant="h6" sx={{ color: 'white', mt: 2 }}>
            Carregando dados do sistema...
          </Typography>
        </Box>
      )}

      {/* Métricas Cards */}
      {!loading && (
        <Grid container spacing={3}>
          {metricCards.map((metric, index) => (
            <Grid item xs={12} sm={6} md={4} key={index}>
              <Card sx={{ 
                background: 'rgba(255, 255, 255, 0.95)',
                borderRadius: 3,
                boxShadow: '0 4px 20px rgba(0,0,0,0.1)',
                transition: 'all 0.3s',
                '&:hover': {
                  transform: 'translateY(-8px)',
                  boxShadow: '0 12px 40px rgba(0,0,0,0.2)'
                },
                height: '100%'
              }}>
                <CardContent sx={{ p: 3 }}>
                  <Box sx={{ 
                    width: 70,
                    height: 70,
                    borderRadius: 2,
                    background: metric.gradient,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'white',
                    mb: 2,
                    boxShadow: `0 4px 20px ${metric.color}40`
                  }}>
                    {metric.icon}
                  </Box>

                  <Typography variant="body2" color="textSecondary" sx={{ mb: 1, fontWeight: 500 }}>
                    {metric.title}
                  </Typography>
                  
                  <Typography variant="h4" sx={{ 
                    fontWeight: 'bold',
                    background: metric.gradient,
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                    mb: 2
                  }}>
                    {metric.value}
                  </Typography>

                  {metric.progress !== undefined && (
                    <Box>
                      <LinearProgress 
                        variant="determinate" 
                        value={metric.progress} 
                        sx={{ 
                          height: 8,
                          borderRadius: 4,
                          bgcolor: '#e0e0e0',
                          '& .MuiLinearProgress-bar': {
                            background: metric.gradient,
                            borderRadius: 4
                          }
                        }}
                      />
                      <Typography variant="caption" color="textSecondary" sx={{ mt: 0.5, display: 'block' }}>
                        {metric.progress.toFixed(1)}% do limite
                      </Typography>
                    </Box>
                  )}
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {/* Alertas do Sistema */}
      {!loading && (
        <Box sx={{ mt: 4 }}>
          <Card sx={{ 
            background: 'rgba(255, 255, 255, 0.95)',
            borderRadius: 3,
            boxShadow: '0 4px 20px rgba(0,0,0,0.1)'
          }}>
            <CardContent>
              <Typography variant="h6" sx={{ 
                mb: 3,
                fontWeight: 'bold',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent'
              }}>
                📢 Alertas e Notificações
              </Typography>
              
              <Divider sx={{ mb: 3 }} />

              <Grid container spacing={2}>
                {healthStatus?.status === 'ok' ? (
                  <Grid item xs={12}>
                    <Alert severity="success" sx={{ borderRadius: 2 }}>
                      <strong>Sistema estável</strong> - Todos os serviços operando normalmente
                    </Alert>
                  </Grid>
                ) : (
                  <Grid item xs={12}>
                    <Alert severity="error" sx={{ borderRadius: 2 }}>
                      <strong>Sistema com problemas</strong> - Verifique a conexão com o backend
                    </Alert>
                  </Grid>
                )}
                
                <Grid item xs={12}>
                  <Alert severity={stats.avgResponseTime <= 200 ? "info" : "warning"} sx={{ borderRadius: 2 }}>
                    <strong>Performance</strong> - Tempo de resposta médio em {stats.avgResponseTime}ms {stats.avgResponseTime <= 200 ? '(ótimo)' : stats.avgResponseTime <= 500 ? '(aceitável)' : '(lento)'}
                  </Alert>
                </Grid>

                {stats.dbSize > 50 && (
                  <Grid item xs={12}>
                    <Alert severity="warning" sx={{ borderRadius: 2 }}>
                      <strong>Atenção</strong> - Banco de dados atingiu {stats.dbSize}MB. Considere arquivamento de dados antigos.
                    </Alert>
                  </Grid>
                )}

                {stats.totalRequests > 0 && (
                  <Grid item xs={12}>
                    <Alert severity="info" sx={{ borderRadius: 2 }}>
                      <strong>Atividade</strong> - {stats.totalRequests} requisições processadas ({stats.totalErrors} erros)
                    </Alert>
                  </Grid>
                )}
              </Grid>
            </CardContent>
          </Card>
        </Box>
      )}

      {/* Informações do Sistema */}
      {!loading && (
        <Box sx={{ mt: 4 }}>
          <Card sx={{ 
            background: 'rgba(255, 255, 255, 0.95)',
            borderRadius: 3,
            boxShadow: '0 4px 20px rgba(0,0,0,0.1)'
          }}>
            <CardContent>
              <Typography variant="h6" sx={{ 
                mb: 3,
                fontWeight: 'bold',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent'
              }}>
                ℹ️ Informações do Sistema
              </Typography>

              <Divider sx={{ mb: 3 }} />

              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <Paper sx={{ p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
                    <Typography variant="caption" color="textSecondary">
                      <strong>Backend API:</strong> FastAPI (porta 8001)
                    </Typography>
                  </Paper>
                </Grid>

                <Grid item xs={12} md={6}>
                  <Paper sx={{ p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
                    <Typography variant="caption" color="textSecondary">
                      <strong>Banco de Dados:</strong> {stats.dbType || 'SQLite'} ({stats.dbSize}MB)
                    </Typography>
                  </Paper>
                </Grid>

                <Grid item xs={12} md={6}>
                  <Paper sx={{ p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
                    <Typography variant="caption" color="textSecondary">
                      <strong>Memória do Processo:</strong> {stats.memoryMB}MB | CPU: {stats.cpuPercent}%
                    </Typography>
                  </Paper>
                </Grid>

                <Grid item xs={12} md={6}>
                  <Paper sx={{ p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
                    <Typography variant="caption" color="textSecondary">
                      <strong>Ambiente:</strong> Desenvolvimento
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>

              <Divider sx={{ my: 3 }} />

              <Typography variant="subtitle2" sx={{ mb: 2, fontWeight: 'bold', color: '#555' }}>
                📊 Contadores do Sistema
              </Typography>
              <Grid container spacing={2}>
                {[
                  { label: 'Processos S-2500', value: stats.counts.processos },
                  { label: 'Trabalhadores', value: stats.counts.trabalhadores },
                  { label: 'Cálculos S-2501', value: stats.counts.calculos },
                  { label: 'Retornos S-5501', value: stats.counts.retornos },
                  { label: 'Certificados', value: stats.counts.certificados },
                  { label: 'Usuários', value: stats.counts.usuarios },
                ].map((item, idx) => (
                  <Grid item xs={6} md={4} key={idx}>
                    <Paper sx={{ p: 1.5, bgcolor: '#f0f4ff', borderRadius: 2, textAlign: 'center' }}>
                      <Typography variant="h5" sx={{ fontWeight: 'bold', color: '#667eea' }}>
                        {item.value ?? 0}
                      </Typography>
                      <Typography variant="caption" color="textSecondary">
                        {item.label}
                      </Typography>
                    </Paper>
                  </Grid>
                ))}
              </Grid>

              <Box sx={{ mt: 3, p: 2, bgcolor: '#e3f2fd', borderRadius: 2 }}>
                <Typography variant="caption" color="textSecondary">
                  💡 <strong>Atualização automática:</strong> Este dashboard atualiza a cada 30 segundos.
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Box>
      )}
    </Box>
  );
}
