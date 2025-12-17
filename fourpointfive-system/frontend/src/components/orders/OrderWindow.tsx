import { Box, Typography, Button, Snackbar, Alert, TextField } from '@mui/material';
import ProductGrid from './ProductGrid';
import OrderCart from './OrderCart';
import EditItemDialog from './EditItemDialog';
import type { Order } from '../../api/generated';
import { useOrderWindowLogic } from './hooks/useOrderWindowLogic';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';

interface OrderWindowProps {
  selectedOrder: Order | null;
  onOrderCreated: () => void;
  onOrderUpdated: () => void;
  onClearSelection: () => void;
}

const OrderWindow = ({
  selectedOrder,
  onOrderCreated,
  onOrderUpdated,
  onClearSelection,
}: OrderWindowProps) => {
  const {
    items,
    tableNumber, setTableNumber,
    loading,
    editingItemIndex, setEditingItemIndex,
    loadTaxes,
    snackbar, setSnackbar,
    discountCode, setDiscountCode,
    orderDiscount,
    taxes,
    handleAddItem,
    handleSaveItemEdit,
    handleDeleteItem,
    calculateSubtotal,
    calculateDiscount,
    calculateTax,
    calculateTotal,
    calculateTips,
    calculateTotalPaid,
    handleCreateOrder,
    handleCancelOrder,
    handleApplyDiscount,
    handleClearDiscount,
    getAvailableForEdit,
  } = useOrderWindowLogic(selectedOrder, onOrderCreated, onOrderUpdated, onClearSelection);

  const isOrderReadOnly = !!(selectedOrder && selectedOrder.status && selectedOrder.status !== 'Unpaid');

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column', bgcolor: 'background.default' }}>

      {/* Header Bar */}
      <Box sx={{ p: 2, bgcolor: 'background.paper', borderBottom: '1px solid', borderColor: 'divider', display: 'flex', alignItems: 'center' }}>
        {selectedOrder && (
          <Button startIcon={<ArrowBackIcon />} onClick={onClearSelection} sx={{ mr: 2 }}>
            Back
          </Button>
        )}
        <Typography variant="h6">
          {selectedOrder
            ? (isOrderReadOnly ? `Order #${selectedOrder.id.slice(0, 8)} (Read Only)` : `Editing Order #${selectedOrder.id.slice(0, 8)}`)
            : 'New Order'
          }
        </Typography>

        <Box sx={{ ml: 'auto', display: 'flex', alignItems: 'center', gap: 2 }}>
          <TextField
            select
            label="Table"
            value={tableNumber || ''}
            onChange={(e) => setTableNumber(e.target.value ? Number(e.target.value) : null)}
            disabled={isOrderReadOnly}
            size="small"
            sx={{ width: 120 }}
            slotProps={{
              select: {
                native: true
              },
              inputLabel: {
                shrink: true
              }
            }}
          >
            <option value="">No Table</option>
            {[1, 2, 3, 4, 5, 11].map(n => (
              <option key={n} value={n}>Table {n}</option>
            ))}
          </TextField>
        </Box>
      </Box>

      {/* Main Content Area - Split View */}
      <Box sx={{ flexGrow: 1, overflow: 'hidden', p: 2 }}>
        {/* We use standard Flexbox instead of Grid for the main layout to ensure full height control */}
        <Box sx={{ display: 'flex', height: '100%', gap: 2 }}>

          {/* Left Column: Product Grid */}
          <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0 }}>
            <ProductGrid
              onItemClick={(item) => handleAddItem(item)}
              disabled={isOrderReadOnly}
            />
          </Box>

          {/* Right Column: Cart */}
          <Box sx={{ width: 600, flexShrink: 0, display: 'flex', flexDirection: 'column' }}>
            <OrderCart
              items={items}
              onEditItem={setEditingItemIndex}
              onDeleteItem={handleDeleteItem}
              disabled={isOrderReadOnly}
              subtotal={calculateSubtotal()}
              discount={calculateDiscount()}
              tax={calculateTax()}
              tips={calculateTips()}
              paid={calculateTotalPaid()}
              total={calculateTotal()}
              onCancel={handleCancelOrder}
              onSubmit={handleCreateOrder}
              loading={loading}
              submitLabel={selectedOrder ? 'Save Order' : 'Create Order'}
              // Discount Props
              discountCode={discountCode}
              onDiscountCodeChange={setDiscountCode}
              onApplyDiscount={handleApplyDiscount}
              onClearDiscount={handleClearDiscount}
              orderDiscountPercentage={orderDiscount}
              disableSubmit={!tableNumber}
            />
          </Box>
        </Box>
      </Box>

      {/* Dialogs */}
      <EditItemDialog
        open={editingItemIndex !== null}
        item={editingItemIndex !== null ? {
          ...items[editingItemIndex],
          quantity_usable: getAvailableForEdit(editingItemIndex)
        } : null}
        onClose={() => setEditingItemIndex(null)}
        onSave={handleSaveItemEdit}
        loadTaxes={loadTaxes}
        taxes={taxes}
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
