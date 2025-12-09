import { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Box,
} from '@mui/material';

interface LocalOrderItem {
  id?: string;
  productName: string;
  quantity: number;
  unitPrice: number;
  discount: number;
}

interface EditItemDialogProps {
  open: boolean;
  item: LocalOrderItem | null;
  onClose: () => void;
  onSave: (updates: Partial<LocalOrderItem>) => void;
}

const EditItemDialog = ({ open, item, onClose, onSave }: EditItemDialogProps) => {
  const [quantity, setQuantity] = useState(1);
  const [discount, setDiscount] = useState(0);

  useEffect(() => {
    if (item) {
      setQuantity(item.quantity);
      setDiscount(item.discount);
    }
  }, [item]);

  const handleSave = () => {
    onSave({ quantity, discount });
    onClose();
  };

  if (!item) return null;

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Edit Item: {item.productName}</DialogTitle>
      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 2 }}>
          <TextField
            label="Quantity"
            type="number"
            value={quantity}
            onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 1))}
            inputProps={{ min: 1 }}
            fullWidth
          />
          <FormControl fullWidth>
            <InputLabel>Discount</InputLabel>
            <Select value={discount} onChange={(e) => setDiscount(Number(e.target.value))} label="Discount">
              <MenuItem value={0}>0%</MenuItem>
              <MenuItem value={5}>5%</MenuItem>
              <MenuItem value={10}>10%</MenuItem>
              <MenuItem value={15}>15%</MenuItem>
              <MenuItem value={20}>20%</MenuItem>
              <MenuItem value={25}>25%</MenuItem>
            </Select>
          </FormControl>
          <TextField
            label="Unit Price"
            type="number"
            value={item.unitPrice.toFixed(2)}
            disabled
            fullWidth
          />
          <TextField
            label="Line Total"
            value={((quantity * item.unitPrice) * (1 - discount / 100)).toFixed(2)}
            disabled
            fullWidth
          />
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button onClick={handleSave} variant="contained">
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default EditItemDialog;
