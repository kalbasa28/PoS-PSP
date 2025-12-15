
import { Box, Typography, Button, CircularProgress, Snackbar, Alert, TextField } from '@mui/material';
import ItemSelector from './ItemSelector';
import ItemsTable from './ItemsTable';
import OrderSummary from './OrderSummary';
import EditItemDialog from './EditItemDialog';
import type { Order } from '../../api/generated';
import { useOrderWindowLogic } from './hooks/useOrderWindowLogic';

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
    selectedItem, setSelectedItem,
    items,
    tableNumber, setTableNumber,
    loading,
    editingItemIndex, setEditingItemIndex,
    snackbar, setSnackbar,
    amount, setAmount,
    discount, setDiscount,
    discountCode, setDiscountCode,
    tips, setTips,
    handleAddItem,
    handleEditItem,
    handleSaveItemEdit,
    handleDeleteItem,
    calculateSubtotal,
    calculateDiscount,
    calculateTax,
    calculateTips,
    calculateTotal,
    handleCreateOrder,
    handleCancelOrder,
    handleApplyDiscount,
    handleClearDiscount,
    handleApplyTips,

    getAvailableForEdit,
  } = useOrderWindowLogic(selectedOrder, onOrderCreated, onOrderUpdated, onClearSelection);

  return (
    <Box
      sx={{
        bgcolor: '#d9d9d9',
        border: '1px solid #aaa',
        borderRadius: '6px',
        padding: '16px',
        minHeight: '740px',
        maxHeight: '740px',
        height: 'auto',
        display: 'flex',
        flexDirection: 'column',
      }}
    >

      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: '8px' }}>
        <Typography
          sx={{
            textAlign: 'left',
            fontSize: '18px',
            fontWeight: 600,
            color: '#222',
          }}
        >
          {selectedOrder
            ? (selectedOrder.status && selectedOrder.status !== 'Unpaid'
                ? 'View history order'
                : 'Modify Order')
            : 'Create Order'}
        </Typography>
        {selectedOrder && (
          <Button
            onClick={onClearSelection}
            size="small"
            sx={{ minWidth: 0, padding: '2px 8px', color: '#222', fontWeight: 700, fontSize: 20, lineHeight: 1, borderRadius: '50%', ml: 1 }}
            aria-label="Return to create order"
          >
            ×
          </Button>
        )}
      </Box>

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
            <ItemSelector
              value={selectedItem}
              onChange={setSelectedItem}
              disabled={!!(selectedOrder && selectedOrder.status && selectedOrder.status !== 'Unpaid')}
            />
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
          display: 'flex',
          flexDirection: 'column',
          minHeight: 0,
          flex: 1,
        }}
      >
        <Box sx={{ flex: '0 1 260px', minHeight: 100, maxHeight: 260, overflowY: 'auto', mb: 2 }}>
          <ItemsTable
            items={items}
            onEditItem={handleEditItem}
            onDeleteItem={handleDeleteItem}
            disableActions={!!(selectedOrder && selectedOrder.status && selectedOrder.status !== 'Unpaid')}
          />
        </Box>

        <EditItemDialog
          open={editingItemIndex !== null}
          item={editingItemIndex !== null ? {
            ...items[editingItemIndex],
            quantity_usable: getAvailableForEdit(editingItemIndex)
          } : null}
          onClose={() => setEditingItemIndex(null)}
          onSave={handleSaveItemEdit}
        />

        <Box
          sx={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            padding: '12px 4px 0',
            gap: '12px',
            flexShrink: 0,
          }}
        >
          <Box sx={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
            <Typography sx={{ color: '#666', fontSize: '14px' }}>
              Discount code
            </Typography>

            <TextField
              variant="filled"
              size="small"
              placeholder="CODE"
              value={discountCode}
              onChange={e => setDiscountCode(e.target.value.toUpperCase())}
              inputProps={{ min: 0, max: 100, 
                style: { 
                  textAlign: 'right', 
                  padding: '4px 8px', 
                  height: 24 
                }, 
                readOnly: !!(
                  selectedOrder && 
                  selectedOrder.status && 
                  selectedOrder.status !== 'Unpaid'
                ) 
              }}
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
              sx={{
                width: 140, 
                minHeight: 0, 
                '.MuiFilledInput-root': {
                  minHeight: 0, 
                  height: 32, 
                  padding: 0 
                } 
              }}
              disabled={
                !selectedOrder || selectedOrder.status !== 'Unpaid'
              }
            />
                        <Button
              variant="contained"
              size="small"
              sx={{
                height: 32,
                minWidth: 64,
                textTransform: 'none',
                fontSize: 14,
              }}
              disabled={
                !discountCode ||
                !!(
                  selectedOrder &&
                  selectedOrder.status &&
                  selectedOrder.status !== 'Unpaid'
                ) 
              }
              onClick={handleApplyDiscount}
            >
              Apply
            </Button>
            <Button
              variant="contained"
              size="small"
              sx={{
                height: 32,
                minWidth: 64,
                textTransform: 'none',
                fontSize: 14,
              }}
              disabled={
                !!(
                  selectedOrder &&
                  selectedOrder.status &&
                  selectedOrder.status !== 'Unpaid'
                ) 
              }
              onClick={handleClearDiscount}
            >
              Clear
            </Button>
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
                pointerEvents: !!(selectedOrder && selectedOrder.status && selectedOrder.status !== 'Unpaid') ? 'none' : undefined,
                opacity: !!(selectedOrder && selectedOrder.status && selectedOrder.status !== 'Unpaid') ? 0.5 : 1,
              }}
              disabled={!!(selectedOrder && selectedOrder.status && selectedOrder.status !== 'Unpaid')}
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

        <Box
          sx={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'end',
            padding: '12px 4px 0',
            gap: '12px',
            flexShrink: 0,
            }}
          >
          <Box sx={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
            <Typography sx={{ color: '#666', fontSize: '14px' }}>
              Tips
            </Typography>

            <TextField
              variant="filled"
              size="small"
              placeholder="10.00"
              type = "number"
              value={tips}
              onChange={e => setTips(e.target.value)}
              inputProps={{ min: 0, max: 100, 
                style: { 
                  textAlign: 'left', 
                  padding: '4px 8px', 
                  height: 24 
                }, 
                readOnly: !!(
                  selectedOrder && 
                  selectedOrder.status && 
                  selectedOrder.status !== 'Unpaid'
                ) 
              }}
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
              sx={{
                width: 80, 
                minHeight: 0, 
                '.MuiFilledInput-root': {
                  minHeight: 0, 
                  height: 32, 
                  padding: 0 
                } 
              }}
              disabled={
                !selectedOrder || selectedOrder.status !== 'Unpaid'
              }
            />
                        <Button
              variant="contained"
              size="small"
              sx={{
                height: 32,
                minWidth: 64,
                textTransform: 'none',
                fontSize: 14,
              }}
              disabled={
                !tips ||
                !!(
                  selectedOrder &&
                  selectedOrder.status &&
                  selectedOrder.status !== 'Unpaid'
                ) 
              }
              onClick={handleApplyTips}
            >
              Save tips
            </Button>
          </Box>

          <OrderSummary
            subtotal={calculateSubtotal()}
            discount={calculateDiscount()}
            tax={calculateTax()}
            tips={calculateTips()}
            total={calculateTotal()}
          />
        </Box>
      </Box>

      {!(selectedOrder && selectedOrder.status && selectedOrder.status !== 'Unpaid') && (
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
      )}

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
