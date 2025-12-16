// Helper to calculate total with tax (same as OrderWindow)
function calculateOrderTotal(order: Order): string {
  const items = order.orderItems || [];
  // Use lineTotal if present, else fallback to quantity * unitPrice
  const subtotal = items.reduce((sum, item) => {
    if (typeof item.lineTotal === 'number') {
      return sum + item.lineTotal;
    }
    return sum + (item.quantity || 0) * (item.unitPrice || 0);
  }, 0);
  // If you have order-level discount, apply here (not shown in this snippet)
  // For now, just apply 15% tax as in OrderWindow
  const tax = subtotal * 0.15;
  const total = subtotal + tax;
  return total.toFixed(2);
}
import { useState } from 'react';
import { Box, Typography, Button, CircularProgress } from '@mui/material';
import type { Order } from '../../api/generated';
import OrderHistoryDialog from './OrderHistoryDialog';
import PaymentDialog from './PaymentDialog';
interface CurrentOrdersSidebarProps {
  orders: Order[];
  selectedOrder: Order | null;
  onSelectOrder: (order: Order) => void;
  loading: boolean;
}

const CurrentOrdersSidebar = ({
  orders,
  selectedOrder,
  onSelectOrder,
  loading,
}: CurrentOrdersSidebarProps) => {
  const [historyOpen, setHistoryOpen] = useState(false);
  const [paymentOpen, setPaymentOpen] = useState(false);
  const [paymentOrder, setPaymentOrder] = useState<Order | null>(null);
  return (
    <Box
      sx={{
        bgcolor: '#d9d9d9',
        border: '1px solid #aaa',
        borderRadius: '6px',
        padding: '16px',
        display: 'flex',
        flexDirection: 'column',
        minHeight: '740px',
        maxHeight: '740px',
        height: 'auto',
      }}
    >
      <Typography
        sx={{
          fontSize: '18px',
          margin: '4px 0 16px',
          fontWeight: 600,
          color: '#222',
        }}
      >
        Current Orders
      </Typography>

      <Box sx={{ flex: 1, minHeight: 0, overflowY: 'auto', mb: 2, maxHeight: '500px' }}>
        {loading ? (
          <Box display="flex" justifyContent="center" py={4}>
            <CircularProgress size={24} />
          </Box>
        ) : (
          <>
            {orders.map((order) => {
              const itemCount = order.orderItems?.reduce((sum, item) => sum + (item.quantity || 0), 0) || 0;
              const total = calculateOrderTotal(order);
              const tableInfo = order.table ? `Table ${order.table}` : 'No table';
              const isSelected = selectedOrder?.id === order.id;

              return (
                <Box
                  key={order.id}
                  sx={{
                    bgcolor: isSelected ? '#a0a0a0' : '#bfbfbf',
                    border: '1px solid #aaa',
                    borderRadius: '6px',
                    padding: '12px',
                    marginBottom: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '8px',
                  }}
                >
                  <Typography sx={{ fontSize: '14px', color: '#222' }}>
                    {tableInfo} — {itemCount} Items — {total}
                  </Typography>
                  <Button
                    onClick={() => onSelectOrder(order)}
                    sx={{
                      padding: '6px 10px',
                      fontSize: '13px',
                      border: '1px solid #aaa',
                      background: '#b0b0b0',
                      color: '#111',
                      borderRadius: '6px',
                      textTransform: 'none',
                      '&:hover': {
                        background: '#a0a0a0',
                      },
                    }}
                  >
                    Modify Order
                  </Button>
                  <Button
                    onClick={() => {
                      setPaymentOrder(order);
                      setPaymentOpen(true);
                    }}
                    sx={{
                      padding: '6px 10px',
                      fontSize: '13px',
                      border: '1px solid #aaa',
                      background: '#b0b0b0',
                      color: '#111',
                      borderRadius: '6px',
                      textTransform: 'none',
                      '&:hover': {
                        background: '#a0a0a0',
                      },
                    }}
                  >
                    Payment
                  </Button>
                </Box>
              );
            })}
          </>
        )}
      </Box>

      <Box
        sx={{
          display: 'flex',
          justifyContent: 'center',
          paddingTop: '12px',
        }}
      >
        <Button
          onClick={() => setHistoryOpen(true)}
          sx={{
            border: '1px solid #aaa',
            background: '#8a8a8a',
            color: '#fff',
            padding: '10px 16px',
            fontSize: '14px',
            borderRadius: '6px',
            textTransform: 'none',
            '&:hover': {
              background: '#7a7a7a',
            },
          }}
        >
          Order history
        </Button>
      </Box>

      <OrderHistoryDialog 
        open={historyOpen} 
        onClose={() => setHistoryOpen(false)}
        onSelectOrder={(order) => {
          setHistoryOpen(false);
          if (onSelectOrder) onSelectOrder(order);
        }}
      />
      <PaymentDialog
        open={paymentOpen}
        order={paymentOrder}
        onClose={() => setPaymentOpen(false)}
      />
    </Box>
  );
};

export default CurrentOrdersSidebar;
