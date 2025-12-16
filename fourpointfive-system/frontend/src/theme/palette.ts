import type { PaletteOptions } from '@mui/material/styles';

const palette: PaletteOptions = {
    mode: 'light',
    primary: {
        main: '#2563EB', // A vibrant blue
        light: '#60A5FA',
        dark: '#1D4ED8',
        contrastText: '#FFFFFF',
    },
    secondary: {
        main: '#7C3AED', // A modern violet
        light: '#A78BFA',
        dark: '#5B21B6',
        contrastText: '#FFFFFF',
    },
    background: {
        default: '#F3F4F6', // Light gray background
        paper: '#FFFFFF',
    },
    text: {
        primary: '#111827', // Very dark gray, almost black
        secondary: '#6B7280',
        disabled: '#9CA3AF',
    },
    success: {
        main: '#10B981',
        light: '#34D399',
        dark: '#059669',
    },
    error: {
        main: '#EF4444',
        light: '#F87171',
        dark: '#DC2626',
    },
    warning: {
        main: '#F59E0B',
        light: '#FBBF24',
        dark: '#D97706',
    },
    info: {
        main: '#3B82F6',
        light: '#60A5FA',
        dark: '#2563EB',
    },
};

export default palette;
