import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  Box,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Toolbar,
  Typography,
  Divider,
} from '@mui/material';
import {
  Dashboard,
  Quiz,
  Psychology,
  Analytics,
  Person,
  AdminPanelSettings,
  School,
} from '@mui/icons-material';

import { useAuth } from '../../contexts/AuthContext';

interface SidebarProps {
  onItemClick?: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ onItemClick }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user } = useAuth();

  const menuItems = [
    {
      text: 'Dashboard',
      icon: <Dashboard />,
      path: '/dashboard',
      roles: ['student', 'instructor', 'admin'],
    },
    {
      text: 'Exams',
      icon: <Quiz />,
      path: '/exams',
      roles: ['student', 'instructor', 'admin'],
    },
    {
      text: 'Practice',
      icon: <Psychology />,
      path: '/practice',
      roles: ['student'],
    },
    {
      text: 'Analytics',
      icon: <Analytics />,
      path: '/analytics',
      roles: ['instructor', 'admin'],
    },
    {
      text: 'Profile',
      icon: <Person />,
      path: '/profile',
      roles: ['student', 'instructor', 'admin'],
    },
    {
      text: 'Administration',
      icon: <AdminPanelSettings />,
      path: '/admin',
      roles: ['admin'],
    },
  ];

  const handleItemClick = (path: string) => {
    navigate(path);
    onItemClick?.();
  };

  const filteredMenuItems = menuItems.filter(item => 
    user && item.roles.includes(user.role)
  );

  return (
    <Box>
      {/* Logo/Brand */}
      <Toolbar
        sx={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          px: 2,
          backgroundColor: 'primary.main',
          color: 'primary.contrastText',
        }}
      >
        <School sx={{ mr: 1 }} />
        <Typography variant="h6" noWrap component="div">
          Practice Exams
        </Typography>
      </Toolbar>

      <Divider />

      {/* Navigation Menu */}
      <List>
        {filteredMenuItems.map((item) => (
          <ListItem key={item.text} disablePadding>
            <ListItemButton
              selected={location.pathname === item.path}
              onClick={() => handleItemClick(item.path)}
              sx={{
                '&.Mui-selected': {
                  backgroundColor: 'primary.light',
                  color: 'primary.contrastText',
                  '&:hover': {
                    backgroundColor: 'primary.main',
                  },
                  '& .MuiListItemIcon-root': {
                    color: 'primary.contrastText',
                  },
                },
              }}
            >
              <ListItemIcon
                sx={{
                  color: location.pathname === item.path ? 'inherit' : 'text.secondary',
                }}
              >
                {item.icon}
              </ListItemIcon>
              <ListItemText 
                primary={item.text}
                primaryTypographyProps={{
                  fontSize: '0.9rem',
                  fontWeight: location.pathname === item.path ? 600 : 400,
                }}
              />
            </ListItemButton>
          </ListItem>
        ))}
      </List>

      <Divider sx={{ mt: 2 }} />

      {/* User Info */}
      <Box sx={{ p: 2, mt: 'auto' }}>
        <Typography variant="body2" color="text.secondary" gutterBottom>
          Welcome back,
        </Typography>
        <Typography variant="subtitle2" fontWeight={600}>
          {user?.profile?.name || 'User'}
        </Typography>
        <Typography variant="caption" color="text.secondary">
          {user?.role?.charAt(0).toUpperCase() + user?.role?.slice(1)}
        </Typography>
      </Box>
    </Box>
  );
};

export default Sidebar;