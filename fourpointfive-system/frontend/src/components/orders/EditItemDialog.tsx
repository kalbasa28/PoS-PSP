import { useState, useEffect } from 'react';
import type { Tax } from '../../api/types';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Box,
  Autocomplete,
} from '@mui/material';


interface LocalOrderItem {
  id?: string;
  productName: string;
  quantity: number;
  unitPrice: number;
  discountCode: string;
  appliedTaxes: Tax[];
  quantity_usable?: number;
}


interface EditItemDialogProps {
  open: boolean;
  item: LocalOrderItem | null;
  taxes: Tax[];
  onClose: () => void;
  onSave: (updates: Partial<LocalOrderItem>) => void;
  loadTaxes: () => void;
}

const EditItemDialog = ({ open, item, taxes, onClose, onSave }: EditItemDialogProps) => {
  const [quantity, setQuantity] = useState<string>('1');
  const [discountCode, setDiscountCode] = useState<string>('0');
  const [selectedTaxes, setSelectedTaxes] = useState<Tax[]>([]);

  useEffect(() => {
    if (item) {
      setQuantity(String(item.quantity ?? 1));
      setDiscountCode(String(item.discountCode ?? ''));
      setSelectedTaxes(item.appliedTaxes || [])
    }
  }, [item, setSelectedTaxes]);

  const maxQuantity = Number.isFinite(item?.quantity_usable) && item?.quantity_usable !== undefined ? item.quantity_usable : undefined;
  const quantityValid = quantity !== '' && !isNaN(Number(quantity)) && Number(quantity) >= 1 && (maxQuantity === undefined || Number(quantity) <= maxQuantity);

  const handleSave = () => {
    if (!quantityValid) return;
    onSave({
      quantity: Number(quantity),
      discountCode: discountCode,
      appliedTaxes: selectedTaxes,
    });
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="xs" fullWidth>
      <DialogTitle>Edit Item</DialogTitle>
      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
          <TextField
            label="Quantity"
            type="number"
            variant="filled"
            size="small"
            value={quantity}
            onChange={e => {
              let v = e.target.value.replace(/^0+/, '');
              if (!/^[0-9]*$/.test(v)) return;
              let n = v === '' ? '' : Number(v);
              if (n === '') {
                setQuantity('');
                return;
              }
              if (typeof n === 'number' && n < 1) n = 1;
              if (maxQuantity !== undefined && typeof n === 'number' && n > maxQuantity) n = maxQuantity;
              setQuantity(String(n));
            }}
            onBlur={e => {
              let v = e.target.value;
              if (v === '' || isNaN(Number(v)) || Number(v) < 1) setQuantity('1');
              else if (maxQuantity !== undefined && Number(v) > maxQuantity) setQuantity(String(maxQuantity));
            }}
            inputProps={{
              min: 1,
              max: maxQuantity,
              style: { textAlign: 'right' },
              pattern: '[0-9]*',
              inputMode: 'numeric',
              onWheel: (e: any) => e.target.blur(),
              onKeyDown: (e: any) => {
                if (e.key === 'ArrowUp' && maxQuantity !== undefined && Number(quantity) >= maxQuantity) {
                  e.preventDefault();
                }
              },
            }}
            error={!quantityValid}
            helperText={
              !quantityValid && maxQuantity !== undefined
                ? `Max available: ${maxQuantity}`
                : ''
            }
            fullWidth
          />
          <TextField
            label="Discount code"
            variant="filled"
            size="small"
            value={discountCode}
            onChange={e => setDiscountCode(e.target.value.toUpperCase())}
            inputProps={{ min: 0, max: 100, style: { textAlign: 'right' } }}
            fullWidth
          />

          <Autocomplete
            multiple
            options={taxes}
            getOptionLabel={(option) => `${option.name} (${option.rate}%)`}
            value={selectedTaxes}
            onChange={(event, newValue) => setSelectedTaxes(newValue)}
            renderInput={(params) => (
              <TextField {...params} variant="filled" size="small" label="Applied Taxes" />
            )}
            slotProps={{
              chip: {
                sx: {
                  fontSize: 12,
                  backgroundColor: '#e0e0e0',
                },
              },
            }}
          />
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button
          onClick={handleSave}
          disabled={
            !quantityValid ||
            Number(quantity) < 1 ||
            Number(quantity) > (item?.quantity_usable ?? Infinity)
          }
          variant="contained"
          color="primary"
        >
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default EditItemDialog;
