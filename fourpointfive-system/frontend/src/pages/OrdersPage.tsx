import { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Grid,
  Paper,
  Alert,
  Fade,
  useTheme,
  useMediaQuery
} from '@mui/material';
import { getOrderReservationManagementSystemAPI } from '../api/generated';
import type { Order } from '../api/generated';
import CurrentOrdersSidebar from '../components/orders/CurrentOrdersSidebar';
import OrderWindow from '../components/orders/OrderWindow';

interface OrdersPageProps {
  selectedOrder: Order | null;
  setSelectedOrder: (order: Order | null) => void;
}

const OrdersPage = ({ selectedOrder, setSelectedOrder }: OrdersPageProps) => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const api = getOrderReservationManagementSystemAPI();
  const theme = useTheme();
  // Check if screen is small (mobile/tablet) to adjust layout
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));

  useEffect(() => {
    loadOrders();
  }, []);

  const loadOrders = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await api.listOrders({ status: 'Unpaid' });
      setOrders((response.data.items || []).filter(o => o.status === 'Unpaid'));
    } catch (error: any) {
      console.error('Failed to load orders:', error);
      setError(error?.message || 'Failed to load orders. Please ensure the backend server is running.');
      setOrders([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectOrder = (order: Order) => {
    setSelectedOrder(order);
  };

  const handleOrderCreated = async () => {
    setSelectedOrder(null);
    await loadOrders();
  };

  const handleOrderUpdated = async () => {
    await loadOrders();
    if (selectedOrder) {
      try {
        const response = await api.getOrder(selectedOrder.id);
        setSelectedOrder(response.data);
      } catch (error) {
        console.error('Failed to refresh order:', error);
      }
    }
  };

  return (
    <Box
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      <Container maxWidth={false} sx={{ height: '100%', px: { xs: 0, md: 0 } }}>
        {/* Error Alert */}
        {error && (
          <Fade in={!!error}>
            <Alert
              severity="error"
              sx={{ mb: 3 }}
              onClose={() => setError(null)}
            >
              {error}
            </Alert>
          </Fade>
        )}

        <Grid container spacing={3} sx={{ height: isMobile ? 'auto' : '100%' }}>
          {/* Sidebar Section */}
          <Grid size={{ xs: 12, md: 4, lg: 3 }} sx={{ height: isMobile ? 'auto' : '100%' }}>
            <Paper
              elevation={2}
              sx={{
                height: isMobile ? '50vh' : '100%',
                overflow: 'hidden',
                display: 'flex',
                flexDirection: 'column',
                bgcolor: 'background.paper',
              }}
            >
              {/* Pass specific style to sidebar to ensure it handles internal scrolling */}
              <Box sx={{ flexGrow: 1, overflowY: 'auto' }}>
                <CurrentOrdersSidebar
                  orders={orders}
                  selectedOrder={selectedOrder}
                  onSelectOrder={handleSelectOrder}
                  loading={loading}
                  onRefresh={loadOrders}
                />
              </Box>
            </Paper>
          </Grid>

          {/* Main Content / Order Window Section */}
          <Grid size={{ xs: 12, md: 8, lg: 9 }} sx={{ height: isMobile ? 'auto' : '100%' }}>
            <Paper
              elevation={2}
              sx={{
                height: isMobile ? '70vh' : '100%',
                overflow: 'hidden',
                display: 'flex',
                flexDirection: 'column',
                position: 'relative',
                bgcolor: 'background.paper',
              }}
            >
              <Box sx={{ flexGrow: 1, overflowY: 'auto', p: 0 }}>
                <OrderWindow
                  selectedOrder={selectedOrder}
                  onOrderCreated={handleOrderCreated}
                  onOrderUpdated={handleOrderUpdated}
                  onClearSelection={() => setSelectedOrder(null)}
                />
              </Box>
            </Paper>
          </Grid>
        </Grid>
      </Container>
    </Box>
  );
};

export default OrdersPage;