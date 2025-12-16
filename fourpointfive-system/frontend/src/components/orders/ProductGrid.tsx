import { useState, useEffect, useRef } from 'react';
import { Box, TextField, Typography, CircularProgress, InputAdornment } from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import ProductCard from './ProductCard';
import { getOrderReservationManagementSystemAPI } from '../../api/generated';
import type { AvailableItem } from '../../api/generated';

interface ProductGridProps {
    onItemClick: (item: AvailableItem) => void;
    disabled?: boolean;
}

const PAGE_SIZE = 20;

export default function ProductGrid({ onItemClick, disabled }: ProductGridProps) {
    const [items, setItems] = useState<AvailableItem[]>([]);
    const [loading, setLoading] = useState(false);
    const [searchTerm, setSearchTerm] = useState('');
    const [page, setPage] = useState(0);
    const [hasMore, setHasMore] = useState(true);

    const api = getOrderReservationManagementSystemAPI();
    const observerTarget = useRef<HTMLDivElement>(null);

    useEffect(() => {
        setPage(0);
        setItems([]);
        setHasMore(true);
    }, [searchTerm]);

    useEffect(() => {
        const fetchItems = async () => {
            if (!hasMore && page > 0) return;

            setLoading(true);
            try {
                const res = await api.listAvailableItems({
                    limit: PAGE_SIZE,
                    offset: page * PAGE_SIZE,
                    name: searchTerm
                });

                const newItems = res.data.items ?? [];
                setItems(prev => page === 0 ? newItems : [...prev, ...newItems]);
                setHasMore(newItems.length === PAGE_SIZE);
            } catch (error) {
                console.error("Failed to load items", error);
            } finally {
                setLoading(false);
            }
        };

        // Debounce search
        const timeoutId = setTimeout(() => {
            fetchItems();
        }, 300);

        return () => clearTimeout(timeoutId);
    }, [page, searchTerm, api]);

    // Infinite scroll
    useEffect(() => {
        const observer = new IntersectionObserver(
            entries => {
                if (entries[0].isIntersecting && hasMore && !loading) {
                    setPage(prev => prev + 1);
                }
            },
            { threshold: 1 }
        );

        if (observerTarget.current) {
            observer.observe(observerTarget.current);
        }

        return () => {
            if (observerTarget.current) {
                observer.unobserve(observerTarget.current);
            }
        };
    }, [hasMore, loading]);

    return (
        <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column', gap: 2 }}>
            <TextField
                fullWidth
                placeholder="Search products..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                InputProps={{
                    startAdornment: (
                        <InputAdornment position="start">
                            <SearchIcon color="action" />
                        </InputAdornment>
                    ),
                }}
                size="small"
                sx={{ bgcolor: 'white', borderRadius: 1 }}
            />

            <Box sx={{ flexGrow: 1, overflowY: 'auto', pr: 1 }}>
                {items.length === 0 && !loading ? (
                    <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
                        <Typography color="text.secondary">No products found.</Typography>
                    </Box>
                ) : (
                    <Box
                        sx={{
                            display: 'grid',
                            gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
                            gap: 2
                        }}
                    >
                        {items.map((item) => (
                            <ProductCard
                                key={item.id}
                                item={item}
                                onClick={onItemClick}
                                disabled={disabled}
                            />
                        ))}
                    </Box>
                )}

                {/* Loading Indicator / Sentinel */}
                <Box
                    ref={observerTarget}
                    sx={{ display: 'flex', justifyContent: 'center', p: 2, width: '100%' }}
                >
                    {loading && <CircularProgress size={24} />}
                </Box>
            </Box>
        </Box>
    );
}
