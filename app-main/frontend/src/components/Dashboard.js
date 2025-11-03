import React, { useState, useEffect } from 'react';
import { Box, Paper, Typography, Grid, Card, CardContent, CircularProgress, Alert } from '@mui/material';
import axios from 'axios';

const Dashboard = ({ apiUrl }) => {
  const [stats, setStats] = useState({
    restaurantes: 0,
    reservas: 0,
    clientes: 0,
    recomendaciones: []
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      setLoading(true);
      const [restaurantesRes, reservasRes, clientesRes] = await Promise.all([
        axios.get(`${apiUrl}/restaurantes`),
        axios.get(`${apiUrl}/reservas`),
        axios.get(`${apiUrl}/clientes`)
      ]);

      setStats({
        restaurantes: restaurantesRes.data.length,
        reservas: reservasRes.data.length,
        clientes: clientesRes.data.length,
        recomendaciones: []
      });
      setError(null);
    } catch (err) {
      setError('Error al cargar estadísticas');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" p={4}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>
      
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Grid container spacing={3}>
        <Grid item xs={12} sm={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Restaurantes
              </Typography>
              <Typography variant="h3">
                {stats.restaurantes}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Reservas
              </Typography>
              <Typography variant="h3">
                {stats.reservas}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Clientes
              </Typography>
              <Typography variant="h3">
                {stats.clientes}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Paper sx={{ mt: 4, p: 3 }}>
        <Typography variant="h6" gutterBottom>
          Sistema de Alta Disponibilidad
        </Typography>
        <Typography variant="body2" color="textSecondary">
          Este sistema está diseñado para mantener la operación incluso cuando la base de datos falla.
          Utiliza caché Redis y colas de mensajes (RabbitMQ) para garantizar la disponibilidad.
        </Typography>
      </Paper>
    </Box>
  );
};

export default Dashboard;

