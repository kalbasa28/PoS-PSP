import { useEffect, useState, useMemo } from 'react';
import { loadStripe } from "@stripe/stripe-js";
import {
    Dialog,
    DialogContent,
    DialogActions,
    Button,
    Box,
    TextField,
    Typography,
    Stack,
    Divider,
    ToggleButton,
    ToggleButtonGroup,
    Paper,
    InputAdornment,
    Alert,
    IconButton,
    CircularProgress
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import CreditCardIcon from '@mui/icons-material/CreditCard';
import LocalAtmIcon from '@mui/icons-material/LocalAtm';
import CardGiftcardIcon from '@mui/icons-material/CardGiftcard';
import { getOrderReservationManagementSystemAPI, PaymentMethod } from '../../api/generated';
import type { Order } from '../../api/generated';
import {
    calculateSubtotalFromOrder,
    calculateDiscountFromOrder,
    calculateTaxFromOrder
} from '../../utils/orderCalculations';
import { Elements, PaymentElement, useStripe, useElements } from '@stripe/react-stripe-js';

interface PaymentDialogProps {
    open: boolean;
    order: Order | null;
    onClose: () => void;
}

// Load Stripe with key from environment variables
const stripePromise = loadStripe(import.meta.env.STRIPE_PUBLIC_KEY);

const PaymentDialog = ({ open, order, onClose }: PaymentDialogProps) => {
    const [paymentMethod, setPaymentMethod] = useState<'card' | 'cash' | 'giftcard'>('card');
    const [tipType, setTipType] = useState<number | 'custom'>(21); // Default to 21%
    const [customTip, setCustomTip] = useState('');
    const [giftCardCode, setGiftCardCode] = useState('');

    // UI State
    const [loadingPayment, setLoadingPayment] = useState(false);
    const [showSuccessPopup, setShowSuccessPopup] = useState(false);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    // Data State
    const [localPaid, setLocalPaid] = useState<number>(0);
    const [confirmedTip, setConfirmedTip] = useState<number>(0);
    const [clientSecret, setClientSecret] = useState<string | null>(null);

    // Memoize API client to prevent stable dependency issues in useEffect
    const api = useMemo(() => getOrderReservationManagementSystemAPI(), []);

    // Derived values
    const subtotal = calculateSubtotalFromOrder(order);
    const discount = calculateDiscountFromOrder(order);
    const tax = calculateTaxFromOrder(order);
    const baseAmount = subtotal - discount;

    const currentTipAmount = tipType === 'custom'
        ? Number(customTip || 0)
        : Number(((baseAmount * (tipType as number)) / 100).toFixed(2));

    const totalDue = baseAmount + confirmedTip + tax;
    const remainingDue = Number((totalDue - localPaid).toFixed(2));

    useEffect(() => {
        if (order) {
            setLocalPaid(Number(order.totalPaid ?? 0));
            setConfirmedTip(Number(order.tips ?? 0));
            // Reset state on new order open
            setPaymentMethod('card');
            setTipType(21);
            setCustomTip('');
            setGiftCardCode('');
            setErrorMsg(null);
            setClientSecret(null);
        }
    }, [order, open]);

    // Create Payment Intent when order or total due changes
    useEffect(() => {
        const setupPaymentIntent = async () => {
            if (!order || remainingDue <= 0 || !open) return;
            try {
                // Stripe expects amount in cents
                const amountInCents = Math.round(remainingDue * 100);
                if (amountInCents <= 0) return;

                const resp = await api.createPaymentIntent({ amount: amountInCents, currency: 'usd' });
                if (resp.data.clientSecret !== undefined)
                    setClientSecret(resp.data.clientSecret);
            } catch (err) {
                console.error("Failed to create PaymentIntent:", err);
            }
        };

        // Debounce slightly or just run? React 18 handles strict mode double evoke well enough usually.
        // We only regenerate if remainingDue changes significantly or order changes.
        // If user changes tip, 'confirmedTip' updates after they click update, changing 'remainingDue'.
        // So this will trigger a new intent for the new amount.
        setupPaymentIntent();
    }, [order?.id, remainingDue, api, open]);


    const handleConfirmTip = async () => {
        if (!order?.id) return;
        try {
            await api.updateOrder(order.id, { tips: currentTipAmount });
            setConfirmedTip(currentTipAmount);
            // Tip update changes remainingDue, triggering useEffect to get new clientSecret
        } catch (error) {
            console.error('Failed to confirm tip:', error);
            setErrorMsg('Failed to update tip.');
        }
    };

    const processPayment = async (amount: number, method: PaymentMethod) => {
        if (!order?.id) return;
        setLoadingPayment(true);
        setErrorMsg(null);
        try {
            await api.createPayment(order.id, {
                amount: amount,
                paymentMethod: method,
                currency: 'USD',
                paymentToken: null,
            });
            setLocalPaid(prev => Number((prev + amount).toFixed(2)));
            setShowSuccessPopup(true);
        } catch (error) {
            console.error('Payment failed:', error);
            setErrorMsg('Payment failed. Please try again.');
        } finally {
            setLoadingPayment(false);
        }
    };

    const handleSubmit = () => {
        if (paymentMethod === 'giftcard') {
            if (giftCardCode.trim() !== 'FreeBird') {
                setErrorMsg('Invalid Gift Card Code');
                return;
            }
            processPayment(remainingDue, PaymentMethod.GiftCard);
        } else if (paymentMethod === 'cash') {
            processPayment(remainingDue, PaymentMethod.Cash);
        }
        // Card payment handled by StripePaymentSection
    };

    // Payment Method Selection Card
    const MethodCard = ({ value, label, icon: Icon }: { value: string, label: string, icon: any }) => (
        <Paper
            variant="outlined"
            sx={{
                p: 2,
                cursor: 'pointer',
                border: paymentMethod === value ? '2px solid' : '1px solid',
                borderColor: paymentMethod === value ? 'primary.main' : 'divider',
                bgcolor: paymentMethod === value ? 'primary.soft' : 'background.paper',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 1,
                transition: 'all 0.2s',
                '&:hover': { borderColor: 'primary.main', bgcolor: 'action.hover' },
                flex: 1
            }}
            onClick={() => setPaymentMethod(value as any)}
        >
            <Icon color={paymentMethod === value ? 'primary' : 'action'} fontSize="large" />
            <Typography variant="body2" fontWeight={600} color={paymentMethod === value ? 'primary' : 'text.primary'}>
                {label}
            </Typography>
        </Paper>
    );

    return (
        <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth PaperProps={{ sx: { borderRadius: 2, overflow: 'hidden' } }}>
            {/* Header */}
            <Box sx={{ p: 3, bgcolor: 'primary.main', color: 'primary.contrastText', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Box>
                    <Typography variant="h5" fontWeight={700}>Payment</Typography>
                    <Typography variant="body2" sx={{ opacity: 0.9 }}>
                        Order #{order?.id.slice(0, 8)} • Table {order?.table || 'N/A'}
                    </Typography>
                </Box>
                <IconButton onClick={onClose} sx={{ color: 'white' }}>
                    <CloseIcon />
                </IconButton>
            </Box>

            <DialogContent sx={{ p: 0, display: 'flex', height: 600 }}>
                {/* Left Side: Receipt Details */}
                <Box sx={{ width: '40%', bgcolor: 'grey.50', p: 3, borderRight: '1px solid', borderColor: 'divider', overflowY: 'auto' }}>
                    <Typography variant="subtitle1" fontWeight={700} gutterBottom>Order Summary</Typography>

                    <Stack spacing={2} sx={{ mb: 3 }}>
                        {order?.orderItems?.map((item) => (
                            <Box key={item.id} sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                                <Box>
                                    <Typography variant="body2" fontWeight={500}>{item.productName}</Typography>
                                    <Typography variant="caption" color="text.secondary">{item.quantity} x ${Number(item.unitPrice).toFixed(2)}</Typography>
                                </Box>
                                <Typography variant="body2">${(Number(item.unitPrice) * item.quantity).toFixed(2)}</Typography>
                            </Box>
                        ))}
                    </Stack>

                    <Divider sx={{ my: 2 }} />

                    <Stack spacing={1}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary">Subtotal</Typography>
                            <Typography variant="body2">${subtotal.toFixed(2)}</Typography>
                        </Box>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary">Discount</Typography>
                            <Typography variant="body2" color="error.main">-${discount.toFixed(2)}</Typography>
                        </Box>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary">Tax</Typography>
                            <Typography variant="body2">${tax.toFixed(2)}</Typography>
                        </Box>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                            <Typography variant="body2" color="text.secondary">Tip</Typography>
                            <Typography variant="body2">${confirmedTip.toFixed(2)}</Typography>
                        </Box>
                        <Divider />
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1 }}>
                            <Typography variant="h6" fontWeight={700}>Total Due</Typography>
                            <Typography variant="h6" fontWeight={700} color="primary.main">${remainingDue.toFixed(2)}</Typography>
                        </Box>
                    </Stack>
                </Box>

                {/* Right Side: Payment Actions */}
                <Box sx={{ flex: 1, p: 3, display: 'flex', flexDirection: 'column', overflowY: 'auto' }}>

                    {/* Tip Selection */}
                    <Box sx={{ mb: 4 }}>
                        <Typography variant="subtitle2" gutterBottom fontWeight={600}>Add Tip</Typography>
                        <Stack direction="row" spacing={1} sx={{ mb: 2 }}>
                            <ToggleButtonGroup
                                value={tipType}
                                exclusive
                                onChange={(_, val) => val && setTipType(val)}
                                fullWidth
                                size="small"
                            >
                                <ToggleButton value={5}>5%</ToggleButton>
                                <ToggleButton value={10}>10%</ToggleButton>
                                <ToggleButton value={21}>21%</ToggleButton>
                                <ToggleButton value="custom">Custom</ToggleButton>
                            </ToggleButtonGroup>
                        </Stack>

                        {tipType === 'custom' && (
                            <TextField
                                label="Custom Tip Amount"
                                type="number"
                                fullWidth
                                size="small"
                                value={customTip}
                                onChange={(e) => setCustomTip(e.target.value)}
                                InputProps={{ startAdornment: <InputAdornment position="start">$</InputAdornment> }}
                                sx={{ mb: 1 }}
                            />
                        )}

                        {(currentTipAmount > 0 && currentTipAmount !== confirmedTip) && (
                            <Button variant="outlined" size="small" fullWidth onClick={handleConfirmTip} sx={{ mt: 1 }}>
                                Update Tip to ${currentTipAmount.toFixed(2)}
                            </Button>
                        )}
                    </Box>

                    {/* Payment Method */}
                    <Box sx={{ mb: 4, flex: 1 }}>
                        <Typography variant="subtitle2" gutterBottom fontWeight={600}>Payment Method</Typography>
                        <Stack direction="row" spacing={2} sx={{ mb: 3 }}>
                            <MethodCard value="card" label="Card" icon={CreditCardIcon} />
                            <MethodCard value="cash" label="Cash" icon={LocalAtmIcon} />
                            <MethodCard value="giftcard" label="Gift Card" icon={CardGiftcardIcon} />
                        </Stack>

                        {/* Method Specific Inputs */}
                        {paymentMethod === 'giftcard' && (
                            <TextField
                                fullWidth
                                label="Gift Card Code"
                                value={giftCardCode}
                                onChange={(e) => setGiftCardCode(e.target.value)}
                                placeholder="Scan or enter code"
                            />
                        )}

                        {paymentMethod === 'card' && clientSecret && (
                            <Elements key={clientSecret} stripe={stripePromise} options={{ clientSecret }}>
                                <StripePaymentSection
                                    amount={remainingDue}
                                    order={order}
                                    onSuccess={() => setShowSuccessPopup(true)}
                                    onError={(msg) => setErrorMsg(msg)}
                                    api={api}
                                />
                            </Elements>

                        )}
                        {paymentMethod === 'card' && !clientSecret && remainingDue > 0 && (
                            <Box sx={{ display: 'flex', justifyContent: 'center', p: 2 }}>
                                <CircularProgress size={24} />
                            </Box>
                        )}
                    </Box>

                    {errorMsg && (
                        <Alert severity="error" sx={{ mb: 2 }}>{errorMsg}</Alert>
                    )}

                    {/* Default Pay Button for Non-Stripe Methods */}
                    {paymentMethod !== 'card' && (
                        <Button
                            variant="contained"
                            size="large"
                            fullWidth
                            disabled={loadingPayment || (remainingDue <= 0 && !showSuccessPopup)}
                            onClick={handleSubmit}
                            sx={{ py: 1.5, fontSize: '1.1rem', fontWeight: 600 }}
                        >
                            {loadingPayment ? 'Processing...' : `Pay $${remainingDue.toFixed(2)}`}
                        </Button>
                    )}
                </Box>
            </DialogContent>

            {/* Success Dialog */}
            <Dialog open={showSuccessPopup} maxWidth="xs" fullWidth>
                <DialogContent sx={{ textAlign: 'center', py: 4 }}>
                    <Typography variant="h5" gutterBottom color="success.main">Payment Successful</Typography>
                    <Typography color="text.secondary">Transaction completed.</Typography>
                </DialogContent>
                <DialogActions sx={{ justifyContent: 'center', pb: 3 }}>
                    {remainingDue <= 0.01 ? (
                        <Button variant="contained" onClick={() => { setShowSuccessPopup(false); onClose(); }}>Close & Finish</Button>
                    ) : (
                        <Button variant="outlined" onClick={() => setShowSuccessPopup(false)}>Make Another Payment</Button>
                    )}
                </DialogActions>
            </Dialog>
        </Dialog>
    );
};

// Sub-component for Stripe to use 'useStripe' hook context
const StripePaymentSection = ({
    amount,
    order,
    onSuccess,
    onError,
    api
}: {
    amount: number,
    order: Order | null,
    onSuccess: () => void,
    onError: (msg: string) => void,
    api: any
}) => {
    const stripe = useStripe();
    const elements = useElements();
    const [processing, setProcessing] = useState(false);
    const [isReady, setIsReady] = useState(false);

    const handleSubmit = async () => {
        if (!stripe || !elements || !order) return;
        setProcessing(true);
        onError(''); // Clear prev errors

        try {
            const { error, paymentIntent } = await stripe.confirmPayment({
                elements,
                redirect: 'if_required',
            });

            if (error) {
                console.error("Stripe confirm error:", error);
                onError(error.message ?? 'Payment failed');
                return;
            }

            if (paymentIntent?.status === 'succeeded') {
                // Record payment in backend
                // Ensure amount is exactly what was intended, rounded to 2 decimals
                const validAmount = Number(amount.toFixed(2));

                await api.createPayment(order.id!, {
                    amount: validAmount,
                    paymentMethod: PaymentMethod.PaymentCard,
                    currency: 'USD',
                    paymentToken: paymentIntent.id,
                });
                onSuccess();
            }
        } catch (err: any) {
            console.error("Payment exception:", err);
            // Show more detailed error from backend if available
            const msg = err.response?.data?.error || err.message || 'Unexpected payment error';
            onError(msg);
        } finally {
            setProcessing(false);
        }
    };

    return (
        <Box>
            <Box sx={{ mb: 2, p: 2, border: '1px solid', borderColor: 'divider', borderRadius: 1 }}>
                <PaymentElement onReady={() => setIsReady(true)} />
            </Box>
            <Button
                variant="contained"
                size="large"
                fullWidth
                disabled={!stripe || !elements || !isReady || processing || amount <= 0}
                onClick={handleSubmit}
                sx={{ py: 1.5, fontSize: '1.1rem', fontWeight: 600 }}
            >
                {processing ? 'Processing...' : `Pay $${amount.toFixed(2)} with Card`}
            </Button>
        </Box>
    );
};

export default PaymentDialog;

