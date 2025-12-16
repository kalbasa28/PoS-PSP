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
import { Box, Typography, Button, CircularProgress, Card, CardContent, CardActions, Chip, Stack, Divider } from '@mui/material';
import type { Order } from '../../api/generated';
import OrderHistoryDialog from './OrderHistoryDialog';
import PaymentDialog from './PaymentDialog';
import EditIcon from '@mui/icons-material/Edit';
import PaymentsIcon from '@mui/icons-material/Payments';
import HistoryIcon from '@mui/icons-material/History';
import ReceiptLongIcon from '@mui/icons-material/ReceiptLong';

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
    <Box sx={{
      height: '100%',
      display: 'flex',
      flexDirection: 'column',
      bgcolor: 'background.default',
      borderRight: '1px solid',
      borderColor: 'divider'
    }}>
      {/* Header */}
      <Box sx={{ p: 2, bgcolor: 'background.paper', borderBottom: '1px solid', borderColor: 'divider', display: 'flex', alignItems: 'center', gap: 1 }}>
        <ReceiptLongIcon color="primary" />
        <Typography variant="h6" fontWeight={600}>
          Open Orders
        </Typography>
        <Chip label={orders.length} size="small" color="primary" sx={{ ml: 'auto', fontWeight: 'bold' }} />
      </Box>

      {/* Orders List */}
      <Box sx={{ flex: 1, overflowY: 'auto', p: 2 }}>
        {loading ? (
          <Box display="flex" justifyContent="center" py={4}>
            <CircularProgress size={24} />
          </Box>
        ) : (
          <Stack spacing={2}>
            {orders.length === 0 && (
              <Box sx={{ textAlign: 'center', mt: 4, color: 'text.secondary' }}>
                <Typography variant="body2">No open orders.</Typography>
              </Box>
            )}
            {orders.map((order) => {
              const itemCount = order.orderItems?.reduce((sum, item) => sum + (item.quantity || 0), 0) || 0;
              const total = calculateOrderTotal(order);
              const isSelected = selectedOrder?.id === order.id;

              return (
                <Card
                  key={order.id}
                  variant="outlined"
                  sx={{
                    borderColor: isSelected ? 'primary.main' : 'divider',
                    bgcolor: isSelected ? 'action.selected' : 'background.paper',
                    transition: 'all 0.2s',
                    '&:hover': {
                      borderColor: 'primary.main',
                      boxShadow: 1
                    }
                  }}
                >
                  <CardContent sx={{ pb: 1, '&:last-child': { pb: 1 } }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Chip
                        label={order.table ? `Table ${order.table}` : 'No Table'}
                        size="small"
                        color={order.table ? "secondary" : "default"}
                        variant={order.table ? "filled" : "outlined"}
                      />
                      <Typography variant="h6" color="primary.main" fontWeight={700}>
                        ${total}
                      </Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary">
                      Order #{order.id.slice(0, 6)} • {itemCount} Items
                    </Typography>
                  </CardContent>
                  <Divider />
                  <CardActions sx={{ justifyContent: 'space-between', px: 2, py: 1, bgcolor: isSelected ? 'rgba(25, 118, 210, 0.04)' : 'transparent' }}>
                    <Button
                      startIcon={<EditIcon />}
                      size="small"
                      onClick={() => onSelectOrder(order)}
                    >
                      Modify
                    </Button>
                    <Button
                      startIcon={<PaymentsIcon />}
                      size="small"
                      color="success"
                      onClick={(e) => {
                        e.stopPropagation();
                        setPaymentOrder(order);
                        setPaymentOpen(true);
                      }}
                    >
                      Pay
                    </Button>
                  </CardActions>
                </Card>
              );
            })}
          </Stack>
        )}
      </Box>

      {/* Footer Actions */}
      <Box sx={{ p: 2, bgcolor: 'background.paper', borderTop: '1px solid', borderColor: 'divider' }}>
        <Button
          fullWidth
          variant="outlined"
          startIcon={<HistoryIcon />}
          onClick={() => setHistoryOpen(true)}
        >
          View Order History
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

