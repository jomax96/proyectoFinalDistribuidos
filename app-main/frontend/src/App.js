import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import {
  AppBar,
  Toolbar,
  Typography,
  Container,
  Button,
  Box,
  Tabs,
  Tab,
  CssBaseline,
  ThemeProvider,
  createTheme
} from '@mui/material';
import Restaurantes from './components/Restaurantes';
import Reservas from './components/Reservas';
import Clientes from './components/Clientes';
import Dashboard from './components/Dashboard';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
});

function App() {
  const [value, setValue] = useState(0);
  const apiUrl = process.env.REACT_APP_API_URL || 'http://localhost/api';

  const handleChange = (event, newValue) => {
    setValue(newValue);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Box sx={{ flexGrow: 1 }}>
          <AppBar position="static">
            <Toolbar>
              <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
                Sistema de Reservas de Restaurante
              </Typography>
            </Toolbar>
          </AppBar>
          
          <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
            <Tabs value={value} onChange={handleChange} aria-label="navigation tabs">
              <Tab label="Dashboard" component={Link} to="/" />
              <Tab label="Restaurantes" component={Link} to="/restaurantes" />
              <Tab label="Reservas" component={Link} to="/reservas" />
              <Tab label="Clientes" component={Link} to="/clientes" />
            </Tabs>
          </Box>

          <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
            <Routes>
              <Route path="/" element={<Dashboard apiUrl={apiUrl} />} />
              <Route path="/restaurantes" element={<Restaurantes apiUrl={apiUrl} />} />
              <Route path="/reservas" element={<Reservas apiUrl={apiUrl} />} />
              <Route path="/clientes" element={<Clientes apiUrl={apiUrl} />} />
            </Routes>
          </Container>
        </Box>
      </Router>
    </ThemeProvider>
  );
}

export default App;

