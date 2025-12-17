import { Box, Typography, Divider, Stack } from '@mui/material';

interface OrderSummaryProps {
  subtotal: number;
  discount: number;
  tax: number;
  tips?: number;
  paid?: number; // Optional in case needed
  total: number;
}

const SummaryRow = ({ label, value, isTotal = false, isDiscount = false }: { label: string; value: string; isTotal?: boolean; isDiscount?: boolean }) => (
  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
    <Typography variant={isTotal ? "h6" : "body2"} color={isTotal ? "text.primary" : "text.secondary"} fontWeight={isTotal ? 700 : 400}>
      {label}
    </Typography>
    <Typography variant={isTotal ? "h6" : "body2"} color={isDiscount ? "success.main" : (isTotal ? "text.primary" : "text.primary")} fontWeight={isTotal ? 700 : 500}>
      {value}
    </Typography>
  </Box>
);

const OrderSummary = ({ subtotal, discount, tax, tips, paid, total }: OrderSummaryProps) => {
  return (
    <Stack spacing={1.5} sx={{ width: '100%' }}>
      <SummaryRow label="Subtotal (tax incl.)" value={subtotal.toFixed(2)} />
      {discount > 0 && <SummaryRow label="Discount" value={`-$${discount.toFixed(2)}`} isDiscount />}
      <SummaryRow label="Tax" value={`(${tax.toFixed(2)})`} />

      {(tips !== undefined && tips > 0) && (
        <SummaryRow label="Tips" value={`${tips.toFixed(2)}`} />
      )}

      {(paid !== undefined && paid > 0) && (
        <SummaryRow label="Paid" value={`-${paid.toFixed(2)}`} />
      )}

      <Divider sx={{ my: 1 }} />

      <SummaryRow label="Total" value={`$${total.toFixed(2)}`} isTotal />
    </Stack>
  );
};

export default OrderSummary;
