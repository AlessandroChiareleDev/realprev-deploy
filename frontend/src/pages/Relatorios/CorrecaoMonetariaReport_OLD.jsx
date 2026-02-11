/**
 * Relatório de Correções Monetárias - Sistema S-2501
 * 
 * Componente para visualizar, filtrar e exportar dados de correções calculadas.
 * Integra com os endpoints existentes do backend.
 */

import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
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
  Divider,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Stack
} from '@mui/material';
import {
  PictureAsPdf,
  TableChart,
  Refresh,
  Search,
  Assessment
} from '@mui/icons-material';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8001/api/correcoes';

export default function CorrecaoMonetariaReport() {
  const [tipoRelatorio, setTipoRelatorio] = useState('resumo');
  const [processoId, setProcessoId] = useState('');
  const [loading, setLoading] = useState(false);
  const [erro, setErro] = useState(null);
  
  // Dados dos relatórios
  const [resumo, setResumo] = useState(null);
  const [detalhes, setDetalhes] = useState([]);
  const [auto100Data, setAuto100Data] = useState(null);

  const buscarResumo = async () => {
    if (!processoId) {
      setErro('Informe o ID do processo');
      return;
    }

    setLoading(true);
    setErro(null);

    try {
      const response = await axios.get(`${API_BASE_URL}/manual/resumo/${processoId}`);
      setResumo(response.data);
    } catch (error) {
      setErro(error.response?.data?.detail || 'Erro ao buscar resumo');
    } finally {
      setLoading(false);
    }
  };

  const buscarDetalhes = async () => {
    if (!processoId) {
      setErro('Informe o ID do processo');
      return;
    }

    setLoading(true);
    setErro(null);

    try {
      const response = await axios.get(`${API_BASE_URL}/manual/processo/${processoId}`);
      setDetalhes(response.data);
    } catch (error) {
      setErro(error.response?.data?.detail || 'Erro ao buscar detalhes');
    } finally {
      setLoading(false);
    }
  };

  const buscarAuto100 = async () => {
    if (!processoId) {
      setErro('Informe o ID do processo');
      return;
    }

    setLoading(true);
    setErro(null);

    try {
      const response = await axios.get(`${API_BASE_URL}/auto100/${processoId}`);
      setAuto100Data(response.data);
    } catch (error) {
      setErro(error.response?.data?.detail || 'Erro ao buscar cálculo automático');
    } finally {
      setLoading(false);
    }
  };

  const handleBuscar = () => {
    switch (tipoRelatorio) {
      case 'resumo':
        buscarResumo();
        break;
      case 'detalhes':
        buscarDetalhes();
        break;
      case 'auto100':
        buscarAuto100();
        break;
      default:
        break;
    }
  };

  const exportarPDF = () => {
    alert('Funcionalidade de exportação PDF em desenvolvimento');
    // TODO: Implementar geração de PDF com biblioteca como jsPDF ou react-pdf
  };

  const exportarExcel = () => {
    alert('Funcionalidade de exportação Excel em desenvolvimento');
    // TODO: Implementar exportação com biblioteca como xlsx/SheetJS
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
        <Assessment />
        Relatórios de Correção Monetária
      </Typography>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <FormControl fullWidth>
                <InputLabel>Tipo de Relatório</InputLabel>
                <Select
                  value={tipoRelatorio}
                  onChange={(e) => setTipoRelatorio(e.target.value)}
                  label="Tipo de Relatório"
                >
                  <MenuItem value="resumo">Resumo Consolidado</MenuItem>
                  <MenuItem value="detalhes">Detalhes por Correção</MenuItem>
                  <MenuItem value="auto100">Cálculo Automático 100%</MenuItem>
                </Select>
              </FormControl>
            </Grid>

            <Grid item xs={12} md={5}>
              <TextField
                fullWidth
                label="ID do Processo (evt_cont_proc_id)"
                type="number"
                value={processoId}
                onChange={(e) => setProcessoId(e.target.value)}
                placeholder="Ex: 789"
                onKeyPress={(e) => e.key === 'Enter' && handleBuscar()}
              />
            </Grid>

            <Grid item xs={12} md={3}>
              <Button
                fullWidth
                variant="contained"
                startIcon={<Search />}
                onClick={handleBuscar}
                disabled={loading}
                sx={{ height: 56 }}
              >
                {loading ? 'Buscando...' : 'Buscar'}
              </Button>
            </Grid>
          </Grid>

          {erro && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {erro}
            </Alert>
          )}
        </CardContent>
      </Card>

      {/* RESUMO CONSOLIDADO */}
      {tipoRelatorio === 'resumo' && resumo && (
        <Card>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
              <Typography variant="h6">Resumo Consolidado - Processo {processoId}</Typography>
              <Stack direction="row" spacing={1}>
                <Button size="small" startIcon={<PictureAsPdf />} onClick={exportarPDF}>
                  PDF
                </Button>
                <Button size="small" startIcon={<TableChart />} onClick={exportarExcel}>
                  Excel
                </Button>
              </Stack>
            </Stack>

            <Grid container spacing={2} mb={3}>
              <Grid item xs={12} sm={6} md={3}>
                <Paper sx={{ p: 2, bgcolor: '#f5f5f5' }}>
                  <Typography variant="caption" color="text.secondary">
                    Quantidade de Correções
                  </Typography>
                  <Typography variant="h4">{resumo.quantidade}</Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Paper sx={{ p: 2, bgcolor: '#e3f2fd' }}>
                  <Typography variant="caption" color="text.secondary">
                    Dias Médio de Atraso
                  </Typography>
                  <Typography variant="h4">{resumo.dias_medio_atraso}</Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Paper sx={{ p: 2, bgcolor: '#fff3e0' }}>
                  <Typography variant="caption" color="text.secondary">
                    SELIC Médio
                  </Typography>
                  <Typography variant="h4">{resumo.percentual_medio_selic.toFixed(3)}%</Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Paper sx={{ p: 2, bgcolor: '#e8f5e9' }}>
                  <Typography variant="caption" color="text.secondary">
                    Taxa de Correção
                  </Typography>
                  <Typography variant="h4">
                    {((resumo.total_geral / resumo.total_principal - 1) * 100).toFixed(2)}%
                  </Typography>
                </Paper>
              </Grid>
            </Grid>

            <TableContainer>
              <Table>
                <TableBody>
                  <TableRow>
                    <TableCell><strong>Total Principal</strong></TableCell>
                    <TableCell align="right">
                      <Typography variant="h6">
                        R$ {resumo.total_principal.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                      </Typography>
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell>Juros SELIC Acumulado</TableCell>
                    <TableCell align="right">
                      <Typography variant="h6" color="primary">
                        + R$ {resumo.total_juros.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                      </Typography>
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell>Multa Moratória</TableCell>
                    <TableCell align="right">
                      <Typography variant="h6" color="error">
                        + R$ {resumo.total_multa.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                      </Typography>
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell colSpan={2}><Divider /></TableCell>
                  </TableRow>
                  <TableRow sx={{ bgcolor: '#f5f5f5' }}>
                    <TableCell><strong>TOTAL GERAL ATUALIZADO</strong></TableCell>
                    <TableCell align="right">
                      <Typography variant="h5" color="success.main">
                        R$ {resumo.total_geral.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                      </Typography>
                    </TableCell>
                  </TableRow>
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}

      {/* DETALHES POR CORREÇÃO */}
      {tipoRelatorio === 'detalhes' && detalhes.length > 0 && (
        <Card>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
              <Typography variant="h6">
                Detalhes por Correção - {detalhes.length} registro(s)
              </Typography>
              <Stack direction="row" spacing={1}>
                <Button size="small" startIcon={<PictureAsPdf />} onClick={exportarPDF}>
                  PDF
                </Button>
                <Button size="small" startIcon={<TableChart />} onClick={exportarExcel}>
                  Excel
                </Button>
              </Stack>
            </Stack>

            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>ID</TableCell>
                    <TableCell>Período Ref</TableCell>
                    <TableCell>Vencimento</TableCell>
                    <TableCell align="right">Principal</TableCell>
                    <TableCell align="right">Juros</TableCell>
                    <TableCell align="right">Multa</TableCell>
                    <TableCell align="right">Total</TableCell>
                    <TableCell align="center">SELIC %</TableCell>
                    <TableCell align="center">Dias</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {detalhes.map((item) => (
                    <TableRow key={item.id} hover>
                      <TableCell>{item.id}</TableCell>
                      <TableCell>{item.perRef}</TableCell>
                      <TableCell>
                        {new Date(item.vencimento_original).toLocaleDateString('pt-BR')}
                      </TableCell>
                      <TableCell align="right">
                        R$ {item.vrCR_original.toFixed(2)}
                      </TableCell>
                      <TableCell align="right">
                        R$ {item.valor_juros.toFixed(2)}
                      </TableCell>
                      <TableCell align="right">
                        R$ {item.valor_multa.toFixed(2)}
                      </TableCell>
                      <TableCell align="right">
                        <strong>R$ {item.vrCR_atualizado.toFixed(2)}</strong>
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={`${item.percentual_selic.toFixed(3)}%`}
                          size="small"
                          color="primary"
                        />
                      </TableCell>
                      <TableCell align="center">{item.dias_atraso}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}

      {/* CÁLCULO AUTOMÁTICO 100% */}
      {tipoRelatorio === 'auto100' && auto100Data && (
        <Card>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
              <Typography variant="h6">
                Cálculo Automático 100% - {auto100Data.total_tributos} tributo(s)
              </Typography>
              <Stack direction="row" spacing={1}>
                <Chip
                  label={auto100Data.multa_aplicada ? 'Com Multa' : 'Sem Multa'}
                  color={auto100Data.multa_aplicada ? 'error' : 'success'}
                  size="small"
                />
                <Button size="small" startIcon={<PictureAsPdf />} onClick={exportarPDF}>
                  PDF
                </Button>
                <Button size="small" startIcon={<TableChart />} onClick={exportarExcel}>
                  Excel
                </Button>
              </Stack>
            </Stack>

            <Grid container spacing={2} mb={3}>
              <Grid item xs={12} sm={6} md={3}>
                <Paper sx={{ p: 2, bgcolor: '#f5f5f5' }}>
                  <Typography variant="caption" color="text.secondary">
                    Total Principal
                  </Typography>
                  <Typography variant="h6">
                    R$ {auto100Data.total_principal.toFixed(2)}
                  </Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Paper sx={{ p: 2, bgcolor: '#e3f2fd' }}>
                  <Typography variant="caption" color="text.secondary">
                    Juros SELIC
                  </Typography>
                  <Typography variant="h6">
                    R$ {auto100Data.total_juros.toFixed(2)}
                  </Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Paper sx={{ p: 2, bgcolor: '#ffebee' }}>
                  <Typography variant="caption" color="text.secondary">
                    Multa
                  </Typography>
                  <Typography variant="h6">
                    R$ {auto100Data.total_multa.toFixed(2)}
                  </Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Paper sx={{ p: 2, bgcolor: '#e8f5e9' }}>
                  <Typography variant="caption" color="text.secondary">
                    Total Atualizado
                  </Typography>
                  <Typography variant="h6">
                    R$ {auto100Data.total_atualizado.toFixed(2)}
                  </Typography>
                </Paper>
              </Grid>
            </Grid>

            <Typography variant="subtitle2" gutterBottom>
              Detalhamento por Tributo:
            </Typography>
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>ID Trib</TableCell>
                    <TableCell>Período</TableCell>
                    <TableCell align="right">Principal</TableCell>
                    <TableCell align="right">Juros</TableCell>
                    <TableCell align="right">Multa</TableCell>
                    <TableCell align="right">Total</TableCell>
                    <TableCell align="center">Origem</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {auto100Data.detalhes.map((detalhe) => (
                    <TableRow key={detalhe.id} hover>
                      <TableCell>{detalhe.calc_trib_id}</TableCell>
                      <TableCell>{detalhe.perRef}</TableCell>
                      <TableCell align="right">R$ {detalhe.vrCR_original.toFixed(2)}</TableCell>
                      <TableCell align="right">R$ {detalhe.valor_juros.toFixed(2)}</TableCell>
                      <TableCell align="right">R$ {detalhe.valor_multa.toFixed(2)}</TableCell>
                      <TableCell align="right">
                        <strong>R$ {detalhe.vrCR_atualizado.toFixed(2)}</strong>
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={detalhe.origem_calculo}
                          size="small"
                          color={detalhe.origem_calculo === 'manual' ? 'warning' : 'info'}
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>

            {auto100Data.observacoes && (
              <Alert severity="info" sx={{ mt: 2 }}>
                <strong>Observações:</strong> {auto100Data.observacoes}
              </Alert>
            )}
          </CardContent>
        </Card>
      )}

      {/* Estados vazios */}
      {tipoRelatorio === 'resumo' && !resumo && !loading && (
        <Alert severity="info">
          Digite o ID do processo e clique em "Buscar" para visualizar o resumo consolidado.
        </Alert>
      )}

      {tipoRelatorio === 'detalhes' && detalhes.length === 0 && !loading && (
        <Alert severity="info">
          Digite o ID do processo e clique em "Buscar" para visualizar os detalhes das correções.
        </Alert>
      )}

      {tipoRelatorio === 'auto100' && !auto100Data && !loading && (
        <Alert severity="info">
          Digite o ID do processo e clique em "Buscar" para visualizar o cálculo automático 100%.
        </Alert>
      )}
    </Box>
  );
}
