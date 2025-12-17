import { Box, Button, CircularProgress, Stack, Divider, Typography, TextField, InputAdornment } from '@mui/material';
import DeleteOutlineIcon from '@mui/icons-material/DeleteOutline';
import SaveIcon from '@mui/icons-material/Save';
import DiscountIcon from '@mui/icons-material/Discount';
import ItemsTable from './ItemsTable';
import OrderSummary from './OrderSummary';

interface OrderCartProps {
    items: any[];
    onEditItem: (index: number) => void;
    onDeleteItem: (index: number) => void;
    subtotal: number;
    discount: number;
    tax: number;
    paid: number;
    tips: number;
    total: number;
    onCancel: () => void;
    onSubmit: () => void;
    loading: boolean;
    submitLabel?: string;

    // Discount props
    discountCode: string;
    onDiscountCodeChange: (code: string) => void;
    onApplyDiscount: () => void;
    onClearDiscount: () => void;
    orderDiscountPercentage: number;
    disabled?: boolean;
    disableSubmit?: boolean;
}

export default function OrderCart({
    items,
    onEditItem,
    onDeleteItem,
    subtotal,
    discount,
    tax,
    tips,
    paid,
    total,
    onCancel,
    onSubmit,
    loading,
    submitLabel = 'Create Order',
    discountCode,
    onDiscountCodeChange,
    onApplyDiscount,
    onClearDiscount,
    orderDiscountPercentage,
    disabled,
    disableSubmit = false,
}: OrderCartProps) {
    return (
        <Box sx={{
            height: '100%',
            display: 'flex',
            flexDirection: 'column',
            bgcolor: 'background.paper',
            borderRadius: 2,
            boxShadow: 3,
            overflow: 'hidden',
            border: '1px solid',
            borderColor: 'divider'
        }}>
            <Box sx={{ p: 2, bgcolor: 'primary.main', color: 'primary.contrastText', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Typography variant="h6" fontWeight={600}>Current Order</Typography>
                <Typography variant="subtitle2" sx={{ opacity: 0.8 }}>{items.length} Items</Typography>
            </Box>

            <Box sx={{ flexGrow: 1, overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
                <ItemsTable
                    items={items}
                    onEditItem={onEditItem}
                    onDeleteItem={onDeleteItem}
                    disableActions={disabled}
                />
            </Box>

            <Divider />

            <Box sx={{ p: 2, bgcolor: 'grey.50' }}>
                
                {submitLabel !== "Create Order" && (
                    <Box sx={{ mb: 2, display: 'flex', gap: 1 }}>
                        <TextField
                            size="small"
                            fullWidth
                            placeholder="Discount Code"
                            value={discountCode}
                            onChange={(e) => onDiscountCodeChange(e.target.value.toUpperCase())}
                            disabled={disabled || orderDiscountPercentage > 0}
                            InputProps={{
                                startAdornment: (
                                    <InputAdornment position="start">
                                        <DiscountIcon fontSize="small" color="action" />
                                    </InputAdornment>
                                )
                            }}
                            sx={{ bgcolor: 'white' }}
                        />
                        {orderDiscountPercentage > 0 ? (
                            <Button
                                variant="outlined"
                                color="warning"
                                onClick={onClearDiscount}
                                disabled={disabled}
                            >
                                Remove
                            </Button>
                        ) : (
                            <Button
                                variant="contained"
                                color="secondary"
                                onClick={onApplyDiscount}
                                disabled={!discountCode || disabled}
                            >
                                Apply
                            </Button>
                        )}
                    </Box>
                )}
                    <OrderSummary
                        subtotal={subtotal}
                        discount={discount}
                        tax={tax}
                        paid={paid}
                        tips={tips}
                        total={total}
                    />
                <Stack direction="row" spacing={2} sx={{ mt: 3 }}>
                    <Button
                        variant="outlined"
                        color="error"
                        fullWidth
                        startIcon={<DeleteOutlineIcon />}
                        onClick={onCancel}
                        disabled={loading || disabled}
                    >
                        Cancel
                    </Button>
                    <Button
                        variant="contained"
                        fullWidth
                        startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <SaveIcon />}
                        onClick={onSubmit}
                        disabled={items.length === 0 || loading || disabled || disableSubmit}
                    >
                        {submitLabel}
                    </Button>
                </Stack>
            </Box>
        </Box>
    );
}
