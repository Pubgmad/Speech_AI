import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Grid,
  Box,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
} from '@mui/material';
import {
  CheckCircle as CheckIcon,
  Error as ErrorIcon,
  Warning as WarningIcon,
  Memory as MemoryIcon,
  Speed as SpeedIcon,
  Psychology as BrainIcon,
  Wifi as NetworkIcon,
} from '@mui/icons-material';
import { motion } from 'framer-motion';

const SystemStatus = ({ systemStatus }) => {
  if (!systemStatus) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
        <Card>
          <CardContent>
            <Typography variant="h4">Loading system status...</Typography>
          </CardContent>
        </Card>
      </motion.div>
    );
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'ready':
      case 'healthy':
        return <CheckIcon color="success" />;
      case 'degraded':
        return <WarningIcon color="warning" />;
      default:
        return <ErrorIcon color="error" />;
    }
  };

  const components = [
    {
      name: 'Speech Pipeline',
      status: systemStatus.components?.speech_pipeline || 'unknown',
      description: 'Whisper STT + TTS processing',
      icon: <SpeedIcon />,
    },
    {
      name: 'Dialogue Manager', 
      status: systemStatus.components?.dialogue_manager || 'unknown',
      description: 'NLU and conversation flow',
      icon: <BrainIcon />,
    },
    {
      name: 'Task Orchestrator',
      status: systemStatus.components?.task_orchestrator || 'unknown', 
      description: 'Business task execution',
      icon: <MemoryIcon />,
    },
    {
      name: 'WebSocket',
      status: systemStatus.components?.websocket || 'unknown',
      description: 'Real-time communication',
      icon: <NetworkIcon />,
    },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <Grid container spacing={3}>
        {/* Overall Status */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h4" gutterBottom>
                🔧 System Status
              </Typography>
              
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                {getStatusIcon(systemStatus.status)}
                <Typography variant="h6">
                  Overall Status: {systemStatus.status}
                </Typography>
              </Box>

              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography>CUDA Acceleration:</Typography>
                    <Chip 
                      label={systemStatus.cuda_available ? '🔥 Enabled' : '💻 CPU Mode'}
                      color={systemStatus.cuda_available ? 'success' : 'default'}
                    />
                  </Box>
                  
                  {systemStatus.cuda_device && (
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                      GPU: {systemStatus.cuda_device}
                    </Typography>
                  )}
                </Grid>

                <Grid item xs={12} md={6}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography>Ollama Service:</Typography>
                    <Chip 
                      label={systemStatus.ollama_status ? '🤖 Ready' : '⚠️ Offline'}
                      color={systemStatus.ollama_status ? 'success' : 'error'}
                    />
                  </Box>
                  
                  {systemStatus.ollama_model && (
                    <Typography variant="body2" color="text.secondary">
                      Model: {systemStatus.ollama_model}
                    </Typography>
                  )}
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Component Status */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                📊 Component Health
              </Typography>
              
              <List>
                {components.map((component, index) => (
                  <motion.div
                    key={component.name}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.1 }}
                  >
                    <ListItem>
                      <ListItemIcon>
                        {component.icon}
                      </ListItemIcon>
                      
                      <ListItemText
                        primary={
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <Typography variant="subtitle1">
                              {component.name}
                            </Typography>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                              {getStatusIcon(component.status)}
                              <Chip 
                                label={component.status}
                                size="small"
                                color={component.status === 'ready' ? 'success' : 'default'}
                              />
                            </Box>
                          </Box>
                        }
                        secondary={component.description}
                      />
                    </ListItem>
                  </motion.div>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Performance Expectations */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                ⚡ Expected Performance
              </Typography>
              
              <List dense>
                <ListItem>
                  <ListItemText
                    primary="Speech-to-Text"
                    secondary={systemStatus.cuda_available ? "50-200ms" : "200-500ms"}
                  />
                </ListItem>
                
                <ListItem>
                  <ListItemText
                    primary="AI Processing"
                    secondary={systemStatus.ollama_status ? "100-500ms" : "Service offline"}
                  />
                </ListItem>
                
                <ListItem>
                  <ListItemText
                    primary="Text-to-Speech"
                    secondary={systemStatus.cuda_available ? "100-300ms" : "300-1000ms"}
                  />
                </ListItem>
                
                <ListItem>
                  <ListItemText
                    primary="Total Pipeline"
                    secondary={
                      systemStatus.cuda_available && systemStatus.ollama_status 
                        ? "250-1000ms" 
                        : "1-3 seconds"
                    }
                  />
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* System Requirements */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                📋 System Requirements
              </Typography>
              
              <List dense>
                <ListItem>
                  <ListItemIcon>
                    {systemStatus.ollama_status ? <CheckIcon color="success" /> : <ErrorIcon color="error" />}
                  </ListItemIcon>
                  <ListItemText
                    primary="Ollama Service"
                    secondary="LLM inference engine"
                  />
                </ListItem>
                
                <ListItem>
                  <ListItemIcon>
                    {systemStatus.cuda_available ? <CheckIcon color="success" /> : <WarningIcon color="warning" />}
                  </ListItemIcon>
                  <ListItemText
                    primary="CUDA GPU (Optional)"
                    secondary="Hardware acceleration"
                  />
                </ListItem>
                
                <ListItem>
                  <ListItemIcon>
                    <CheckIcon color="success" />
                  </ListItemIcon>
                  <ListItemText
                    primary="Python 3.8+"
                    secondary="Runtime environment"
                  />
                </ListItem>
                
                <ListItem>
                  <ListItemIcon>
                    <CheckIcon color="success" />
                  </ListItemIcon>
                  <ListItemText
                    primary="React Frontend"
                    secondary="Modern web interface"
                  />
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </motion.div>
  );
};

export default SystemStatus;