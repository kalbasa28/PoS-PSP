import { useState } from 'react';
import { Box, Typography, Button, CircularProgress } from '@mui/material';
import type { Order } from '../../api/generated';
import OrderHistoryDialog from './OrderHistoryDialog';

interface CurrentOrdersSidebarProps {
  orders: Order[];
  selectedOrder: Order | null;
  onSelectOrder: (order: Order) => void;
  loading: boolean;
}

const CurrentOrdersSidebar = ({
  orders,
  selectedOrder,
  onSelectOrder,
  loading,
}: CurrentOrdersSidebarProps) => {
  const [historyOpen, setHistoryOpen] = useState(false);

  return (
    <Box
      sx={{
        bgcolor: '#d9d9d9',
        border: '1px solid #aaa',
        borderRadius: '6px',
        padding: '16px',
        display: 'flex',
        flexDirection: 'column',
        minHeight: '740px',
      }}
    >
      <Typography
        sx={{
          fontSize: '18px',
          margin: '4px 0 16px',
          fontWeight: 600,
          color: '#222',
        }}
      >
        Current Orders
      </Typography>

      {loading ? (
        <Box display="flex" justifyContent="center" py={4}>
          <CircularProgress size={24} />
        </Box>
      ) : (
        <>
          {orders.map((order) => {
            const itemCount = order.orderItems?.length || 0;
            const total = order.totalDue?.toFixed(2) || '0.00';
            const tableInfo = order.table ? `Table ${order.table}` : 'No table';
            const isSelected = selectedOrder?.id === order.id;

            return (
              <Box
                key={order.id}
                sx={{
                  bgcolor: isSelected ? '#a0a0a0' : '#bfbfbf',
                  border: '1px solid #aaa',
                  borderRadius: '6px',
                  padding: '12px',
                  marginBottom: '12px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '8px',
                }}
              >
                <Typography sx={{ fontSize: '14px', color: '#222' }}>
                  {tableInfo} — {itemCount} Items — {total}
                </Typography>
                <Button
                  onClick={() => onSelectOrder(order)}
                  sx={{
                    padding: '6px 10px',
                    fontSize: '13px',
                    border: '1px solid #aaa',
                    background: '#b0b0b0',
                    color: '#111',
                    borderRadius: '6px',
                    textTransform: 'none',
                    '&:hover': {
                      background: '#a0a0a0',
                    },
                  }}
                >
                  Modify Order
                </Button>
              </Box>
            );
          })}
        </>
      )}

      <Box
        sx={{
          marginTop: 'auto',
          display: 'flex',
          justifyContent: 'center',
          paddingTop: '12px',
        }}
      >
        <Button
          onClick={() => setHistoryOpen(true)}
          sx={{
            border: '1px solid #aaa',
            background: '#8a8a8a',
            color: '#fff',
            padding: '10px 16px',
            fontSize: '14px',
            borderRadius: '6px',
            textTransform: 'none',
            '&:hover': {
              background: '#7a7a7a',
            },
          }}
        >
          Order history
        </Button>
      </Box>

      <OrderHistoryDialog open={historyOpen} onClose={() => setHistoryOpen(false)} />
    </Box>
  );
};

export default CurrentOrdersSidebar;
