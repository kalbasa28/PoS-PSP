import { useState, useEffect } from 'react';
import { Box, Typography, Button, CircularProgress, Snackbar, Alert, TextField } from '@mui/material';
import ItemSelector from './ItemSelector';
import { getOrderReservationManagementSystemAPI } from '../../api/generated';
import type { Order } from '../../api/generated';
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
  quantity_usable?: number; // optional property for available quantity
}
const OrderWindow = ({
  selectedOrder,
  onOrderCreated,
  onOrderUpdated,
  onClearSelection,
}: OrderWindowProps) => {
  const [selectedItem, setSelectedItem] = useState<any>(null);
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

  const [amount, setAmount] = useState<string>('1');
  const [discount, setDiscount] = useState<string>('0');
  const handleAddItem = () => {
    if (!selectedItem) return;
    const qty = parseInt(amount, 10);
    const disc = parseInt(discount, 10);
    const newItem: LocalOrderItem = {
      productName: selectedItem.product_name,
      quantity: isNaN(qty) ? 1 : qty,
      unitPrice: selectedItem.unit_price,
      discount: isNaN(disc) ? 0 : disc,
      quantity_usable: selectedItem.quantity_usable,
    };
    setItems([...items, newItem]);
    setSelectedItem(null);
    setAmount('1');
    setDiscount('0');
  };

  const handleEditItem = (index: number) => {
    setEditingItemIndex(index);
  };

  // Helper to get available quantity for editing
  function getAvailableForEdit(index: number) {
    const item = items[index];
    if (!item) return undefined;
    // Find the original available (from selectedItem or from itemsTable, if you have inventory info)
    // For now, try to find the max quantity from all items with the same productName
    // (Assume all items with same productName have same max available)
    let maxAvailable = undefined;
    for (const it of items) {
      if (it.productName === item.productName && it.quantity_usable !== undefined) {
        maxAvailable = it.quantity_usable;
        break;
      }
    }
    // Subtract the sum of all other items with this productName
    const used = items.reduce((sum, it, idx) =>
      idx !== index && it.productName === item.productName ? sum + it.quantity : sum, 0);
    if (maxAvailable !== undefined) {
      return maxAvailable - used + item.quantity; // allow keeping current value
    }
    return undefined;
  }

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

      {/* Top controls: item selector + buttons */}

      <Box
        sx={{
          bgcolor: '#c7c7c7',
          border: '1px solid #aaa',
          borderRadius: '6px',
          padding: '12px',
          mb: 2,
        }}
      >
        <Box sx={{ display: 'flex', flexDirection: 'row', gap: '48px', alignItems: 'start' }}>
          <Box sx={{ flex: 1, minWidth: 0 }}>
            <ItemSelector value={selectedItem} onChange={setSelectedItem} />
          </Box>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: '16px', width: 'fit-content', marginRight: '32px' }}>
            <TextField
              type="number"
              variant="filled"
              size="small"
              value={amount}
              onChange={e => {
                let v = e.target.value;
                if (v.length > 1 && v.startsWith('0')) v = v.replace(/^0+/, '');
                // Clamp to available
                let max = selectedItem ? selectedItem.quantity_usable : Infinity;
                if (v !== '' && !isNaN(Number(v))) {
                  let n = Number(v);
                  if (n < 1) n = 1;
                  if (max !== undefined && n > max) n = max;
                  v = String(n);
                }
                setAmount(v);
              }}
              onBlur={() => {
                let max = selectedItem ? selectedItem.quantity_usable : Infinity;
                if (amount === '' || isNaN(Number(amount)) || Number(amount) < 1) setAmount('1');
                else if (max !== undefined && Number(amount) > max) setAmount(String(max));
              }}
              inputProps={{ min: 1, max: selectedItem ? selectedItem.quantity_usable : undefined, style: { textAlign: 'right' } }}
              InputProps={{
                startAdornment: (
                  <span style={{ fontSize: 14, color: '#222', marginRight: 8, display: 'flex', alignItems: 'center', height: '100%' }}>Amount</span>
                ),
                style: { display: 'flex', alignItems: 'center', height: 40 }
              }}
              sx={{
                width: 130,
                background: '#b0b0b0',
                borderRadius: '6px',
                '& .MuiFilledInput-root': {
                  background: '#b0b0b0',
                  borderRadius: '6px',
                  border: '1px solid #aaa',
                  color: '#111',
                  fontSize: 14,
                  display: 'flex',
                  alignItems: 'center',
                  minHeight: 40,
                },
                '& .MuiFilledInput-input': {
                  display: 'flex',
                  alignItems: 'center',
                  height: 40,
                  padding: 0,
                  textAlign: 'left',
                },
                '& .MuiFilledInput-root.Mui-focused': {
                  background: '#a0a0a0',
                },
              }}
              disabled={!selectedItem}
            />
            <TextField
              type="number"
              variant="filled"
              size="small"
              value={discount}
              onChange={e => {
                let v = e.target.value;
                if (v.length > 1 && v.startsWith('0')) v = v.replace(/^0+/, '');
                // Clamp to 100
                if (v !== '' && !isNaN(Number(v))) {
                  let n = Number(v);
                  if (n < 0) n = 0;
                  if (n > 100) n = 100;
                  v = String(n);
                }
                setDiscount(v);
              }}
              onBlur={() => {
                if (discount === '' || isNaN(Number(discount)) || Number(discount) < 0) setDiscount('0');
                else if (Number(discount) > 100) setDiscount('100');
              }}
              inputProps={{ min: 0, max: 100, style: { textAlign: 'right' } }}
              InputProps={{
                startAdornment: (
                  <span style={{ fontSize: 14, color: '#222', marginRight: 8, display: 'flex', alignItems: 'center', height: '100%' }}>Discount</span>
                ),
                style: { display: 'flex', alignItems: 'center', height: 40 }
              }}
              sx={{
                width: 130,
                background: '#b0b0b0',
                borderRadius: '6px',
                '& .MuiFilledInput-root': {
                  background: '#b0b0b0',
                  borderRadius: '6px',
                  border: '1px solid #aaa',
                  color: '#111',
                  fontSize: 14,
                  display: 'flex',
                  alignItems: 'center',
                  minHeight: 40,
                },
                '& .MuiFilledInput-input': {
                  display: 'flex',
                  alignItems: 'center',
                  height: 40,
                  padding: 0,
                  textAlign: 'left',
                },
                '& .MuiFilledInput-root.Mui-focused': {
                  background: '#a0a0a0',
                },
              }}
              disabled={!selectedItem}
            />
          </Box>
        </Box>
        <Box sx={{ display: 'flex', justifyContent: 'center', padding: '16px 0 0' }}>
          <Button
            onClick={handleAddItem}
            disabled={
              !selectedItem ||
              amount === '' ||
              isNaN(Number(amount)) ||
              Number(amount) < 1 ||
              (selectedItem && Number(amount) > selectedItem.quantity_usable) ||
              discount === '' ||
              isNaN(Number(discount)) ||
              Number(discount) < 0 ||
              Number(discount) > 100
            }
            sx={{
              border: '1px solid #c4c4c4',
              background: selectedItem ? '#9e9e9e' : '#cfcfcf',
              color: selectedItem ? '#111' : '#777',
              padding: '10px 16px',
              fontSize: '14px',
              borderRadius: '6px',
              textTransform: 'none',
              cursor: selectedItem ? 'pointer' : 'not-allowed',
              '&:hover': {
                background: selectedItem ? '#8e8e8e' : '#cfcfcf',
              },
            }}
          >
            Add item
          </Button>
        </Box>
      </Box>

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

        {/* Edit item dialog with available quantity */}
        <EditItemDialog
          open={editingItemIndex !== null}
          item={editingItemIndex !== null ? {
            ...items[editingItemIndex],
            quantity_usable: getAvailableForEdit(editingItemIndex)
          } : null}
          onClose={() => setEditingItemIndex(null)}
          onSave={handleSaveItemEdit}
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
            <TextField
              type="number"
              variant="filled"
              size="small"
              value={String(orderDiscount)}
              onChange={e => {
                let v = e.target.value;
                if (v.length > 1 && v.startsWith('0')) v = v.replace(/^0+/, '');
                if (v !== '' && !isNaN(Number(v))) {
                  let n = Number(v);
                  if (n < 0) n = 0;
                  if (n > 100) n = 100;
                  v = String(n);
                }
                setOrderDiscount(v === '' ? 0 : Number(v));
              }}
              onBlur={e => {
                let v = e.target.value;
                if (v === '' || isNaN(Number(v)) || Number(v) < 0) setOrderDiscount(0);
                else if (Number(v) > 100) setOrderDiscount(100);
              }}
              inputProps={{ min: 0, max: 100, style: { textAlign: 'right', padding: '4px 8px', height: 24 } }}
              InputProps={{
                disableUnderline: true,
                sx: {
                  height: 32,
                  fontSize: 14,
                  padding: 0,
                  background: '#f0f0f0',
                  border: '1px solid #aaa',
                  borderRadius: '6px',
                  '& input': {
                    padding: '4px 8px',
                    height: 24,
                  },
                },
              }}
              sx={{ width: 60, minHeight: 0, '.MuiFilledInput-root': { minHeight: 0, height: 32, padding: 0 } }}
            />
            <Typography sx={{ color: '#666', fontSize: '14px' }}>%</Typography>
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
          disabled={items.length === 0 || loading || tableNumber === null}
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
