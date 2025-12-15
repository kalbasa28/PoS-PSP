import { Box, List, ListItem, ListItemButton, ListItemText } from '@mui/material';
import ReceiptIcon from '@mui/icons-material/Receipt';
import CalendarMonthIcon from '@mui/icons-material/CalendarMonth';
import PeopleIcon from '@mui/icons-material/People';
import BusinessIcon from '@mui/icons-material/Business';

interface NavigationSidebarProps {
  selectedView: string;
  onSelectView: (view: string) => void;
}

const NavigationSidebar = ({ selectedView, onSelectView }: NavigationSidebarProps) => {
  const menuItems = [
    { id: 'orders', label: 'Orders', icon: <ReceiptIcon /> },
    { id: 'reservations', label: 'Reservations', icon: <CalendarMonthIcon /> },
    { id: 'employees', label: 'Employees', icon: <PeopleIcon /> },
    { id: 'business', label: 'Business', icon: <BusinessIcon /> },
  ];

  return (
    <Box
      sx={{
        width: '220px',
        bgcolor: '#1976d2',
        padding: '20px 12px',
        minHeight: 'calc(100vh - 64px)',
        border: '2px solid #000000',
        borderTop: 'none',
        borderLeft: '2px solid #000000',
        borderRight: '3px solid #000000',
        boxShadow: '2px 0 8px rgba(0, 0, 0, 0.3)',
      }}
    >
      <List sx={{ padding: 0 }}>  
        {menuItems.map((item) => (
          <ListItem key={item.id} disablePadding sx={{ mb: 1 }}>
            <ListItemButton
              selected={selectedView === item.id}
              onClick={() => onSelectView(item.id)}
              sx={{
                borderRadius: '8px',
                bgcolor: selectedView === item.id ? '#1565c0' : 'transparent',
                color: '#fff',
                border: selectedView === item.id ? '2px solid #000000' : '2px solid #000000',
                boxShadow: selectedView === item.id ? '0 2px 4px rgba(0, 0, 0, 0.3)' : 'none',
                transition: 'all 0.2s ease-in-out',
                py: 1.25,
                '&:hover': {
                  bgcolor: selectedView === item.id ? '#0d47a1' : 'rgba(255, 255, 255, 0.1)',
                  borderColor: '#000000',
                  transform: 'translateX(2px)',
                },
                '&.Mui-selected': {
                  bgcolor: '#1565c0',
                  color: '#fff',
                  '&:hover': {
                    bgcolor: '#0d47a1',
                  },
                },
              }}
            >
              <Box sx={{ mr: 1.5, display: 'flex', alignItems: 'center', opacity: 0.95 }}>
                {item.icon}
              </Box>
              <ListItemText 
                primary={item.label}
                primaryTypographyProps={{
                  fontSize: '15px',
                  fontWeight: 600,
                  letterSpacing: '0.3px',
                }}
              />
            </ListItemButton>
          </ListItem>
        ))}
      </List>
    </Box>
  );
};

export default NavigationSidebar;
