import { useEffect, useState, useRef } from 'react';
import { TextField, CircularProgress, Autocomplete } from '@mui/material';
import { getOrderReservationManagementSystemAPI } from '../../api/generated';
import type { AvailableItem } from '../../api/generated';

interface ItemOption {
  id: string;
  product_name: string;
  unit_price: number;
  quantity_usable: number;
  unit: string;
}

interface ItemSelectorProps {
  value: ItemOption | null;
  onChange: (item: ItemOption | null) => void;
}

const PAGE_SIZE = 20;

export default function ItemSelector({ value, onChange }: ItemSelectorProps) {
  const [options, setOptions] = useState<ItemOption[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const api = getOrderReservationManagementSystemAPI();
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setOptions([]);
    setPage(0);
    setHasMore(true);
  }, [inputValue]);

  useEffect(() => {
    if (!hasMore && page > 0) return;
    setLoading(true);
    api.listAvailableItems({ limit: PAGE_SIZE, offset: page * PAGE_SIZE, name: inputValue })
      .then((res) => {
        const items: AvailableItem[] = res.data.items ?? [];
        // Map API AvailableItem to ItemOption
        const mapped = items.map((item) => ({
          id: item.id,
          product_name: item.productName,
          unit_price: item.unitPrice,
          quantity_usable: item.quantityUsable,
          unit: item.unit,
        }));
        setOptions((prev) => page === 0 ? mapped : [...prev, ...mapped]);
        setHasMore(mapped.length === PAGE_SIZE);
      })
      .finally(() => setLoading(false));
    // eslint-disable-next-line
  }, [page, inputValue]);

  const handleScroll = (event: React.SyntheticEvent) => {
    const listboxNode = event.currentTarget;
    if (
      listboxNode.scrollTop + listboxNode.clientHeight >=
      listboxNode.scrollHeight - 10 &&
      hasMore &&
      !loading
    ) {
      setPage((p) => p + 1);
    }
  };

  return (
    <Autocomplete
      value={value}
      onChange={(_, newValue) => onChange(newValue)}
      inputValue={inputValue}
      onInputChange={(_, newInputValue) => setInputValue(newInputValue)}
      options={options}
      getOptionLabel={(option) => option.product_name}
      isOptionEqualToValue={(option, v) => option.id === v.id}
      loading={loading}
      renderInput={(params) => (
        <TextField {...params} label="Item name" variant="outlined" size="small" InputProps={{
          ...params.InputProps,
          endAdornment: (
            <>
              {loading ? <CircularProgress color="inherit" size={16} /> : null}
              {params.InputProps.endAdornment}
            </>
          ),
        }} />
      )}
      renderOption={(props, option) => {
        // Extract key from props and pass it directly
        const { key, ...rest } = props;
        return (
          <li key={key} {...rest} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
            <span>{option.product_name}</span>
            <span style={{ color: '#888', fontSize: 13, marginLeft: 16 }}>Available: {option.quantity_usable}</span>
          </li>
        );
      }}
      ListboxProps={{ onScroll: handleScroll, ref: listRef }}
      filterOptions={(x) => x} // disable client filtering
    />
  );
}
