import { useEffect, useState } from 'react';
import {
    Dialog,
    DialogTitle,
    DialogContent,
    DialogActions,
    Button,
    Box,
    TextField,
    Radio,
    RadioGroup,
    FormControlLabel,
    FormControl,
} from '@mui/material';
import type { Order } from '../../api/generated';
import {
    calculateSubtotalFromOrder,
    calculateDiscountFromOrder,
    calculateTaxFromOrder,
    calculateTotalFromOrder
} from '../../utils/orderCalculations';
import { getOrderReservationManagementSystemAPI, PaymentMethod } from '../../api/generated';
import { useNavigate } from 'react-router-dom';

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
    const [showSuccessPopup, setShowSuccessPopup] = useState(false);
    const [alertPopup, setAlertPopup] = useState(false);
    const [splitPayment, setSplitPayment] = useState(false);
    const [giftCardCode, setGiftCardCode] = useState('');
    const [confirmedTip, setConfirmedTip] = useState<number>(0);
    const [splitAmount, setSplitAmount] = useState('');
    const [splitMethod, setSplitMethod] = useState<'card' | 'cash'>('card');
    const [localPaid, setLocalPaid] = useState<number>(0);
    const api = getOrderReservationManagementSystemAPI();
    const navigate = useNavigate();
    const subtotal = calculateSubtotalFromOrder(order);
    const discount = calculateDiscountFromOrder(order);
    const tax = calculateTaxFromOrder(order);
    const baseAmount = subtotal - discount;

    const draftTip =
        tipAmount === 999
            ? Number(customTip || 0)
            : Number(((baseAmount * tipAmount) / 100).toFixed(2));


    const totalDue = baseAmount + confirmedTip + tax;

    useEffect(() => {
        setShowSplit(paymentMethod === 'split');
        setShowGiftcard(paymentMethod === 'giftcard');
    }, [paymentMethod]);
    useEffect(() => {
        if (order) {
            setLocalPaid(Number(order.totalPaid ?? 0));
            setConfirmedTip(Number(order.tips ?? 0));
        }
    }, [order, open]);


    const handlePayment = async (toBePaid: number, paymentMethodPassed: PaymentMethod) => {
        toBePaid = Number(toBePaid.toFixed(2));
        if (!order?.id) return;
        let paymentMethodGot = paymentMethodPassed;

        setLoadingPayment(true);
        try {
            await api.createPayment(order.id, {
                amount: toBePaid,                       // <--- Very bad no tax in GET /orders/{orderid} :(
                paymentMethod: paymentMethodGot,
                currency: 'USD',
                paymentToken: null,
            });
            setLocalPaid(prev => Number((prev + toBePaid).toFixed(2)));
            setShowSuccessPopup(true);
        } catch (error) {
            console.error('Payment failed:', error);
        } finally {
            setLoadingPayment(false);
        }
    };
    const handleGiftCardPayment = async (toBePaid: number) => {
        if (!order?.id) return;
        toBePaid = Number(toBePaid.toFixed(2));
        if (giftCardCode.trim() !== 'FreeBird') {
            setAlertPopup(true);
            return;
        }
        handlePayment(toBePaid, PaymentMethod.GiftCard);
    };

    const handleSplitPayment = async () => {
        if (!order?.id) return;
        if (splitMethod === 'card') {
            await handlePayment(Number(splitAmount), PaymentMethod.PaymentCard);
        } else {
            await handlePayment(Number(splitAmount), PaymentMethod.Cash);
        }
    };

    return (
        <Dialog
            open={open}
            onClose={onClose}
            fullWidth
            maxWidth="sm"
            BackdropProps={{ sx: { backdropFilter: 'blur(4px)' } }}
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
                        style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}
                    >
                        <span>{item.productName}</span>
                        <span>
                            {item.quantity}×
                            {item.unitPrice !== undefined ? Number(item.unitPrice).toFixed(2) : '0.00'}$
                        </span>
                    </div>
                ))}

                <hr />

                <div style={{ display: 'grid', gridTemplateColumns: '1fr auto', rowGap: 4 }}>
                    <span>Subtotal</span>
                    <span>{subtotal.toFixed(2)}$</span>

                    <span>Discount</span>
                    <span>-{discount.toFixed(2)}$</span>

                    <span>Tax</span>
                    <span>{tax.toFixed(2)}$</span>

                    <div style={{ gridColumn: '1 / -1' }}>
                        <hr />
                    </div>

                    <span>Added tip</span>
                    <span>{confirmedTip.toFixed(2)}$</span>

                    <span>Already paid</span>
                    <span>{localPaid.toFixed(2)}$</span>

                    <strong>Remaining</strong>
                    <strong>
                        {(totalDue - tax - localPaid).toFixed(2)}$
                    </strong>

                </div>

                <hr />

                <FormControl>
                    Select tip amount:
                    <RadioGroup
                        row
                        value={tipAmount}
                        onChange={(e) => setTipAmount(Number(e.target.value) as 5 | 10 | 21 | 999)}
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
                            InputProps={{ endAdornment: <span>$</span> }}
                            sx={{ mt: 1, width: 140 }}
                        />
                    )}

                    <Button
                        variant="contained"
                        color="primary"
                        sx={{ mt: 2 }}
                        onClick={async () => {
                            if (!order?.id) return;

                            const tipToConfirm = Number(draftTip.toFixed(2));

                            try {
                                await api.updateOrder(order.id, { tips: tipToConfirm });
                                setConfirmedTip(tipToConfirm);
                                console.log('Tip confirmed!');
                            } catch (error) {
                                console.error('Failed to confirm tip:', error);
                            }
                        }}
                    >
                        Confirm Tip
                    </Button>
                </FormControl>


                <hr />

                <FormControl>
                    Payment method:
                    <RadioGroup
                        row
                        value={paymentMethod}
                        onChange={(e) =>
                            setPaymentMethod(e.target.value as 'card' | 'cash' | 'giftcard' | 'split')
                        }
                    >
                        <FormControlLabel
                            value="card"
                            control={<Radio />}
                            label="Card"
                            disabled={splitPayment}
                        />

                        <FormControlLabel
                            value="cash"
                            control={<Radio />}
                            label="Cash"
                            disabled={splitPayment}
                        />

                        <FormControlLabel
                            value="giftcard"
                            control={<Radio />}
                            label="Giftcard"
                            disabled={splitPayment}
                        />

                        <FormControlLabel
                            value="split"
                            control={<Radio />}
                            label="Split"
                            disabled={splitPayment}
                        />
                    </RadioGroup>
                </FormControl>
            </DialogContent>

            <DialogActions>
                <Button onClick={onClose}>Close</Button>
                <Button
                    variant="contained"
                    color="primary"
                    disabled={loadingPayment}
                    onClick={() => {
                        setShowSplit(false);
                        setShowGiftcard(false);

                        if (paymentMethod === 'card') {
                            handlePayment(calculateTotalFromOrder(order), PaymentMethod.PaymentCard);
                        } else if (paymentMethod === 'cash') {
                            handlePayment(calculateTotalFromOrder(order), PaymentMethod.Cash);      // <--- treat cash same as card for now
                        } else if (paymentMethod === 'giftcard') {
                            setShowGiftcard(true);
                            handleGiftCardPayment(calculateTotalFromOrder(order));
                        } else if (paymentMethod === 'split') {
                            setShowSplit(true);
                            setSplitPayment(true);
                            handleSplitPayment();
                        }
                    }}
                >
                    {loadingPayment ? 'Processing...' : 'Confirm Payment'}
                </Button>
            </DialogActions>

            {showGiftcard && (
                <DialogContent>
                    <TextField
                        fullWidth
                        label="Gift card code"
                        placeholder="Enter gift card number"
                        size="small"
                        value={giftCardCode}
                        onChange={(e) => setGiftCardCode(e.target.value)}
                    />
                </DialogContent>
            )}


            {showSplit && (
                <DialogContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                        <TextField
                            label="Amount to pay"
                            type="number"
                            size="small"
                            value={splitAmount}
                            onChange={(e) => setSplitAmount(e.target.value)}
                            sx={{ flex: 1 }}
                        />
                        <FormControl component="fieldset" size="small">
                            <RadioGroup
                                row
                                value={splitMethod}
                                onChange={(e) => setSplitMethod(e.target.value as 'card' | 'cash')}
                            >
                                <FormControlLabel value="card" control={<Radio />} label="Card" />
                                <FormControlLabel value="cash" control={<Radio />} label="Cash" />
                            </RadioGroup>
                        </FormControl>
                    </Box>
                </DialogContent>
            )}

            <Dialog
                open={showSuccessPopup}
                onClose={() => setShowSuccessPopup(false)}
                fullWidth
                maxWidth="xs"
            >
                <DialogTitle>Payment Successful</DialogTitle>
                <DialogContent>
                    <div style={{ textAlign: 'center', padding: '20px' }}>
                        Your payment was processed successfully.
                    </div>
                </DialogContent>
                <DialogActions>
                    <Button
                        variant="contained"
                        color="primary"
                        onClick={() => {
                            setShowSuccessPopup(false);
                        }}
                        disabled={Number((totalDue - tax - localPaid).toFixed(2)) === 0}
                    >
                        Back
                    </Button>
                    <Button
                        variant="contained"
                        color="primary"
                        onClick={() => {
                            setShowSuccessPopup(false);
                            navigate('/orders');                // <--- epic fail, doesnt work
                        }}
                    >
                        Go to Orders
                    </Button>
                </DialogActions>
            </Dialog>

            <Dialog
                open={alertPopup}
                onClose={() => setAlertPopup(false)}
                fullWidth
                maxWidth="xs"
            >
                <DialogTitle>Incorrect code</DialogTitle>
                <DialogContent>
                    <div style={{ textAlign: 'center', padding: '20px' }}>
                        Incorrect gift card code entered. Please try again.
                    </div>
                </DialogContent>
                <DialogActions>
                    <Button
                        variant="contained"
                        color="primary"
                        onClick={() => {
                            setAlertPopup(false);
                        }}
                    >
                        Back
                    </Button>
                </DialogActions>
            </Dialog>
        </Dialog>
    );
};

export default PaymentDialog;
