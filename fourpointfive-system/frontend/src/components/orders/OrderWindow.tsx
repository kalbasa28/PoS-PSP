import { useState, useEffect } from 'react';
import { Box, Typography, TextField, Button, InputAdornment, CircularProgress, Snackbar, Alert } from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import { getOrderReservationManagementSystemAPI } from '../../api/generated';
import type { Order, OrderItem as OrderItemType } from '../../api/generated';
import ItemsTable from './ItemsTable';
import OrderSummary from './OrderSummary';
import EditItemDialog from './EditItemDialog';

interface OrderWindowProps {
  selectedOrder: Order | null;
  onOrderCreated: () => void;
  onOrderUpdated: () => void;
  onClearSelection: () => void;
}

interface LocalOrderItem {
  id?: string;
  productName: string;
  quantity: number;
  unitPrice: number;
  discount: number; // percentage 0-100
}
const OrderWindow = ({
  selectedOrder,
  onOrderCreated,
  onOrderUpdated,
  onClearSelection,
}: OrderWindowProps) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [items, setItems] = useState<LocalOrderItem[]>([]);
  const [tableNumber, setTableNumber] = useState<number | null>(null);
  const [orderDiscount, setOrderDiscount] = useState<number>(0);
  const [loading, setLoading] = useState(false);
  const [editingItemIndex, setEditingItemIndex] = useState<number | null>(null);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' as 'success' | 'error' });
  const api = getOrderReservationManagementSystemAPI();

  useEffect(() => {
    if (selectedOrder) {
      // Load existing order data
      const orderItems = selectedOrder.orderItems || [];
      setItems(
        orderItems.map((item) => ({
          id: item.id,
          productName: item.productName,
          quantity: item.quantity,
          unitPrice: item.unitPrice,
          discount: 0, // TODO: calculate from item.discount if present
        }))
      );
      setTableNumber(selectedOrder.table || null);
      setOrderDiscount(0); // TODO: calculate from selectedOrder.discount
    } else {
      // Reset for new order
      setItems([]);
      setTableNumber(null);
      setOrderDiscount(0);
    }
  }, [selectedOrder]);

  const handleAddItem = () => {
    if (!searchQuery.trim()) return;

    const newItem: LocalOrderItem = {
      productName: searchQuery,
      quantity: 1,
      unitPrice: 10.0, // Default price, should be fetched from inventory
      discount: 0,
    };

    setItems([...items, newItem]);
    setSearchQuery('');
  };

  const handleEditItem = (index: number) => {
    setEditingItemIndex(index);
  };

  const handleSaveItemEdit = async (updates: Partial<LocalOrderItem>) => {
    if (editingItemIndex === null) return;

    const item = items[editingItemIndex];
    const newItems = [...items];
    newItems[editingItemIndex] = { ...item, ...updates };
    setItems(newItems);

    // If editing an existing order's item, update on server
    if (selectedOrder && item.id) {
      try {
        await api.updateOrderItem(selectedOrder.id, item.id, {
          quantity: updates.quantity,
          discountCode: undefined, // TODO: handle discount codes
        });
        setSnackbar({ open: true, message: 'Item updated successfully', severity: 'success' });
        onOrderUpdated();
      } catch (error) {
        console.error('Failed to update item:', error);
        setSnackbar({ open: true, message: 'Failed to update item', severity: 'error' });
      }
    }

    setEditingItemIndex(null);
  };

  const handleDeleteItem = async (index: number) => {
    const item = items[index];
    
    // If deleting from an existing order, remove from server
    if (selectedOrder && item.id) {
      try {
        await api.removeOrderItem(selectedOrder.id, item.id);
        setSnackbar({ open: true, message: 'Item removed successfully', severity: 'success' });
        onOrderUpdated();
      } catch (error) {
        console.error('Failed to remove item:', error);
        setSnackbar({ open: true, message: 'Failed to remove item', severity: 'error' });
        return;
      }
    }

    setItems(items.filter((_, i) => i !== index));
  };

  const calculateSubtotal = () => {
    return items.reduce((sum, item) => {
      const itemTotal = item.quantity * item.unitPrice;
      const discountAmount = itemTotal * (item.discount / 100);
      return sum + (itemTotal - discountAmount);
    }, 0);
  };

  const calculateDiscount = () => {
    const subtotal = calculateSubtotal();
    return subtotal * (orderDiscount / 100);
  };

  const calculateTax = () => {
    const afterDiscount = calculateSubtotal() - calculateDiscount();
    return afterDiscount * 0.15; // Assuming 15% tax, should be fetched from backend
  };

  const calculateTotal = () => {
    return calculateSubtotal() - calculateDiscount() + calculateTax();
  };

  const handleCreateOrder = async () => {
    if (selectedOrder) {
      // Update existing order
      await handleUpdateExistingOrder();
    } else {
      // Create new order
      await handleCreateNewOrder();
    }
  };

  const handleCreateNewOrder = async () => {
    try {
      setLoading(true);
      
      // First, create the order
      const employee = JSON.parse(localStorage.getItem('current_employee') || '{}');
      const createResponse = await api.createOrder({
        business_id: employee.business_id,
        table: tableNumber || undefined,
      });

      const orderId = createResponse.data.id;

      // Then add items to the order
      for (const item of items) {
        await api.addOrderItem(orderId, {
          productName: item.productName,
          unitPrice: item.unitPrice,
          quantity: item.quantity,
          discountCode: undefined, // TODO: handle item discounts
        });
      }

      // Update order with table if needed
      if (tableNumber) {
        await api.updateOrder(orderId, {
          table: tableNumber,
        });
      }

      setSnackbar({ open: true, message: 'Order created successfully', severity: 'success' });
      onOrderCreated();
      setItems([]);
      setTableNumber(null);
      setOrderDiscount(0);
    } catch (error) {
      console.error('Failed to create order:', error);
      setSnackbar({ open: true, message: 'Failed to create order', severity: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateExistingOrder = async () => {
    if (!selectedOrder) return;

    try {
      setLoading(true);

      // Add new items (ones without ID)
      const newItems = items.filter(item => !item.id);
      for (const item of newItems) {
        await api.addOrderItem(selectedOrder.id, {
          productName: item.productName,
          unitPrice: item.unitPrice,
          quantity: item.quantity,
        });
      }

      // Update table number if changed
      if (tableNumber !== selectedOrder.table) {
        await api.updateOrder(selectedOrder.id, {
          table: tableNumber || undefined,
        });
      }

      setSnackbar({ open: true, message: 'Order updated successfully', severity: 'success' });
      onOrderUpdated();
      onClearSelection();
    } catch (error) {
      console.error('Failed to update order:', error);
      setSnackbar({ open: true, message: 'Failed to update order', severity: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleCancelOrder = async () => {
    if (!selectedOrder) {
      handleCancel();
      return;
    }

    if (window.confirm('Are you sure you want to cancel this order?')) {
      try {
        setLoading(true);
        await api.cancelOrder(selectedOrder.id);
        setSnackbar({ open: true, message: 'Order cancelled successfully', severity: 'success' });
        onOrderCreated(); // Reload orders
        onClearSelection();
      } catch (error) {
        console.error('Failed to cancel order:', error);
        setSnackbar({ open: true, message: 'Failed to cancel order', severity: 'error' });
      } finally {
        setLoading(false);
      }
    }
  };

  const handleCancel = () => {
    setItems([]);
    setTableNumber(null);
    setOrderDiscount(0);
    onClearSelection();
  };

  return (
    <Box
      sx={{
        bgcolor: '#d9d9d9',
        border: '1px solid #aaa',
        borderRadius: '6px',
        padding: '16px',
        minHeight: '740px',
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      <Typography
        sx={{
          textAlign: 'left',
          fontSize: '18px',
          margin: '4px 0 16px',
          fontWeight: 600,
          color: '#222',
        }}
      >
        Order window
      </Typography>

      {/* Top controls: search + buttons */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: '1fr auto',
          gap: '16px',
          alignItems: 'center',
          bgcolor: '#c7c7c7',
          border: '1px solid #aaa',
          borderRadius: '6px',
          padding: '12px',
        }}
      >
        <TextField
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Item name"
          size="small"
          sx={{
            bgcolor: '#f0f0f0',
            borderRadius: '18px',
            '& .MuiOutlinedInput-root': {
              borderRadius: '18px',
              '& fieldset': {
                borderColor: '#aaa',
              },
            },
          }}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <SearchIcon sx={{ color: '#666' }} />
              </InputAdornment>
            ),
          }}
        />
        <Box sx={{ display: 'flex', gap: '12px' }}>
          <Button
            sx={{
              border: '1px solid #aaa',
              background: '#b0b0b0',
              color: '#111',
              padding: '10px 16px',
              fontSize: '14px',
              borderRadius: '6px',
              textTransform: 'none',
              '&:hover': {
                background: '#a0a0a0',
              },
            }}
          >
            Amount
          </Button>
          <Button
            sx={{
              border: '1px solid #aaa',
              background: '#b0b0b0',
              color: '#111',
              padding: '10px 16px',
              fontSize: '14px',
              borderRadius: '6px',
              textTransform: 'none',
              '&:hover': {
                background: '#a0a0a0',
              },
            }}
          >
            Discount
          </Button>
        </Box>
      </Box>

      {/* Add item button */}
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'center',
          padding: '16px 0',
        }}
      >
        <Button
          onClick={handleAddItem}
          disabled={!searchQuery.trim()}
          sx={{
            border: '1px solid #c4c4c4',
            background: searchQuery.trim() ? '#9e9e9e' : '#cfcfcf',
            color: searchQuery.trim() ? '#111' : '#777',
            padding: '10px 16px',
            fontSize: '14px',
            borderRadius: '6px',
            textTransform: 'none',
            cursor: searchQuery.trim() ? 'pointer' : 'not-allowed',
            '&:hover': {
              background: searchQuery.trim() ? '#8e8e8e' : '#cfcfcf',
            },
          }}
        >
          Add item
        </Button>
      </Box>

      {/* Items section */}
      <Box
        sx={{
          bgcolor: '#c7c7c7',
          border: '1px solid #aaa',
          borderRadius: '6px',
          padding: '12px',
        }}
      >
        <ItemsTable
          items={items}
          onEditItem={handleEditItem}
          onDeleteItem={handleDeleteItem}
        />

        {/* Controls under table */}
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            padding: '12px 4px 0',
            gap: '12px',
          }}
        >
          <Box sx={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
            <Typography sx={{ color: '#666', fontSize: '14px' }}>
              Add discount
            </Typography>
            <select
              value={orderDiscount}
              onChange={(e) => setOrderDiscount(Number(e.target.value))}
              style={{
                background: '#f0f0f0',
                border: '1px solid #aaa',
                borderRadius: '6px',
                padding: '6px 8px',
                fontSize: '14px',
              }}
            >
              <option value={0}>0 %</option>
              <option value={5}>5 %</option>
              <option value={10}>10 %</option>
              <option value={15}>15 %</option>
            </select>
          </Box>

          <Box sx={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
            <Typography sx={{ color: '#666', fontSize: '14px' }}>
              Table nr.
            </Typography>
            <select
              value={tableNumber || ''}
              onChange={(e) => setTableNumber(e.target.value ? Number(e.target.value) : null)}
              style={{
                background: '#f0f0f0',
                border: '1px solid #aaa',
                borderRadius: '6px',
                padding: '6px 8px',
                fontSize: '14px',
              }}
            >
              <option value="">No table</option>
              <option value={1}>Table 1</option>
              <option value={2}>Table 2</option>
              <option value={3}>Table 3</option>
              <option value={4}>Table 4</option>
              <option value={5}>Table 5</option>
              <option value={11}>Table 11</option>
            </select>
          </Box>
        </Box>

        {/* Summary */}
        <OrderSummary
          subtotal={calculateSubtotal()}
          discount={calculateDiscount()}
          tax={calculateTax()}
          total={calculateTotal()}
        />
      </Box>

      {/* Bottom actions */}
      <Box
        sx={{
          marginTop: 'auto',
          display: 'flex',
          justifyContent: 'space-between',
          gap: '12px',
          paddingTop: '16px',
        }}
      >
        <Button
          onClick={handleCancelOrder}
          disabled={loading}
          sx={{
            border: '1px solid #aaa',
            background: '#b0b0b0',
            color: '#111',
            padding: '10px 16px',
            fontSize: '14px',
            borderRadius: '6px',
            textTransform: 'none',
            '&:hover': {
              background: '#a0a0a0',
            },
          }}
        >
          {selectedOrder ? 'Cancel Order' : 'Clear'}
        </Button>
        <Button
          onClick={handleCreateOrder}
          disabled={items.length === 0 || loading}
          sx={{
            border: '1px solid #aaa',
            background: items.length > 0 ? '#8a8a8a' : '#9e9e9e',
            color: '#fff',
            padding: '10px 16px',
            fontSize: '14px',
            borderRadius: '6px',
            textTransform: 'none',
            '&:hover': {
              background: items.length > 0 ? '#7a7a7a' : '#9e9e9e',
            },
          }}
        >
          {loading ? <CircularProgress size={20} color="inherit" /> : selectedOrder ? 'Save Order' : 'Create Order'}
        </Button>
      </Box>

      <EditItemDialog
        open={editingItemIndex !== null}
        item={editingItemIndex !== null ? items[editingItemIndex] : null}
        onClose={() => setEditingItemIndex(null)}
        onSave={handleSaveItemEdit}
      />

      <Snackbar
        open={snackbar.open}
        autoHideDuration={4000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert severity={snackbar.severity} onClose={() => setSnackbar({ ...snackbar, open: false })}>
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default OrderWindow;
