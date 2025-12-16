import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ThemeProvider, Box, Typography } from '@mui/material';
import { AuthProvider, useAuth } from './context/AuthContext';
import { useState } from 'react';
import LoginPage from './pages/LoginPage';
import OrdersPage from './pages/OrdersPage';
import BusinessesPage from './pages/BusinessesPage';
import BusinessPage from './pages/BusinessPage';
import theme from './theme'; // Import custom theme
import DashboardLayout from './layouts/DashboardLayout';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

const Dashboard = () => {
  const { employee } = useAuth();
  const [selectedView, setSelectedView] = useState<string>('orders'); // Default to orders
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
        // If we want a "Home" view, we can add it, or default to orders.
        // For now, let's just default to orders if nothing else matches, 
        // but 'orders' is the initial state anyway.
        return null;
    }
  };

  return (
    <DashboardLayout selectedView={selectedView} onSelectView={handleSelectView}>
      {renderContent()}
    </DashboardLayout>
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
