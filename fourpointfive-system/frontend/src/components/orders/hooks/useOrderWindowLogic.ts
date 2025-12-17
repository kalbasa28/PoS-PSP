import { useState, useEffect, useCallback } from 'react';
import { getOrderReservationManagementSystemAPI } from '../../../api/generated';
import type { Order, Tax } from '../../../api/generated';

export interface LocalOrderItem {
  id?: string;
  productName: string;
  quantity: number;
  unitPrice: number;
  discountCode: string;
  appliedTaxes: Tax[];
  quantity_usable?: number;
  lineTotal: number;
}

export function useOrderWindowLogic(selectedOrder: Order | null, onOrderCreated: () => void, onOrderUpdated: () => void, onClearSelection: () => void) {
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
      const orderItems = selectedOrder.orderItems || [];
      setItems(
        orderItems.map((item) => ({
          id: item.id,
          productName: item.productName,
          quantity: item.quantity,
          unitPrice: item.unitPrice,
          discountCode: item.discount?.discountCode || '',
          appliedTaxes: item.appliedTaxes || new Array<Tax>(),
          lineTotal: item.lineTotal || 0
        }))
      );
      console.log("Selected order: ", selectedOrder);
      setTableNumber(selectedOrder.table || null);
      setOrderDiscount(selectedOrder.discount ? selectedOrder.discount.percentage : 0);
    } else {
      setItems([]);
      setTableNumber(null);
      setOrderDiscount(0);
    }
  }, [selectedOrder]);

  const [amount, setAmount] = useState<string>('1');
  const [discount, setDiscount] = useState<string>('0');
  const [discountCode, setDiscountCode] = useState<string>('');
  const [taxes, setTaxes] = useState<Tax[]>([]);
  const [taxesLoaded, setTaxesLoaded] = useState(false);

  const loadTaxes = useCallback(async () => {
    try {
      setLoading(true);
      const employee = JSON.parse(localStorage.getItem('current_employee') || '{}');
      const response = await api.listTaxes({ businessId: employee.business_id });
      const taxItems = Array.isArray(response.data) ? response.data : response.data.items ?? [];
      setTaxes(taxItems);
    } catch (error) {
      console.error('Failed to load taxes:', error);
    } finally {
      setLoading(false);
    }
  }, [api]);

  useEffect(() => {
  }, [taxes]);

  useEffect(() => {
    if (editingItemIndex !== null && !taxesLoaded) {
      loadTaxes();
      setTaxesLoaded(true);
    }
  }, [editingItemIndex, taxesLoaded, loadTaxes]);

  function getAvailableForEdit(index: number) {
    const item = items[index];
    if (!item) return undefined;
    let maxAvailable = undefined;
    for (const it of items) {
      if (it.productName === item.productName && it.quantity_usable !== undefined) {
        maxAvailable = it.quantity_usable;
        break;
      }
    }
    const used = items.reduce((sum, it, idx) =>
      idx !== index && it.productName === item.productName ? sum + it.quantity : sum, 0);
    if (maxAvailable !== undefined) {
      return maxAvailable - used + item.quantity;
    }
    return undefined;
  }

  const handleAddItem = (itemToAdd?: any) => {
    const item = itemToAdd || selectedItem;
    if (!item) return;
    const qty = parseInt(amount, 10);
    const newItem: LocalOrderItem = {
      productName: item.product_name || item.productName,
      quantity: isNaN(qty) ? 1 : qty,
      unitPrice: item.unit_price || item.unitPrice,
      discountCode: item.discountCode || '',
      quantity_usable: item.quantity_usable || item.quantityUsable,
      appliedTaxes: item.appliedTaxes || [],
      lineTotal: item.lineTotal || 0
    };
    setItems([...items, newItem]);
    setSelectedItem(null);
    setAmount('1');
    setDiscount('0');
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
    if (selectedOrder && item.id) {
      let discountCode = undefined;
      if (updates.discountCode !== undefined && updates.discountCode !== "") {
        try {
          const resp = await api.validateDiscount(updates.discountCode, {
            businessId: selectedOrder.businessId,
          });

          if (resp.data.scope === 'item')
            discountCode = updates.discountCode;
        } catch (error) {
          console.error('Invalid discount code:', error);
          setSnackbar({ open: true, message: 'Invalid discount code', severity: 'error' });
        }
      }

      try {
        await api.updateOrderItem(selectedOrder.id, item.id, {
          quantity: updates.quantity,
          discountCode: discountCode || null,
          appliedTaxes: updates.appliedTaxes,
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

  const calculateSubtotal = (order?: Order) => {
    // Determine which items to use: passed order items, or local items if we are editing
    // const itemsToUse = order ? order.orderItems || [] : items;

    // If using order items (backend), we might be able to trust order values, 
    // but calculating from items is safer for live updates.
    // However, backend items have different structure? 
    // In useEffect above, we map backend items to LocalOrderItem structure.
    // So 'items' is always LocalOrderItem[].

    // But if 'order' is passed (e.g. from a list), we need to handle that.
    // For the active window, we ignore 'order' arg and use 'items'.

    if (order) {
      return Number(order.subtotal || 0);
    }

    return items.reduce((sum, item) => sum + (item.quantity * item.unitPrice), 0);
  };

  const calculateDiscount = (order?: Order) => {
    const subtotal = calculateSubtotal(order);
    if (order) {
      const pct = order.discount?.percentage || 0;
      return subtotal * (pct / 100);
    }
    return subtotal * (orderDiscount / 100);
  };

  const calculateTax = (order?: Order) => {
    if (order) {
      return Number(order.orderItems?.reduce((sum, item) => sum + (item.taxTotal || 0), 0) || 0);
    }

    // Calculate tax for local items
    // This is complex because we need tax rates.
    // item.appliedTaxes has rate.

    return items.reduce((sum, item) => {
      const itemTotal = item.quantity * item.unitPrice;
      // Assuming item discount isn't applied locally yet or simple enough?
      // Let's assume order level discount applies after tax or before? 
      // Standard is Tax is on discounted price usually, or original? 
      // Keeping it simple: Tax on Line Total.
      // Line Total in LocalOrderItem might not be updated?
      // Let's recalculate:

      const totalTaxRate = item.appliedTaxes.reduce((tSum, t) => tSum + t.rate, 0);
      return sum + (itemTotal * totalTaxRate);
    }, 0);
  };

  const calculateTotalDue = (order?: Order) => {
    const sub = calculateSubtotal(order);
    const disc = calculateDiscount(order);
    const tx = calculateTax(order);
    return sub - disc + tx;
  };

  const calculateTotalPaid = (order?: Order) => {
    const resolvedOrder = order ?? selectedOrder;
    if (!resolvedOrder) return 0;
    return Number(resolvedOrder.totalPaid || 0);
  };

  const calculateTotal = (order?: Order) => {
    return calculateTotalDue(order) - calculateTotalPaid(order);
  };

  const handleCreateOrder = async () => {
    if (selectedOrder) {
      await handleUpdateExistingOrder();
    } else {
      await handleCreateNewOrder();
    }
  };

  const handleCreateNewOrder = async () => {
    try {
      setLoading(true);
      const employee = JSON.parse(localStorage.getItem('current_employee') || '{}');
      const createResponse = await api.createOrder({
        businessId: employee.business_id,
        table: tableNumber || undefined,
      });
      const orderId = createResponse.data.id;
      for (const item of items) {
        await api.addOrderItem(orderId, {
          productName: item.productName,
          unitPrice: item.unitPrice,
          quantity: item.quantity,
          discountCode: undefined,
        });
      }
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
      const newItems = items.filter(item => !item.id);
      for (const item of newItems) {
        await api.addOrderItem(selectedOrder.id, {
          productName: item.productName,
          unitPrice: item.unitPrice,
          quantity: item.quantity,
        });
      }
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

  const handleApplyDiscount = async () => {
    if (!selectedOrder?.id || !discountCode) return;

    try {
      var discount = await api.validateDiscount(discountCode, {
        businessId: selectedOrder.businessId,
      });

    } catch (error: any) {
      setSnackbar({ open: true, message: 'Invalid discount code', severity: 'error' });
      return;
    }

    try {

      await api.updateOrder(selectedOrder.id,
        {
          discountCode: discountCode
        }
      );

      setSnackbar({ open: true, message: 'Discount applied successfully', severity: 'success' });
      setOrderDiscount(discount.data.percentage);
      onOrderUpdated();
    } catch (error: any) {
      console.error('Failed to apply discount:', error);
      setSnackbar({ open: true, message: 'Failed to apply discount', severity: 'error' });
    }
  }

  const handleClearDiscount = async () => {
    if (!selectedOrder?.id) return;
    try {
      await api.updateOrder(selectedOrder.id, {
        discountCode: null
      });
      setSnackbar({ open: true, message: 'Discount cleared successfully', severity: 'success' });
      setOrderDiscount(0);
      onOrderUpdated();
    } catch (error: any) {
      console.error('Failed to clear discount:', error);
      setSnackbar({ open: true, message: 'Failed to clear discount', severity: 'error' });
    }
  }

  return {
    selectedItem, setSelectedItem,
    items, setItems,
    tableNumber, setTableNumber,
    orderDiscount, setOrderDiscount,
    loading, setLoading,
    editingItemIndex, setEditingItemIndex,
    snackbar, setSnackbar,
    amount, setAmount,
    discount, setDiscount,
    discountCode, setDiscountCode,
    taxes, setTaxes,
    handleAddItem,
    handleEditItem,
    handleSaveItemEdit,
    handleDeleteItem,
    calculateSubtotal,
    calculateDiscount,
    calculateTax,
    calculateTotal,
    calculateTotalPaid,
    handleCreateOrder,
    handleCancelOrder,
    handleCancel,
    handleApplyDiscount,
    handleClearDiscount,
    getAvailableForEdit,
    loadTaxes,
  };
}
