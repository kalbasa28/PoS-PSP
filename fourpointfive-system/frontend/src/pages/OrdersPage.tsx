import { useState, useEffect, useRef } from 'react';
import { Box } from '@mui/material';
import { getOrderReservationManagementSystemAPI } from '../api/generated';
import type { Order, OrderItem as OrderItemType } from '../api/generated';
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
  const sidebarRef = useRef<HTMLDivElement>(null);
  const orderWindowRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadOrders();
  }, []);

  const loadOrders = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await api.listOrders({ status: 'Unpaid' });
      setOrders(response.data.items || []);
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
        display: 'grid',
        gridTemplateColumns: '320px 1fr',
        gap: '24px',
        padding: '24px',
        minHeight: 'calc(100vh - 64px)',
        bgcolor: '#f0f0f0',
      }}
    >
      {error && (
        <Box
          sx={{
            gridColumn: '1 / -1',
            bgcolor: '#ffebee',
            color: '#c62828',
            padding: '16px',
            borderRadius: '4px',
            marginBottom: '16px',
          }}
        >
          {error}
        </Box>
      )}
      <div ref={sidebarRef} style={{ height: '100%' }}>
        <CurrentOrdersSidebar
          orders={orders}
          selectedOrder={selectedOrder}
          onSelectOrder={handleSelectOrder}
          loading={loading}
        />
      </div>
      <div ref={orderWindowRef} style={{ height: '100%' }}>
        <OrderWindow
          selectedOrder={selectedOrder}
          onOrderCreated={handleOrderCreated}
          onOrderUpdated={handleOrderUpdated}
          onClearSelection={() => setSelectedOrder(null)}
        />
      </div>
    </Box>
  );
};

export default OrdersPage;
