/**
 * Relatório de Correções Monetárias - Sistema S-2501 (Redesign Moderno)
 * Versão com gradientes e ícones modernos
 */

import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Grid,
  Alert,
  Chip,
  CircularProgress,
  IconButton,
  Tooltip,
  Divider,
  Radio,
  RadioGroup,
  FormControlLabel,
  FormControl,
  Button
} from '@mui/material';
import {
  PictureAsPdf,
  TableChart,
  Search,
  Assessment,
  Description,
  Calculate,
  TrendingUp,
  AccountBalance,
  AttachMoney,
  GetApp,
  ListAlt
} from '@mui/icons-material';
import axios from 'axios';
import { gerarGuiaPagamento } from '../../utils/pdfGenerator';

const API_BASE_URL = 'http://localhost:8001/api/correcoes';
const API_RELATORIOS_URL = 'http://localhost:8001/api/relatorios';

export default function CorrecaoMonetariaReport() {
  const [reportType, setReportType] = useState('resumo');
  const [searchMode, setSearchMode] = useState('processo'); // 'processo' | 'cpf' | 'todos'
  const [searchTerm, setSearchTerm] = useState('');
  const [processoId, setProcessoId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);
  const [processosList, setProcessosList] = useState([]);
  const [showResults, setShowResults] = useState(false);

  // Nova função de busca de processos
  const handleSearchProcessos = async () => {
    setLoading(true);
    setError(null);
    setProcessosList([]);
    setShowResults(false);

    try {
      let response;
      let resultados = [];
      
      if (searchMode === 'todos') {
        // Buscar todos os processos
        response = await axios.get(`${API_RELATORIOS_URL}/listar?skip=0&limit=100`);
        resultados = response.data.processos || [];
      } else {
        // Buscar por filtro (processo ou CPF)
        if (!searchTerm.trim()) {
          setError(`Informe o ${searchMode === 'processo' ? 'número do processo' : 'CPF'}`);
          setLoading(false);
          return;
        }
        response = await axios.get(`${API_RELATORIOS_URL}/buscar?filtro=${searchTerm}`);
        resultados = Array.isArray(response.data) ? response.data : [response.data];
      }

      setProcessosList(resultados);
      setShowResults(true);

    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao buscar processos');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!processoId) {
      setError('Informe o ID do processo');
      return;
    }

    setLoading(true);
    setError(null);
    setData(null);

    try {
      let response;
      switch (reportType) {
        case 'resumo':
          response = await axios.get(`${API_BASE_URL}/manual/resumo/${processoId}`);
          break;
        case 'detalhes':
          response = await axios.get(`${API_BASE_URL}/manual/processo/${processoId}`);
          break;
        case 'auto100':
          response = await axios.get(`${API_BASE_URL}/auto100/${processoId}`);
          break;
        default:
          throw new Error('Tipo de relatório inválido');
      }
      setData(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao buscar dados');
    } finally {
      setLoading(false);
    }
  };

  // Funções de download dos novos relatórios
  const downloadPDF = (evtContProcId) => {
    window.open(`${API_RELATORIOS_URL}/resumo/${evtContProcId}/pdf`, '_blank');
  };

  const downloadExcel = (evtContProcId) => {
    window.open(`${API_RELATORIOS_URL}/resumo/${evtContProcId}/excel`, '_blank');
  };

  const downloadCSV = (evtContProcId) => {
    window.open(`${API_RELATORIOS_URL}/resumo/${evtContProcId}/csv`, '_blank');
  };

  const downloadDCTFWeb = (evtContProcId) => {
    window.open(`${API_RELATORIOS_URL}/resumo/${evtContProcId}/dctfweb`, '_blank');
  };

  const exportPDF = () => {
    if (!data) {
      alert('Nenhum dado para exportar. Por favor, busque um processo primeiro.');
      return;
    }

    try {
      // Preparar dados para o PDF
      const dadosParaPDF = {
        numero_processo: processoId,
        numero_documento: `GP-${processoId}-${new Date().getTime()}`,
        nome_trabalhador: data.nome_trabalhador || data.trabalhador?.nome || 'N/A',
        cpf_trabalhador: data.cpf_trabalhador || data.trabalhador?.cpf || 'N/A',
        vara: data.vara || data.processo?.vara || 'N/A',
        cnpj_empregador: data.cnpj_empregador || data.empregador?.cnpj || 'N/A',
        razao_social: data.razao_social || data.empregador?.razao_social || 'N/A',
        cod_receita: data.cod_receita || 'N/A',
        cod_fpas: data.cod_fpas || 'N/A',
        cod_terc: data.cod_terc || 'N/A',
        correcoes: Array.isArray(data) ? data : (data.correcoes || []),
        totais: data.totais || null
      };

      // Gerar PDF
      const nomeArquivo = gerarGuiaPagamento(dadosParaPDF, reportType);
      
      // Feedback para usuário
      alert(`✅ PDF gerado com sucesso!\n\nArquivo: ${nomeArquivo}`);
    } catch (err) {
      console.error('Erro ao gerar PDF:', err);
      alert('❌ Erro ao gerar PDF. Verifique o console para mais detalhes.');
    }
  };

  const exportExcel = () => {
    alert('Exportação Excel - Em desenvolvimento');
  };

  const reportTypes = [
    { 
      type: 'resumo', 
      title: 'Resumo Consolidado', 
      icon: <Description sx={{ fontSize: 50 }} />,
      description: 'Visão geral de todas as correções',
      gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      color: '#667eea'
    },
    { 
      type: 'detalhes', 
      title: 'Detalhes por Correção', 
      icon: <TableChart sx={{ fontSize: 50 }} />,
      description: 'Breakdown completo de cálculos',
      gradient: 'linear-gradient(135deg, #764ba2 0%, #f093fb 100%)',
      color: '#764ba2'
    },
    { 
      type: 'auto100', 
      title: 'Cálculo Auto 100%', 
      icon: <Calculate sx={{ fontSize: 50 }} />,
      description: 'Parcelamentos automáticos',
      gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
      color: '#f093fb'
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
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <Assessment sx={{ fontSize: 40, color: '#667eea' }} />
          <Box>
            <Typography variant="h4" sx={{ 
              fontWeight: 'bold', 
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent'
            }}>
              Relatórios de Correção Monetária
            </Typography>
            <Typography variant="body2" sx={{ color: '#666', mt: 0.5 }}>
              Visualize e exporte dados de correções SELIC, multas e parcelamentos
            </Typography>
          </Box>
        </Box>
      </Box>

      {/* Cards de Seleção de Tipo de Relatório */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {reportTypes.map((item) => (
          <Grid item xs={12} md={4} key={item.type}>
            <Card 
              onClick={() => setReportType(item.type)}
              sx={{ 
                cursor: 'pointer',
                transition: 'all 0.3s',
                background: reportType === item.type 
                  ? item.gradient
                  : 'rgba(255, 255, 255, 0.95)',
                color: reportType === item.type ? 'white' : '#333',
                '&:hover': {
                  transform: 'translateY(-8px)',
                  boxShadow: '0 12px 40px rgba(0,0,0,0.2)'
                },
                borderRadius: 3,
                border: reportType === item.type ? '3px solid white' : '2px solid #e0e0e0',
                height: '100%'
              }}
            >
              <CardContent sx={{ textAlign: 'center', p: 3 }}>
                <Box sx={{ 
                  color: reportType === item.type ? 'white' : item.color,
                  mb: 2
                }}>
                  {item.icon}
                </Box>
                <Typography variant="h6" sx={{ fontWeight: 'bold', mb: 1 }}>
                  {item.title}
                </Typography>
                <Typography variant="body2" sx={{ 
                  opacity: reportType === item.type ? 0.9 : 0.7 
                }}>
                  {item.description}
                </Typography>
                {reportType === item.type && (
                  <Chip 
                    label="✓ Selecionado" 
                    size="small" 
                    sx={{ 
                      mt: 2, 
                      bgcolor: 'white', 
                      color: item.color,
                      fontWeight: 'bold'
                    }} 
                  />
                )}
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Barra de Busca Aprimorada */}
      <Card sx={{ 
        mb: 3, 
        background: 'rgba(255, 255, 255, 0.95)',
        borderRadius: 3,
        boxShadow: '0 4px 20px rgba(0,0,0,0.1)'
      }}>
        <CardContent>
          {/* Radio Buttons para Modo de Busca */}
          <FormControl component="fieldset" sx={{ mb: 3 }}>
            <Typography variant="subtitle2" sx={{ mb: 1, color: '#667eea', fontWeight: 'bold' }}>
              🔍 Como deseja buscar?
            </Typography>
            <RadioGroup
              row
              value={searchMode}
              onChange={(e) => {
                setSearchMode(e.target.value);
                setSearchTerm('');
                setProcessosList([]);
                setShowResults(false);
              }}
            >
              <FormControlLabel 
                value="processo" 
                control={<Radio sx={{ color: '#667eea', '&.Mui-checked': { color: '#667eea' } }} />} 
                label="Buscar por Processo" 
              />
              <FormControlLabel 
                value="cpf" 
                control={<Radio sx={{ color: '#764ba2', '&.Mui-checked': { color: '#764ba2' } }} />} 
                label="Buscar por CPF" 
              />
              <FormControlLabel 
                value="todos" 
                control={<Radio sx={{ color: '#f093fb', '&.Mui-checked': { color: '#f093fb' } }} />} 
                label="Buscar Todos" 
              />
            </RadioGroup>
          </FormControl>

          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={9}>
              <TextField
                fullWidth
                label={
                  searchMode === 'processo' 
                    ? 'Número do Processo' 
                    : searchMode === 'cpf' 
                    ? 'CPF do Trabalhador' 
                    : 'Buscar Todos (campo desabilitado)'
                }
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder={
                  searchMode === 'processo' 
                    ? 'Ex: 0001234-56.2020.5.02.0001' 
                    : searchMode === 'cpf'
                    ? 'Ex: 123.456.789-00'
                    : 'Clique em Buscar para listar todos os processos'
                }
                disabled={searchMode === 'todos'}
                helperText={
                  searchMode === 'processo' 
                    ? 'Digite o número completo do processo trabalhista' 
                    : searchMode === 'cpf'
                    ? 'Digite o CPF do trabalhador (com ou sem pontos/traços)'
                    : 'Modo: listar todos os processos com cálculos'
                }
                onKeyPress={(e) => e.key === 'Enter' && handleSearchProcessos()}
                InputProps={{
                  startAdornment: searchMode === 'todos' 
                    ? <ListAlt sx={{ color: '#f093fb', mr: 1 }} />
                    : <Search sx={{ color: '#667eea', mr: 1 }} />
                }}
                sx={{
                  '& .MuiOutlinedInput-root': {
                    borderRadius: '24px', // 🎯 BORDAS ARREDONDADAS
                    '&.Mui-focused fieldset': {
                      borderColor: '#667eea'
                    }
                  },
                  '& .MuiInputLabel-root.Mui-focused': {
                    color: '#667eea'
                  }
                }}
              />
            </Grid>

            <Grid item xs={12} md={3}>
              <Box
                onClick={handleSearchProcessos}
                disabled={loading || (searchMode !== 'todos' && !searchTerm)}
                sx={{ 
                  height: '56px',
                  background: loading || (searchMode !== 'todos' && !searchTerm)
                    ? '#ccc' 
                    : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  borderRadius: '24px', // 🎯 BORDAS ARREDONDADAS
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: loading || (searchMode !== 'todos' && !searchTerm) ? 'not-allowed' : 'pointer',
                  color: 'white',
                  fontWeight: 'bold',
                  gap: 1,
                  transition: 'all 0.3s',
                  '&:hover': {
                    background: loading || (searchMode !== 'todos' && !searchTerm)
                      ? '#ccc'
                      : 'linear-gradient(135deg, #764ba2 0%, #667eea 100%)',
                    transform: loading || (searchMode !== 'todos' && !searchTerm) ? 'none' : 'scale(1.02)'
                  }
                }}
              >
                {loading ? <CircularProgress size={20} color="inherit" /> : <Search />}
                <Typography variant="button">
                  {loading ? 'Buscando...' : searchMode === 'todos' ? 'Listar Todos' : 'Buscar Processos'}
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Tabela de Resultados da Busca */}
      {showResults && processosList.length > 0 && (
        <Card sx={{ 
          mb: 3,
          background: 'rgba(255, 255, 255, 0.95)',
          borderRadius: 3,
          boxShadow: '0 4px 20px rgba(0,0,0,0.1)'
        }}>
          <CardContent>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Typography variant="h6" sx={{ 
                fontWeight: 'bold',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent'
              }}>
                📋 Processos Encontrados ({processosList.length})
              </Typography>
            </Box>

            <TableContainer component={Paper} sx={{ borderRadius: 2, boxShadow: '0 2px 10px rgba(0,0,0,0.05)' }}>
              <Table>
                <TableHead>
                  <TableRow sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
                    <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Processo</TableCell>
                    <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>CPF</TableCell>
                    <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Período</TableCell>
                    <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Total Atualizado</TableCell>
                    <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Parcelas</TableCell>
                    <TableCell sx={{ color: 'white', fontWeight: 'bold', textAlign: 'center' }}>Downloads</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {processosList.map((proc, index) => (
                    <TableRow 
                      key={proc.id || index} 
                      sx={{ 
                        '&:nth-of-type(odd)': { bgcolor: '#f5f5f5' },
                        '&:hover': { bgcolor: '#e3f2fd', cursor: 'pointer' }
                      }}
                    >
                      <TableCell sx={{ fontWeight: 'bold', color: '#667eea' }}>
                        {proc.nrProcTrab || 'N/A'}
                      </TableCell>
                      <TableCell>{proc.cpfTrab || 'N/A'}</TableCell>
                      <TableCell>{proc.perApurPgto || 'N/A'}</TableCell>
                      <TableCell sx={{ color: '#4caf50', fontWeight: 'bold' }}>
                        {proc.total_atualizado 
                          ? `R$ ${proc.total_atualizado.toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.')}`
                          : 'N/A'}
                      </TableCell>
                      <TableCell>
                        {proc.num_parcelas 
                          ? <Chip label={`${proc.num_parcelas}x`} size="small" color="primary" />
                          : '-'}
                      </TableCell>
                      <TableCell sx={{ textAlign: 'center' }}>
                        <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>
                          <Tooltip title="Baixar PDF">
                            <IconButton
                              size="small"
                              onClick={() => downloadPDF(proc.id)}
                              sx={{ 
                                bgcolor: '#f44336',
                                color: 'white',
                                '&:hover': { bgcolor: '#d32f2f', transform: 'scale(1.1)' },
                                transition: 'all 0.2s',
                                width: 32,
                                height: 32
                              }}
                            >
                              <PictureAsPdf fontSize="small" />
                            </IconButton>
                          </Tooltip>
                          <Tooltip title="Baixar Excel">
                            <IconButton
                              size="small"
                              onClick={() => downloadExcel(proc.id)}
                              sx={{ 
                                bgcolor: '#4caf50',
                                color: 'white',
                                '&:hover': { bgcolor: '#388e3c', transform: 'scale(1.1)' },
                                transition: 'all 0.2s',
                                width: 32,
                                height: 32
                              }}
                            >
                              <TableChart fontSize="small" />
                            </IconButton>
                          </Tooltip>
                          <Tooltip title="Baixar CSV">
                            <IconButton
                              size="small"
                              onClick={() => downloadCSV(proc.id)}
                              sx={{ 
                                bgcolor: '#ff9800',
                                color: 'white',
                                '&:hover': { bgcolor: '#f57c00', transform: 'scale(1.1)' },
                                transition: 'all 0.2s',
                                width: 32,
                                height: 32
                              }}
                            >
                              <GetApp fontSize="small" />
                            </IconButton>
                          </Tooltip>
                          <Tooltip title="Baixar DCTFWeb">
                            <IconButton
                              size="small"
                              onClick={() => downloadDCTFWeb(proc.id)}
                              sx={{ 
                                bgcolor: '#2196f3',
                                color: 'white',
                                '&:hover': { bgcolor: '#1976d2', transform: 'scale(1.1)' },
                                transition: 'all 0.2s',
                                width: 32,
                                height: 32
                              }}
                            >
                              <AccountBalance fontSize="small" />
                            </IconButton>
                          </Tooltip>
                        </Box>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>

            {/* Info Footer */}
            <Box sx={{ mt: 2, p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
              <Typography variant="caption" color="textSecondary">
                💡 <strong>Dica:</strong> Clique nos ícones coloridos para fazer download dos relatórios nos formatos PDF (vermelho), Excel (verde), CSV (laranja) ou DCTFWeb (azul).
              </Typography>
            </Box>
          </CardContent>
        </Card>
      )}

      {/* Mensagem quando nenhum processo é encontrado */}
      {showResults && processosList.length === 0 && (
        <Alert 
          severity="info" 
          sx={{ 
            mb: 3,
            background: 'rgba(255, 255, 255, 0.95)',
            borderRadius: 2
          }}
        >
          Nenhum processo encontrado com os critérios de busca informados.
        </Alert>
      )}

      {/* Barra de Busca ANTIGA (mantida para compatibilidade) */}
      <Card sx={{ 
        mb: 3, 
        background: 'rgba(255, 255, 255, 0.95)',
        borderRadius: 3,
        boxShadow: '0 4px 20px rgba(0,0,0,0.1)',
        display: 'none' // Ocultar versão antiga
      }}>
        <CardContent>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={9}>
              <TextField
                fullWidth
                label="ID do Processo (evt_cont_proc_id)"
                value={processoId}
                onChange={(e) => setProcessoId(e.target.value)}
                placeholder="Ex: 12345"
                helperText="Digite o ID do processo para visualizar o relatório selecionado"
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                InputProps={{
                  startAdornment: <Search sx={{ color: '#667eea', mr: 1 }} />
                }}
                sx={{
                  '& .MuiOutlinedInput-root': {
                    '&.Mui-focused fieldset': {
                      borderColor: '#667eea'
                    }
                  },
                  '& .MuiInputLabel-root.Mui-focused': {
                    color: '#667eea'
                  }
                }}
              />
            </Grid>

            <Grid item xs={12} md={3}>
              <Box
                onClick={handleSearch}
                disabled={loading || !processoId}
                sx={{ 
                  height: '56px',
                  background: loading || !processoId 
                    ? '#ccc' 
                    : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  borderRadius: 1,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: loading || !processoId ? 'not-allowed' : 'pointer',
                  color: 'white',
                  fontWeight: 'bold',
                  gap: 1,
                  transition: 'all 0.3s',
                  '&:hover': {
                    background: loading || !processoId 
                      ? '#ccc'
                      : 'linear-gradient(135deg, #764ba2 0%, #667eea 100%)',
                    transform: loading || !processoId ? 'none' : 'scale(1.02)'
                  }
                }}
              >
                {loading ? <CircularProgress size={20} color="inherit" /> : <Search />}
                <Typography variant="button">
                  {loading ? 'Buscando...' : 'Buscar Relatório'}
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Mensagem de Erro */}
      {error && (
        <Alert 
          severity="error" 
          sx={{ 
            mb: 3,
            background: 'rgba(255, 255, 255, 0.95)',
            borderRadius: 2,
            '& .MuiAlert-icon': { fontSize: 28 }
          }}
          onClose={() => setError(null)}
        >
          {error}
        </Alert>
      )}

      {/* Área de Resultados */}
      {data && (
        <Card sx={{ 
          background: 'rgba(255, 255, 255, 0.95)',
          borderRadius: 3,
          boxShadow: '0 8px 32px rgba(0,0,0,0.1)'
        }}>
          <CardContent>
            {/* Cabeçalho do Relatório */}
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                <TrendingUp sx={{ fontSize: 32, color: '#667eea' }} />
                <Box>
                  <Typography variant="h6" sx={{ 
                    fontWeight: 'bold',
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent'
                  }}>
                    {reportType === 'resumo' ? 'Resumo Consolidado' : 
                     reportType === 'detalhes' ? 'Detalhes por Correção' : 
                     'Cálculo Auto 100%'}
                  </Typography>
                  <Typography variant="caption" color="textSecondary">
                    Processo ID: {processoId}
                  </Typography>
                </Box>
              </Box>
              
              <Box sx={{ display: 'flex', gap: 1 }}>
                <Tooltip title="Exportar PDF">
                  <IconButton
                    onClick={exportPDF}
                    sx={{ 
                      bgcolor: '#f44336',
                      color: 'white',
                      '&:hover': { bgcolor: '#d32f2f', transform: 'scale(1.1)' },
                      transition: 'all 0.2s'
                    }}
                  >
                    <PictureAsPdf />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Exportar Excel">
                  <IconButton
                    onClick={exportExcel}
                    sx={{ 
                      bgcolor: '#4caf50',
                      color: 'white',
                      '&:hover': { bgcolor: '#388e3c', transform: 'scale(1.1)' },
                      transition: 'all 0.2s'
                    }}
                  >
                    <TableChart />
                  </IconButton>
                </Tooltip>
              </Box>
            </Box>

            <Divider sx={{ mb: 3 }} />

            {/* Métricas Principais - Cards Coloridos com Gradiente */}
            {reportType === 'resumo' && data.totais && (
              <Grid container spacing={3} sx={{ mb: 4 }}>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ 
                    p: 3, 
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    color: 'white',
                    borderRadius: 3,
                    boxShadow: '0 4px 20px rgba(102, 126, 234, 0.4)',
                    textAlign: 'center',
                    transition: 'transform 0.3s',
                    '&:hover': { transform: 'scale(1.05)' }
                  }}>
                    <AccountBalance sx={{ fontSize: 40, mb: 1, opacity: 0.9 }} />
                    <Typography variant="caption" sx={{ opacity: 0.9, display: 'block', mb: 1 }}>
                      Total Devido
                    </Typography>
                    <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                      R$ {data.totais.total_devido?.toFixed(2) || '0.00'}
                    </Typography>
                  </Paper>
                </Grid>

                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ 
                    p: 3, 
                    background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
                    color: 'white',
                    borderRadius: 3,
                    boxShadow: '0 4px 20px rgba(240, 147, 251, 0.4)',
                    textAlign: 'center',
                    transition: 'transform 0.3s',
                    '&:hover': { transform: 'scale(1.05)' }
                  }}>
                    <TrendingUp sx={{ fontSize: 40, mb: 1, opacity: 0.9 }} />
                    <Typography variant="caption" sx={{ opacity: 0.9, display: 'block', mb: 1 }}>
                      SELIC Acumulada
                    </Typography>
                    <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                      R$ {data.totais.total_selic?.toFixed(2) || '0.00'}
                    </Typography>
                  </Paper>
                </Grid>

                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ 
                    p: 3, 
                    background: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
                    color: 'white',
                    borderRadius: 3,
                    boxShadow: '0 4px 20px rgba(250, 112, 154, 0.4)',
                    textAlign: 'center',
                    transition: 'transform 0.3s',
                    '&:hover': { transform: 'scale(1.05)' }
                  }}>
                    <Assessment sx={{ fontSize: 40, mb: 1, opacity: 0.9 }} />
                    <Typography variant="caption" sx={{ opacity: 0.9, display: 'block', mb: 1 }}>
                      Multa
                    </Typography>
                    <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                      R$ {data.totais.total_multa?.toFixed(2) || '0.00'}
                    </Typography>
                  </Paper>
                </Grid>

                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ 
                    p: 3, 
                    background: 'linear-gradient(135deg, #30cfd0 0%, #330867 100%)',
                    color: 'white',
                    borderRadius: 3,
                    boxShadow: '0 4px 20px rgba(48, 207, 208, 0.4)',
                    textAlign: 'center',
                    transition: 'transform 0.3s',
                    '&:hover': { transform: 'scale(1.05)' }
                  }}>
                    <AttachMoney sx={{ fontSize: 40, mb: 1, opacity: 0.9 }} />
                    <Typography variant="caption" sx={{ opacity: 0.9, display: 'block', mb: 1 }}>
                      Total Geral
                    </Typography>
                    <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                      R$ {data.totais.total_geral?.toFixed(2) || '0.00'}
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
            )}

            {/* Tabela de Dados */}
            <TableContainer component={Paper} sx={{ borderRadius: 2, boxShadow: '0 2px 10px rgba(0,0,0,0.05)' }}>
              <Table>
                <TableHead>
                  <TableRow sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
                    {reportType === 'resumo' && (
                      <>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Nº</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Competência</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Vencimento</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Valor Devido</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>SELIC</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Multa</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Total</TableCell>
                      </>
                    )}
                    {reportType === 'detalhes' && (
                      <>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>ID</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Competência</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Vencimento</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Devido</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>SELIC</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Multa</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Total Corrigido</TableCell>
                      </>
                    )}
                    {reportType === 'auto100' && (
                      <>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Parcela</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Vencimento</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Valor Original</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>SELIC</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Multa</TableCell>
                        <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Total</TableCell>
                      </>
                    )}
                  </TableRow>
                </TableHead>
                <TableBody>
                  {reportType === 'resumo' && data.correcoes && data.correcoes.map((item, index) => (
                    <TableRow key={index} sx={{ '&:nth-of-type(odd)': { bgcolor: '#f5f5f5' } }}>
                      <TableCell>{index + 1}</TableCell>
                      <TableCell>{item.competencia || '-'}</TableCell>
                      <TableCell>{item.dt_vencimento || '-'}</TableCell>
                      <TableCell>R$ {item.vlr_devido?.toFixed(2) || '0.00'}</TableCell>
                      <TableCell sx={{ color: '#f093fb', fontWeight: 'bold' }}>
                        R$ {item.vlr_selic?.toFixed(2) || '0.00'}
                      </TableCell>
                      <TableCell sx={{ color: '#fa709a', fontWeight: 'bold' }}>
                        R$ {item.vlr_multa?.toFixed(2) || '0.00'}
                      </TableCell>
                      <TableCell sx={{ color: '#667eea', fontWeight: 'bold' }}>
                        R$ {item.vlr_total_corrigido?.toFixed(2) || '0.00'}
                      </TableCell>
                    </TableRow>
                  ))}

                  {reportType === 'detalhes' && Array.isArray(data) && data.map((item) => (
                    <TableRow key={item.id} sx={{ '&:nth-of-type(odd)': { bgcolor: '#f5f5f5' } }}>
                      <TableCell>{item.id}</TableCell>
                      <TableCell>{item.competencia || '-'}</TableCell>
                      <TableCell>{item.dt_vencimento || '-'}</TableCell>
                      <TableCell>R$ {item.vlr_devido?.toFixed(2) || '0.00'}</TableCell>
                      <TableCell sx={{ color: '#f093fb', fontWeight: 'bold' }}>
                        R$ {item.vlr_selic?.toFixed(2) || '0.00'}
                      </TableCell>
                      <TableCell sx={{ color: '#fa709a', fontWeight: 'bold' }}>
                        R$ {item.vlr_multa?.toFixed(2) || '0.00'}
                      </TableCell>
                      <TableCell sx={{ color: '#667eea', fontWeight: 'bold' }}>
                        R$ {item.vlr_total_corrigido?.toFixed(2) || '0.00'}
                      </TableCell>
                    </TableRow>
                  ))}

                  {reportType === 'auto100' && data.parcelas && data.parcelas.map((item, index) => (
                    <TableRow key={index} sx={{ '&:nth-of-type(odd)': { bgcolor: '#f5f5f5' } }}>
                      <TableCell>{item.parcela || '-'}</TableCell>
                      <TableCell>{item.dt_vencimento || '-'}</TableCell>
                      <TableCell>R$ {item.vlr_original?.toFixed(2) || '0.00'}</TableCell>
                      <TableCell sx={{ color: '#f093fb', fontWeight: 'bold' }}>
                        R$ {item.vlr_selic?.toFixed(2) || '0.00'}
                      </TableCell>
                      <TableCell sx={{ color: '#fa709a', fontWeight: 'bold' }}>
                        R$ {item.vlr_multa?.toFixed(2) || '0.00'}
                      </TableCell>
                      <TableCell sx={{ color: '#667eea', fontWeight: 'bold' }}>
                        R$ {item.vlr_total?.toFixed(2) || '0.00'}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>

            {/* Rodapé com informações */}
            <Box sx={{ mt: 3, p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
              <Typography variant="caption" color="textSecondary">
                💡 <strong>Dica:</strong> Utilize os botões de exportação acima para gerar PDF ou planilha Excel deste relatório.
              </Typography>
            </Box>
          </CardContent>
        </Card>
      )}

      {/* Estado Vazio */}
      {!data && !error && !loading && (
        <Card sx={{ 
          background: 'rgba(255, 255, 255, 0.95)',
          borderRadius: 3,
          p: 6,
          textAlign: 'center'
        }}>
          <Assessment sx={{ fontSize: 80, color: '#ccc', mb: 2 }} />
          <Typography variant="h6" color="textSecondary" gutterBottom>
            Nenhum relatório carregado
          </Typography>
          <Typography variant="body2" color="textSecondary">
            Selecione um tipo de relatório, digite o ID do processo e clique em "Buscar Relatório"
          </Typography>
        </Card>
      )}
    </Box>
  );
}
