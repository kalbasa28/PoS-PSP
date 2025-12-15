import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ThemeProvider, createTheme, CssBaseline, Box, AppBar, Toolbar, Typography, Button } from '@mui/material';
import { AuthProvider, useAuth } from './context/AuthContext';
import { useState } from 'react';
import LoginPage from './pages/LoginPage';
import OrdersPage from './pages/OrdersPage';
import BusinessesPage from './pages/BusinessesPage';
import BusinessPage from './pages/BusinessPage';

import NavigationSidebar from './components/NavigationSidebar';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
  typography: {
    fontFamily: 'system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif',
  },
});

const Dashboard = () => {
  const { employee, logout } = useAuth();
  const [selectedView, setSelectedView] = useState<string>('');
  const [selectedOrder, setSelectedOrder] = useState<any>(null);

  const handleSelectView = (view: string) => {
    setSelectedView(view);
    if (view === 'orders') {
      setSelectedOrder(null);
    }
  };

  const renderContent = () => {
    switch (selectedView) {
      case 'orders':
        return <OrdersPage selectedOrder={selectedOrder} setSelectedOrder={setSelectedOrder} />;
      case 'reservations':
        return (
          <Box sx={{ p: 4, textAlign: 'center' }}>
            <Typography variant="h5">Reservations View</Typography>
            <Typography variant="body1" sx={{ mt: 2 }}>Coming soon...</Typography>
          </Box>
        );
      case 'employees':
        return (
          <Box sx={{ p: 4, textAlign: 'center' }}>
            <Typography variant="h5">Employees View</Typography>
            <Typography variant="body1" sx={{ mt: 2 }}>Coming soon...</Typography>
          </Box>
        );
      case 'business':
        return employee?.role === 'superadmin'
          ? <BusinessesPage />
          : <BusinessPage />;
      default:
        return (
          <Box 
            sx={{ 
              p: 4, 
              textAlign: 'center',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              minHeight: 'calc(100vh - 64px)',
            }}
          >
            <Typography variant="h4">Welcome to the POS System</Typography>
            <Typography variant="body1" sx={{ mt: 2 }}>
              Select a section from the navigation menu to get started
            </Typography>
          </Box>
        );
    }
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', height: '100vh', width: '100vw' }}>
      <AppBar 
        position="static" 
        sx={{ 
          bgcolor: '#1976d2',
          boxShadow: '0 2px 8px rgba(0, 0, 0, 0.3)',
          border: '2px solid #000000',
          borderBottom: '3px solid #000000',
        }}
      >
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1, fontWeight: 600 }}>
            POS Management System
          </Typography>
          <Typography variant="body1" sx={{ mr: 2, opacity: 0.9 }}>
            {employee?.firstName} {employee?.lastName}
          </Typography>
          <Button 
            color="inherit" 
            onClick={logout}
            sx={{
              border: '1px solid rgba(255, 255, 255, 0.3)',
              borderRadius: '6px',
              px: 2,
              '&:hover': {
                bgcolor: 'rgba(255, 255, 255, 0.1)',
                borderColor: 'rgba(255, 255, 255, 0.5)',
              },
            }}
          >
            Logout
          </Button>
        </Toolbar>
      </AppBar>
      <Box sx={{ display: 'flex', flexGrow: 1, overflow: 'auto', bgcolor: '#f0f0f0' }}>
        <NavigationSidebar selectedView={selectedView} onSelectView={handleSelectView} />
        <Box sx={{ flexGrow: 1, overflow: 'auto' }}>
          {renderContent()}
        </Box>
      </Box>
    </Box>
  );
};

const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated, loading } = useAuth();
  
  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="100vh">
        <Typography>Loading...</Typography>
      </Box>
    );
  }
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  return <>{children}</>;
};

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route
                path="/"
                element={
                  <ProtectedRoute>
                    <Dashboard />
                  </ProtectedRoute>
                }
              />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}

export default App;
