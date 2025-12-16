import { Box, Typography, Button, CircularProgress } from '@mui/material';
import ItemsTable from './ItemsTable';
import OrderSummary from './OrderSummary';

interface OrderCartProps {
    items: any[];
    onEditItem: (index: number) => void;
    onDeleteItem: (index: number) => void;
    disabled: boolean;

    // Financials
    subtotal: number;
    discount: number;
    tax: number;
    total: number;

    // Actions
    onCancel: () => void;
    onSubmit: () => void;
    loading: boolean;
    submitLabel: string;
}

export default function OrderCart({
    items,
    onEditItem,
    onDeleteItem,
    disabled,
    subtotal,
    discount,
    tax,
    total,
    onCancel,
    onSubmit,
    loading,
    submitLabel
}: OrderCartProps) {
    return (
        <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column', bgcolor: 'background.paper', borderRadius: 2, overflow: 'hidden', borderLeft: '1px solid', borderColor: 'divider' }}>
            <Box sx={{ p: 2, borderBottom: '1px solid', borderColor: 'divider' }}>
                <Typography variant="h6" fontWeight={600}>Current Order</Typography>
                <Typography variant="caption" color="text.secondary">{items.length} items</Typography>
            </Box>

            <Box sx={{ flexGrow: 1, overflowY: 'auto', p: 0 }}>
                <ItemsTable
                    items={items}
                    onEditItem={onEditItem}
                    onDeleteItem={onDeleteItem}
                    disableActions={disabled}
                />
            </Box>

            <Box sx={{ p: 2, bgcolor: 'background.default', borderTop: '1px solid', borderColor: 'divider' }}>
                <OrderSummary
                    subtotal={subtotal}
                    discount={discount}
                    tax={tax}
                    total={total}
                />

                <Box sx={{ display: 'flex', gap: 2, mt: 3 }}>
                    <Button
                        variant="outlined"
                        color="error"
                        fullWidth
                        onClick={onCancel}
                        disabled={loading || disabled}
                    >
                        Cancel
                    </Button>
                    <Button
                        variant="contained"
                        fullWidth
                        onClick={onSubmit}
                        disabled={items.length === 0 || loading || disabled}
                    >
                        {loading ? <CircularProgress size={24} color="inherit" /> : submitLabel}
                    </Button>
                </Box>
            </Box>
        </Box>
    );
}
