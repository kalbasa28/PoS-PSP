import type { Tax } from '../../api/generated';
import { Box, IconButton } from '@mui/material';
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

const getTaxPercentage = (taxes: Tax[]) =>
{
  let totalTaxPercentage = 0;
  taxes.forEach(tax => {
    totalTaxPercentage += Number(tax.rate);
  });
  return totalTaxPercentage;
}


const ItemsTable = ({ items, onEditItem, onDeleteItem, disableActions }: ItemsTableProps) => {
  return (
    <Box
      sx={{
        background: '#fff',
        border: '1px solid #aaa',
        borderRadius: '6px',
        overflow: 'hidden',
      }}
    >
      <table
        style={{
          width: '100%',
          borderCollapse: 'collapse',
          fontSize: '14px',
        }}
      >
        <thead style={{ background: '#efefef', borderBottom: '1px solid #aaa' }}>
          <tr>
            <th
              style={{
                padding: '10px 12px',
                textAlign: 'left',
                color: '#666',
                fontWeight: 600,
                width: '50%',
              }}
            >
              Item name
            </th>
            <th
              style={{
                padding: '10px 12px',
                textAlign: 'left',
                color: '#666',
                fontWeight: 600,
                width: '12%',
              }}
            >
              Quantity
            </th>
            <th
              style={{
                padding: '10px 12px',
                textAlign: 'left',
                color: '#666',
                fontWeight: 600,
                width: '14%',
              }}
            >
              Unit price
            </th>
            <th
              style={{
                padding: '10px 12px',
                textAlign: 'left',
                color: '#666',
                fontWeight: 600,
                width: '12%',
              }}
            >
              Discount
            </th>
            <th
              style={{
                padding: '10px 12px',
                textAlign: 'left',
                color: '#666',
                fontWeight: 600,
                width: '10%',
              }}
            >
              Tax %
            </th>
            <th
              style={{
                padding: '10px 12px',
                textAlign: 'left',
                color: '#666',
                fontWeight: 600,
                width: '10%',
              }}
            >
              Line total
            </th>
            <th
              style={{
                padding: '10px 12px',
                textAlign: 'left',
                color: '#666',
                fontWeight: 600,
                width: '12%',
              }}
            >
              Actions
            </th>
          </tr>
        </thead>
        <tbody>
          {items.map((item, index) => (
            <tr key={index} style={{ borderBottom: '1px solid #e0e0e0' }}>
              <td style={{ padding: '10px 12px', color: '#222' }}>
                {item.productName}
              </td>
              <td style={{ padding: '10px 12px', color: '#222' }}>
                {item.quantity}
              </td>
              <td style={{ padding: '10px 12px', color: '#222' }}>
                {typeof item.unitPrice === 'number' && !isNaN(item.unitPrice)
                  ? item.unitPrice.toFixed(2)
                  : (typeof item.unitPrice === 'string' && !isNaN(Number(item.unitPrice)))
                  ? Number(item.unitPrice).toFixed(2)
                  : '0.00'}
              </td>
              <td style={{ padding: '10px 12px', color: '#222' }}>
                {item.discountCode}
              </td>
              <td style={{ padding: '10px 12px', color: '#222' }}>
                {getTaxPercentage(item.appliedTaxes).toFixed(2)}%
              </td>
              <td style={{ padding: '10px 12px', color: '#222' }}>
                {item.lineTotal}
              </td>
              <td style={{ padding: '10px 12px' }}>
                <Box sx={{ display: 'flex', gap: '8px' }}>
                  <IconButton
                    size="small"
                    onClick={() => onEditItem(index)}
                    disabled={disableActions}
                    sx={{
                      border: '1px solid #aaa',
                      background: disableActions ? '#e0e0e0' : '#f0f0f0',
                      color: '#111',
                      fontSize: '14px',
                      borderRadius: '4px',
                      padding: '6px 8px',
                      opacity: disableActions ? 0.5 : 1,
                      cursor: disableActions ? 'not-allowed' : 'pointer',
                      '&:hover': {
                        background: disableActions ? '#e0e0e0' : '#e0e0e0',
                      },
                    }}
                  >
                    <EditIcon fontSize="small" />
                  </IconButton>
                  <IconButton
                    size="small"
                    onClick={() => onDeleteItem(index)}
                    disabled={disableActions}
                    sx={{
                      border: '1px solid #aaa',
                      background: disableActions ? '#e0e0e0' : '#f0f0f0',
                      color: '#111',
                      fontSize: '14px',
                      borderRadius: '4px',
                      padding: '6px 8px',
                      opacity: disableActions ? 0.5 : 1,
                      cursor: disableActions ? 'not-allowed' : 'pointer',
                      '&:hover': {
                        background: disableActions ? '#e0e0e0' : '#e0e0e0',
                      },
                    }}
                  >
                    <CloseIcon fontSize="small" />
                  </IconButton>
                </Box>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </Box>
  );
};

export default ItemsTable;
