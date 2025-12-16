import type { Tax } from '../../api/generated';
import { Box, IconButton, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Typography } from '@mui/material';
import EditIcon from '@mui/icons-material/Edit';
import CloseIcon from '@mui/icons-material/Close';

interface LocalOrderItem {
  id?: string;
  productName: string;
  quantity: number;
  unitPrice: number;
  discountCode: string;
  appliedTaxes: Tax[];
  lineTotal: number;
}

interface ItemsTableProps {
  items: LocalOrderItem[];
  onEditItem: (index: number) => void;
  onDeleteItem: (index: number) => void;
  disableActions?: boolean;
}

const getTaxPercentage = (taxes: Tax[]) => {
  let totalTaxPercentage = 0;
  if (!taxes) return 0;
  taxes.forEach(tax => {
    totalTaxPercentage += Number(tax.rate);
  });
  return totalTaxPercentage;
}


const ItemsTable = ({ items, onEditItem, onDeleteItem, disableActions }: ItemsTableProps) => {
  return (
    <TableContainer component={Box} sx={{ height: '100%', bgcolor: 'background.paper' }}>
      <Table stickyHeader size="small" sx={{
        '& .MuiTableCell-head': {
          bgcolor: 'background.paper',
          color: 'text.secondary',
          fontSize: '0.75rem',
          fontWeight: 700,
          textTransform: 'uppercase',
          letterSpacing: '0.5px',
          borderBottom: '1px solid',
          borderColor: 'divider'
        },
        '& .MuiTableCell-body': {
          fontSize: '0.875rem',
          borderBottom: '1px solid',
          borderColor: 'divider',
          color: 'text.primary'
        }
      }}>
        <TableHead>
          <TableRow>
            <TableCell sx={{ pl: 2, width: '40%' }}>Item</TableCell>
            <TableCell align="right" sx={{ width: '15%' }}>Qty</TableCell>
            <TableCell align="right" sx={{ width: '15%' }}>Price</TableCell>
            <TableCell align="right" sx={{ width: '15%' }}>Disc.</TableCell>
            <TableCell align="right" sx={{ width: '15%' }}>Tax</TableCell>
            <TableCell align="right" sx={{ width: '15%' }}>Total</TableCell>
            <TableCell align="center" sx={{ width: '15%', pr: 2 }}>Actions</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {items.map((item, index) => (
            <TableRow key={index} hover>
              <TableCell sx={{ pl: 2 }}>
                <Typography variant="body2" fontWeight={500}>
                  {item.productName}
                </Typography>
              </TableCell>
              <TableCell align="right">
                {item.quantity}
              </TableCell>
              <TableCell align="right">
                ${(Number(item.unitPrice) || 0).toFixed(2)}
              </TableCell>
              <TableCell align="right">
                {item.discountCode || '-'}
              </TableCell>
              <TableCell align="right">
                {getTaxPercentage(item.appliedTaxes).toFixed(0)}%
              </TableCell>
              <TableCell align="right">
                {item.lineTotal}
              </TableCell>
              <TableCell align="center" sx={{ pr: 2 }}>
                <Box sx={{ display: 'flex', justifyContent: 'center', gap: 1 }}>
                  <IconButton
                    size="small"
                    onClick={() => onEditItem(index)}
                    disabled={disableActions}
                    sx={{ color: 'primary.main', p: 0.5 }}
                  >
                    <EditIcon fontSize="small" />
                  </IconButton>
                  <IconButton
                    size="small"
                    onClick={() => onDeleteItem(index)}
                    disabled={disableActions}
                    sx={{ color: 'error.main', p: 0.5 }}
                  >
                    <CloseIcon fontSize="small" />
                  </IconButton>
                </Box>
              </TableCell>
            </TableRow>
          ))}
          {items.length === 0 && (
            <TableRow>
              <TableCell colSpan={6} align="center" sx={{ py: 4, color: 'text.secondary', borderBottom: 'none' }}>
                No items in order
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>
    </TableContainer>
  );
};

export default ItemsTable;
