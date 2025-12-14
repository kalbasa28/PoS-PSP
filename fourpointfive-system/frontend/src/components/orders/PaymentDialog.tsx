import { Dialog, DialogTitle, DialogContent, DialogActions, Button, TextField } from '@mui/material';
import type { Order } from '../../api/generated';
import {
  calculateSubtotalFromOrder,
  calculateDiscountFromOrder,
  calculateTaxFromOrder,
} from '../../utils/orderCalculations';
import {
  Radio,
  RadioGroup,
  FormControlLabel,
  FormControl,
  Typography,
} from '@mui/material';
import { useEffect, useState } from 'react';

interface PaymentDialogProps {
    open: boolean;
    order: Order | null;
    onClose: () => void;
}
interface PaymentDialogProps {
  open: boolean;
  order: Order | null;
  onClose: () => void;
}


const PaymentDialog = ({ open, order, onClose }: PaymentDialogProps) => {
    const [paymentMethod, setPaymentMethod] = useState<'card' | 'cash' | 'giftcard' | 'split'>('card');
    const [tipAmount, setTipAmount] = useState<5 | 10 | 21 | 999>(21); // 999 = custom tip
    const [customTip, setCustomTip] = useState('');
    const [showSplit, setShowSplit] = useState(false);
    const [showGiftcard, setShowGiftcard] = useState(false);
    const [loadingPayment, setLoadingPayment] = useState(false);
    const [paymentConfirmed, setPaymentConfirmed] = useState(false);

    const subtotal = calculateSubtotalFromOrder(order);
    const discount = calculateDiscountFromOrder(order);
    const tax = calculateTaxFromOrder(order);
    
    const baseAmount = subtotal - discount + tax;
    const resolvedTip =
    tipAmount === 999
        ? Number(customTip || 0)
        : Number(((baseAmount * tipAmount) / 100).toFixed(2));
    const totalDue = baseAmount + resolvedTip;
    useEffect(() => {
        setShowSplit(paymentMethod === 'split');
        setShowGiftcard(paymentMethod === 'giftcard');
    }, [paymentMethod]);

    const handlePayment = async () => {
        setLoadingPayment(true);
        
    };

    return(
        
        <Dialog
            open={open}
            onClose={onClose}
            fullWidth
            maxWidth="sm"
            BackdropProps={{
                sx: { backdropFilter: 'blur(4px)' }
            }}
        >
            <DialogTitle
            sx={{
                backgroundColor: '#e0e0e0',
                borderBottom: '1px solid #c4c4c4',
                fontWeight: 600,
            }}
            >
            {order ? `Table: ${order.table ?? 'N/A'} — Order ${order.id}` : 'Payment'}
            </DialogTitle>

            <DialogContent>
                {order?.orderItems?.map((item) => (
                <div
                    key={item.id}
                    style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    marginBottom: 4,
                    }}
                >
                    <span>
                    {item.productName}
                    </span>
                    <span>
                    {item.quantity}×
                    {item.unitPrice !== undefined
                        ? Number(item.unitPrice).toFixed(2)
                        : '0.00'}$
                    </span>
                </div>
                ))}

                <hr />

                <div
                style={{
                    display: 'grid',
                    gridTemplateColumns: '1fr auto',
                    rowGap: 4,
                }}
                >
                <span>Subtotal</span>
                <span>{calculateSubtotalFromOrder(order).toFixed(2)}$</span>

                <span>Discount</span>
                <span>-{calculateDiscountFromOrder(order).toFixed(2)}$</span>

                <span>Tax</span>
                <span>{calculateTaxFromOrder(order).toFixed(2)}$</span>

                <div style={{ gridColumn: '1 / -1' }}>
                    <hr />
                </div>

                <span>Added tip</span>
                <span>{resolvedTip.toFixed(2)}$</span>

                <strong>Total due</strong>
                <strong>{totalDue.toFixed(2)}$</strong>
                </div>
                
                <hr />

                <FormControl>
                Select tip amount:
                <RadioGroup
                    row
                    value={tipAmount}
                    onChange={(e) =>
                    setTipAmount(Number(e.target.value) as 5 | 10 | 21 | 999)
                    }
                >
                    <FormControlLabel value={5} control={<Radio />} label="5%" />
                    <FormControlLabel value={10} control={<Radio />} label="10%" />
                    <FormControlLabel value={21} control={<Radio />} label="21%" />
                    <FormControlLabel value={999} control={<Radio />} label="Custom" />
                </RadioGroup>

                {tipAmount === 999 && (
                    <TextField
                    label="Custom tip"
                    type="number"
                    size="small"
                    value={customTip}
                    onChange={(e) => setCustomTip(e.target.value)}
                    InputProps={{
                        endAdornment: <span>$</span>,
                    }}
                    sx={{ mt: 1, width: 140 }}
                    />

                )}
                </FormControl>

                <hr />

                <div>
                    <FormControl>
                        Payment method:
                    <RadioGroup
                        row
                        value={paymentMethod}
                        onChange={(e) => setPaymentMethod(e.target.value as 'card' | 'cash' | 'giftcard' | 'split')}
                    >
                        <FormControlLabel value="card" control={<Radio />} label="Card" />
                        <FormControlLabel value="cash" control={<Radio />} label="Cash" />
                        <FormControlLabel value="giftcard" control={<Radio />} label="Giftcard" />
                        <FormControlLabel value="split" control={<Radio />} label="Split" />
                    </RadioGroup>
                    </FormControl>
                </div>

            </DialogContent>
            {loadingPayment && (
                <div>Processing card payment… please wait </div>
            )}

            {paymentConfirmed && (
                <div>Payment successful! ✅</div>
            )}

            <DialogActions>
                <Button onClick={onClose}>Close</Button>
                <Button
                variant="contained"
                color="primary"
                onClick={() => {
                setShowSplit(false);
                setShowGiftcard(false);

                if (paymentMethod === 'card') {
                    handlePayment();
                } else if (paymentMethod === 'cash') {
                    window.open('/payment/cash', '_blank');
                } else if (paymentMethod === 'giftcard') {
                    setShowGiftcard(true);
                } else if (paymentMethod === 'split') {
                    setShowSplit(true);
                }
                }}
                >
                Confirm Payment
                </Button>
            </DialogActions>
            {showGiftcard && (
            <DialogContent>
                <TextField
                fullWidth
                label="Gift card code"
                placeholder="Enter gift card number"
                size="small"
                />
            </DialogContent>
            )}

            {showSplit && (
            <DialogContent>
                <TextField
                fullWidth
                label="Cash amount"
                type="number"
                size="small"
                sx={{ mb: 1 }}
                />
                <TextField
                fullWidth
                label="Card amount"
                type="number"
                size="small"
                />
            </DialogContent>
            )}
            
        </Dialog>
        
    );
};


export default PaymentDialog;
