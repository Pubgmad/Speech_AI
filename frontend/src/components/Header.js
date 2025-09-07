import React from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  Chip,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Settings as SettingsIcon,
  Memory as MemoryIcon,
  Speed as SpeedIcon,
} from '@mui/icons-material';
import { motion } from 'framer-motion';

const Header = ({ systemStatus }) => {
  const getStatusColor = (status) => {
    if (!status) return 'default';
    if (status.status === 'healthy' && status.ollama_status) return 'success';
    if (status.status === 'degraded') return 'warning';
    return 'error';
  };

  const getStatusText = (status) => {
    if (!status) return '⏳ Loading...';
    if (status.status === 'healthy' && status.ollama_status) return '🟢 Online';
    if (status.status === 'degraded') return '🟡 Degraded';
    return '🔴 Offline';
  };

  return (
    <AppBar 
      position="static" 
      sx={{ 
        background: 'rgba(255, 255, 255, 0.1)',
        backdropFilter: 'blur(20px)',
        border: '1px solid rgba(255, 255, 255, 0.2)',
        borderRadius: 2,
        mb: 3,
      }}
    >
      <Toolbar sx={{ justifyContent: 'space-between' }}>
        <motion.div
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          <Typography variant="h4" component="div" sx={{ fontWeight: 700 }}>
            🎤 Speech AI v2.0
          </Typography>
          <Typography variant="subtitle2" sx={{ opacity: 0.8 }}>
            CUDA-accelerated conversational AI
          </Typography>
        </motion.div>

        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.2, type: 'spring' }}
          >
            <Chip
              icon={<SpeedIcon />}
              label={getStatusText(systemStatus)}
              color={getStatusColor(systemStatus)}
              size="small"
              sx={{ mr: 1 }}
            />
          </motion.div>

          {systemStatus?.cuda_available && (
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.3, type: 'spring' }}
            >
              <Chip
                icon={<MemoryIcon />}
                label={`🔥 CUDA: ${systemStatus.cuda_device?.split(' ').slice(-2).join(' ') || 'Enabled'}`}
                color="primary"
                size="small"
                sx={{ mr: 1 }}
              />
            </motion.div>
          )}

          {systemStatus?.ollama_model && (
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.4, type: 'spring' }}
            >
              <Chip
                label={`🧠 ${systemStatus.ollama_model}`}
                color="secondary"
                size="small"
                sx={{ mr: 1 }}
              />
            </motion.div>
          )}

          <Tooltip title="System Settings">
            <IconButton color="inherit" size="small">
              <SettingsIcon />
            </IconButton>
          </Tooltip>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Header;