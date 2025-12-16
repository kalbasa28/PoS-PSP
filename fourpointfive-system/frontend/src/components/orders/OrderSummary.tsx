import { Box, Typography } from '@mui/material';

interface OrderSummaryProps {
  subtotal: number;
  discount: number;
  tax: number;
  paid: number;
  total: number;
}

const OrderSummary = ({ subtotal, discount, tax, paid, total }: OrderSummaryProps) => {
  return (
    <Box
      sx={{
        width: '220px',
        marginLeft: 'auto',
        marginTop: '8px',
        background: '#fff',
        border: '1px solid #aaa',
        borderRadius: '6px',
        padding: '10px 12px',
      }}
    >
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          padding: '4px 0',
          color: '#222',
        }}
      >
        <Typography sx={{ fontSize: '14px' }}>Subtotal:</Typography>
        <Typography sx={{ fontSize: '14px' }}>{subtotal.toFixed(2)}</Typography>
      </Box>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          padding: '4px 0',
          color: '#222',
        }}
      >
        <Typography sx={{ fontSize: '14px' }}>Discount:</Typography>
        <Typography sx={{ fontSize: '14px' }}>-{discount.toFixed(2)}</Typography>
      </Box>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          padding: '4px 0',
          color: '#222',
        }}
      >
        <Typography sx={{ fontSize: '14px' }}>Tax:</Typography>
        <Typography sx={{ fontSize: '14px' }}>{tax.toFixed(2)}</Typography>
      </Box>
      {paid > 0 && (
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'space-between',
            padding: '4px 0',
            color: '#222',
          }}
        >
          <Typography sx={{ fontSize: '14px' }}>Paid:</Typography>
          <Typography sx={{ fontSize: '14px' }}>-{paid.toFixed(2)}</Typography>
        </Box>
      )}
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          padding: '4px 0',
          color: '#222',
          fontWeight: 700,
        }}
      >
        <Typography sx={{ fontSize: '14px', fontWeight: 700 }}>Total:</Typography>
        <Typography sx={{ fontSize: '14px', fontWeight: 700 }}>
          {total.toFixed(2)}
        </Typography>
      </Box>
    </Box>
  );
};

export default OrderSummary;
