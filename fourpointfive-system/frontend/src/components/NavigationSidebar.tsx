import { Box, List, ListItem, ListItemButton, ListItemText, ListItemIcon, styled } from '@mui/material';
import ReceiptIcon from '@mui/icons-material/Receipt';
import CalendarMonthIcon from '@mui/icons-material/CalendarMonth';
import PeopleIcon from '@mui/icons-material/People';
import BusinessIcon from '@mui/icons-material/Business';

interface NavigationSidebarProps {
  selectedView: string;
  onSelectView: (view: string) => void;
}

const StyledListItemButton = styled(ListItemButton)<{ component?: React.ElementType }>(({ theme }) => ({
  borderRadius: theme.shape.borderRadius,
  marginBottom: theme.spacing(1),
  color: theme.palette.text.secondary,
  '&.Mui-selected': {
    backgroundColor: theme.palette.primary.main,
    color: theme.palette.primary.contrastText,
    '&:hover': {
      backgroundColor: theme.palette.primary.dark,
    },
    '& .MuiListItemIcon-root': {
      color: theme.palette.primary.contrastText,
    },
  },
  '&:hover': {
    backgroundColor: theme.palette.action.hover,
  },
}));

const NavigationSidebar = ({ selectedView, onSelectView }: NavigationSidebarProps) => {
  const menuItems = [
    { id: 'orders', label: 'Orders', icon: <ReceiptIcon /> },
    { id: 'reservations', label: 'Reservations', icon: <CalendarMonthIcon /> },
    { id: 'employees', label: 'Employees', icon: <PeopleIcon /> },
    { id: 'business', label: 'Business', icon: <BusinessIcon /> },
  ];

  return (
    <Box sx={{ p: 2, height: '100%' }}>
      <Box sx={{ mb: 4, px: 2, py: 1 }}>
        {/* Logo or Brand Name area could go here, but it's in the header now. 
             Maybe we keep it simple or add a logo placeholder if sidebar is permanent. */}
      </Box>
      <List component="nav" sx={{ p: 0 }}>
        {menuItems.map((item) => (
          <ListItem key={item.id} disablePadding sx={{ display: 'block' }}>
            <StyledListItemButton
              selected={selectedView === item.id}
              onClick={() => onSelectView(item.id)}
            >
              <ListItemIcon
                sx={{
                  minWidth: 40,
                  color: selectedView === item.id ? 'inherit' : 'text.secondary'
                }}
              >
                {item.icon}
              </ListItemIcon>
              <ListItemText
                primary={item.label}
                primaryTypographyProps={{ fontWeight: 500 }}
              />
            </StyledListItemButton>
          </ListItem>
        ))}
      </List>
    </Box>
  );
};

export default NavigationSidebar;
