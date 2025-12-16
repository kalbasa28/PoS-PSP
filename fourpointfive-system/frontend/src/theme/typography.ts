import type { ThemeOptions } from '@mui/material/styles';

const typography: ThemeOptions['typography'] = {
    fontFamily: "'Inter', 'Roboto', 'Helvetica', 'Arial', sans-serif",
    h1: {
        fontWeight: 700,
        fontSize: '2.5rem',
        lineHeight: 1.2,
    },
    h2: {
        fontWeight: 700,
        fontSize: '2rem',
        lineHeight: 1.3,
    },
    h3: {
        fontWeight: 600,
        fontSize: '1.75rem',
        lineHeight: 1.3,
    },
    h4: {
        fontWeight: 600,
        fontSize: '1.5rem',
        lineHeight: 1.4,
    },
    h5: {
        fontWeight: 600,
        fontSize: '1.25rem',
        lineHeight: 1.4,
    },
    h6: {
        fontWeight: 600,
        fontSize: '1rem',
        lineHeight: 1.5,
    },
    button: {
        textTransform: 'none',
        fontWeight: 600,
    },
    body1: {
        fontSize: '1rem',
        lineHeight: 1.5,
    },
    body2: {
        fontSize: '0.875rem',
        lineHeight: 1.57,
    },
};

export default typography;
