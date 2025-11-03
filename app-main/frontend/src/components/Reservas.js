import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  CircularProgress,
  Alert
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import axios from 'axios';

const Reservas = ({ apiUrl }) => {
  const [reservas, setReservas] = useState([]);
  const [restaurantes, setRestaurantes] = useState([]);
  const [clientes, setClientes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [open, setOpen] = useState(false);
  const [formData, setFormData] = useState({
    restaurante_id: '',
    cliente_id: '',
    fecha: '',
    hora: '',
    num_personas: 2
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [reservasRes, restaurantesRes, clientesRes] = await Promise.all([
        axios.get(`${apiUrl}/reservas`),
        axios.get(`${apiUrl}/restaurantes`),
        axios.get(`${apiUrl}/clientes`)
      ]);
      setReservas(reservasRes.data);
      setRestaurantes(restaurantesRes.data);
      setClientes(clientesRes.data);
      setError(null);
    } catch (err) {
      setError('Error al cargar datos');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${apiUrl}/reservas`, formData);
      setOpen(false);
      setFormData({
        restaurante_id: '',
        cliente_id: '',
        fecha: '',
        hora: '',
        num_personas: 2
      });
      fetchData();
    } catch (err) {
      setError('Error al crear reserva');
      console.error(err);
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
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">Reservas</Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpen(true)}
        >
          Nueva Reserva
        </Button>
      </Box>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>ID</TableCell>
              <TableCell>Restaurante</TableCell>
              <TableCell>Cliente</TableCell>
              <TableCell>Fecha</TableCell>
              <TableCell>Hora</TableCell>
              <TableCell>Personas</TableCell>
              <TableCell>Estado</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {reservas.map((reserva) => (
              <TableRow key={reserva.id}>
                <TableCell>{reserva.id}</TableCell>
                <TableCell>{reserva.restaurante_id}</TableCell>
                <TableCell>{reserva.cliente_id}</TableCell>
                <TableCell>{reserva.fecha}</TableCell>
                <TableCell>{reserva.hora}</TableCell>
                <TableCell>{reserva.num_personas}</TableCell>
                <TableCell>{reserva.estado}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <form onSubmit={handleSubmit}>
          <DialogTitle>Nueva Reserva</DialogTitle>
          <DialogContent>
            <TextField
              select
              fullWidth
              label="Restaurante"
              margin="normal"
              value={formData.restaurante_id}
              onChange={(e) => setFormData({ ...formData, restaurante_id: e.target.value })}
              required
            >
              {restaurantes.map((r) => (
                <MenuItem key={r.id} value={r.id}>
                  {r.nombre}
                </MenuItem>
              ))}
            </TextField>
            <TextField
              select
              fullWidth
              label="Cliente"
              margin="normal"
              value={formData.cliente_id}
              onChange={(e) => setFormData({ ...formData, cliente_id: e.target.value })}
              required
            >
              {clientes.map((c) => (
                <MenuItem key={c.id} value={c.id}>
                  {c.nombre}
                </MenuItem>
              ))}
            </TextField>
            <TextField
              fullWidth
              label="Fecha"
              type="date"
              margin="normal"
              value={formData.fecha}
              onChange={(e) => setFormData({ ...formData, fecha: e.target.value })}
              InputLabelProps={{ shrink: true }}
              required
            />
            <TextField
              fullWidth
              label="Hora"
              type="time"
              margin="normal"
              value={formData.hora}
              onChange={(e) => setFormData({ ...formData, hora: e.target.value })}
              InputLabelProps={{ shrink: true }}
              required
            />
            <TextField
              fullWidth
              label="Número de Personas"
              type="number"
              margin="normal"
              value={formData.num_personas}
              onChange={(e) => setFormData({ ...formData, num_personas: parseInt(e.target.value) })}
              inputProps={{ min: 1 }}
            />
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpen(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Crear</Button>
          </DialogActions>
        </form>
      </Dialog>
    </Box>
  );
};

export default Reservas;

