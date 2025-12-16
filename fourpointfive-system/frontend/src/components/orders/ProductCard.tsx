import { Card, CardContent, Typography, CardActionArea, Box, Chip } from '@mui/material';
import type { AvailableItem } from '../../api/generated';

interface ProductCardProps {
    item: AvailableItem;
    onClick: (item: AvailableItem) => void;
    disabled?: boolean;
}

export default function ProductCard({ item, onClick, disabled }: ProductCardProps) {
    const isAvailable = (item.quantityUsable ?? 0) > 0;

    return (
        <Card
            elevation={2}
            sx={{
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                opacity: disabled || !isAvailable ? 0.6 : 1,
                transition: 'transform 0.1s ease-in-out',
                '&:hover': {
                    transform: (disabled || !isAvailable) ? 'none' : 'translateY(-4px)',
                    boxShadow: 4
                }
            }}
        >
            <CardActionArea
                onClick={() => isAvailable && !disabled && onClick(item)}
                disabled={disabled || !isAvailable}
                sx={{ height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'stretch', justifyContent: 'flex-start' }}
            >
                {/* Placeholder for Image - could be added to API later */}
                <Box
                    sx={{
                        height: 120,
                        bgcolor: 'primary.light',
                        color: 'primary.contrastText',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: 40,
                        fontWeight: 700
                    }}
                >
                    {item.productName.charAt(0).toUpperCase()}
                </Box>

                <CardContent sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column', gap: 1 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                        <Typography variant="h6" component="div" sx={{ fontSize: '1rem', fontWeight: 600, lineHeight: 1.2 }}>
                            {item.productName}
                        </Typography>
                        <Typography variant="subtitle1" color="primary.main" fontWeight={700}>
                            ${item.unitPrice.toFixed(2)}
                        </Typography>
                    </Box>

                    <Box sx={{ mt: 'auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Typography variant="caption" color="text.secondary">
                            {item.unit}
                        </Typography>
                        <Chip
                            label={isAvailable ? `${item.quantityUsable} left` : 'Out of Stock'}
                            size="small"
                            color={isAvailable ? (item.quantityUsable < 10 ? 'warning' : 'success') : 'error'}
                            variant="outlined"
                            sx={{ height: 20, fontSize: '0.7rem' }}
                        />
                    </Box>
                </CardContent>
            </CardActionArea>
        </Card>
    );
}
