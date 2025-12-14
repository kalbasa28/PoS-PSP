function calculateOrderSubtotal(order: Order): string {
  const items = order.orderItems || [];
  const subtotal = items.reduce((sum, item) => {
    if (typeof item.lineTotal === 'number') {
      return sum + item.lineTotal;
    }
    return sum + (item.quantity || 0) * (item.unitPrice || 0);
  }, 0);
  return subtotal.toFixed(2);
}
import { useState, useEffect } from 'react';
function calculateOrderTotal(order: Order): string {
  const items = order.orderItems || [];
  const subtotal = items.reduce((sum, item) => {
    if (typeof item.lineTotal === 'number') {
      return sum + item.lineTotal;
    }
    return sum + (item.quantity || 0) * (item.unitPrice || 0);
  }, 0);
  const tax = subtotal * 0.15;
  const total = subtotal + tax;
  return total.toFixed(2);
}
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  CircularProgress,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Chip,
} from '@mui/material';
import { getOrderReservationManagementSystemAPI } from '../../api/generated';
import type { Order, OrderStatus } from '../../api/generated';

interface OrderHistoryDialogProps {
  open: boolean;
  onClose: () => void;
  onSelectOrder?: (order: Order) => void;
}

const OrderHistoryDialog = ({ open, onClose, onSelectOrder }: OrderHistoryDialogProps) => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState<OrderStatus | 'All'>('All');
  const [tableFilter, setTableFilter] = useState<string>('');
  const api = getOrderReservationManagementSystemAPI();

  useEffect(() => {
    if (open) {
      loadHistory();
    }
  }, [open, statusFilter]);

  const loadHistory = async () => {
    try {
      setLoading(true);
      const params: any = {
        sortBy: 'createdAt',
        sortOrder: 'desc',
        limit: 50,
      };

      if (statusFilter !== 'All') {
        params.status = statusFilter;
      }

      if (tableFilter) {
        params.table = parseInt(tableFilter);
      }

      const response = await api.listOrders(params);
      setOrders(response.data.items || []);
    } catch (error) {
      console.error('Failed to load order history:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: OrderStatus) => {
    switch (status) {
      case 'Paid':
        return 'success';
      case 'Unpaid':
        return 'warning';
      case 'Cancelled':
        return 'error';
      case 'Refunded':
        return 'info';
      case 'AwaitingRefund':
        return 'default';
      default:
        return 'default';
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>Order History</DialogTitle>
      <DialogContent>
        <Box sx={{ display: 'flex', gap: 2, mb: 3, pt: 1 }}>
          <FormControl sx={{ minWidth: 150 }}>
            <InputLabel>Status</InputLabel>
            <Select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as OrderStatus | 'All')}
              label="Status"
            >
              <MenuItem value="All">All</MenuItem>
              <MenuItem value="Unpaid">Unpaid</MenuItem>
              <MenuItem value="Paid">Paid</MenuItem>
              <MenuItem value="Cancelled">Cancelled</MenuItem>
              <MenuItem value="Refunded">Refunded</MenuItem>
              <MenuItem value="AwaitingRefund">Awaiting Refund</MenuItem>
            </Select>
          </FormControl>
          <TextField
            label="Table Number"
            type="number"
            value={tableFilter}
            onChange={(e) => setTableFilter(e.target.value)}
            sx={{ width: 150 }}
          />
          <Button variant="outlined" onClick={loadHistory}>
            Search
          </Button>
        </Box>

        {loading ? (
          <Box display="flex" justifyContent="center" py={4}>
            <CircularProgress />
          </Box>
        ) : (
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, maxHeight: '500px', overflow: 'auto' }}>
            {orders.length === 0 ? (
              <Typography color="text.secondary" align="center" py={4}>
                No orders found
              </Typography>
            ) : (
              orders.map((order) => (
                <Box
                  key={order.id}
                  sx={{
                    border: '1px solid #ddd',
                    borderRadius: '8px',
                    p: 2,
                    bgcolor: '#fafafa',
                    cursor: onSelectOrder ? 'pointer' : 'default',
                    '&:hover': onSelectOrder ? { background: '#f0f0f0' } : undefined,
                  }}
                  onClick={onSelectOrder ? () => onSelectOrder(order) : undefined}
                >
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="subtitle2">
                      Order #{order.id.slice(0, 8)}
                      {order.table && ` - Table ${order.table}`}
                    </Typography>
                    <Chip label={order.status} color={getStatusColor(order.status)} size="small" />
                  </Box>
                  <Typography variant="body2" color="text.secondary">
                    Created: {formatDate(order.createdAt)}
                  </Typography>
                  {order.closedAt && (
                    <Typography variant="body2" color="text.secondary">
                      Closed: {formatDate(order.closedAt)}
                    </Typography>
                  )}
                  <Typography variant="body2" sx={{ mt: 1 }}>
                    Items: {
                      order.orderItems?.reduce((sum, item) => sum + (item.quantity || 0), 0) || 0
                    } | Total: €{calculateOrderTotal(order)}
                  </Typography>
                  {order.orderItems && order.orderItems.length > 0 && (
                    <Box sx={{ mt: 1, pl: 2 }}>
                      {order.orderItems.map((item, idx) => {
                        let price = 0;
                        if (typeof item.lineTotal === 'number' && !isNaN(item.lineTotal)) {
                          price = item.lineTotal;
                        } else {
                          const unitPrice = Number(item.unitPrice);
                          const quantity = Number(item.quantity);
                          if (Number.isFinite(unitPrice) && Number.isFinite(quantity)) {
                            price = unitPrice * quantity;
                          }
                        }
                        return (
                          <Typography key={idx} variant="caption" display="block" color="text.secondary">
                            • {item.productName} {Number.isFinite(Number(item.unitPrice)) ? Number(item.unitPrice).toFixed(2) : '?'} x{item.quantity} - €{price.toFixed(2)}
                          </Typography>
                        );
                      })}
                      <Typography variant="caption" display="block" color="text.secondary" sx={{ fontWeight: 600, mt: 1 }}>
                        Subtotal: €{calculateOrderSubtotal(order)}
                      </Typography>
                    </Box>
                  )}
                </Box>
              ))
            )}
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
};

export default OrderHistoryDialog;
