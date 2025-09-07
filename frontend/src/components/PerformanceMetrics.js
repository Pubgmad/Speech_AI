import React, { useEffect, useState } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  Grid,
  Divider,
  LinearProgress,
} from '@mui/material';
import {
  Speed as SpeedIcon,
  Memory as MemoryIcon,
  Mic as MicIcon,
  RecordVoiceOver as SpeakIcon,
  Psychology as BrainIcon,
  Timer as TimerIcon,
} from '@mui/icons-material';
import { motion } from 'framer-motion';

const PerformanceMetrics = ({ systemStatus, metrics, sessionId, messageCount }) => {
  const [currentTime, setCurrentTime] = useState(new Date());

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  const getPerformanceColor = (time) => {
    if (time < 1) return 'success';
    if (time < 3) return 'warning';
    return 'error';
  };

  const getPerformanceProgress = (time) => {
    const maxTime = 5; // 5 seconds max
    return Math.min((time / maxTime) * 100, 100);
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
      {/* System Status Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <SpeedIcon color="primary" />
              System Status
            </Typography>
            
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Typography variant="body2">Overall Status:</Typography>
                <Chip
                  label={systemStatus?.status === 'healthy' ? '🟢 Healthy' : '🟡 Degraded'}
                  color={systemStatus?.status === 'healthy' ? 'success' : 'warning'}
                  size="small"
                />
              </Box>
              
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Typography variant="body2">CUDA:</Typography>
                <Chip
                  label={systemStatus?.cuda_available ? '🔥 Enabled' : '💻 CPU Mode'}
                  color={systemStatus?.cuda_available ? 'primary' : 'default'}
                  size="small"
                />
              </Box>
              
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Typography variant="body2">Ollama:</Typography>
                <Chip
                  label={systemStatus?.ollama_status ? '🤖 Ready' : '⚠️ Offline'}
                  color={systemStatus?.ollama_status ? 'success' : 'error'}
                  size="small"
                />
              </Box>

              {systemStatus?.cuda_device && (
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="body2">GPU:</Typography>
                  <Typography variant="caption" sx={{ maxWidth: '60%', textAlign: 'right' }}>
                    {systemStatus.cuda_device.split(' ').slice(-2).join(' ')}
                  </Typography>
                </Box>
              )}
            </Box>
          </CardContent>
        </Card>
      </motion.div>

      {/* Session Info Card */}
      {sessionId && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
        >
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <TimerIcon color="secondary" />
                Session Info
              </Typography>
              
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="body2">Messages:</Typography>
                  <Typography variant="body2" fontWeight="bold">{messageCount}</Typography>
                </Box>
                
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="body2">Session ID:</Typography>
                  <Typography variant="caption" sx={{ opacity: 0.7 }}>
                    {sessionId.slice(-8)}
                  </Typography>
                </Box>
                
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="body2">Current Time:</Typography>
                  <Typography variant="caption">
                    {currentTime.toLocaleTimeString()}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Performance Metrics Card */}
      {Object.keys(metrics).length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <MemoryIcon color="primary" />
                Last Response
              </Typography>
              
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                {metrics.stt_time && (
                  <Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        <MicIcon fontSize="small" />
                        <Typography variant="body2">Speech-to-Text:</Typography>
                      </Box>
                      <Typography variant="body2" fontWeight="bold">
                        {metrics.stt_time.toFixed(3)}s
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={getPerformanceProgress(metrics.stt_time)}
                      color={getPerformanceColor(metrics.stt_time)}
                      sx={{ height: 4, borderRadius: 2 }}
                    />
                  </Box>
                )}

                {metrics.llm_time && (
                  <Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        <BrainIcon fontSize="small" />
                        <Typography variant="body2">AI Processing:</Typography>
                      </Box>
                      <Typography variant="body2" fontWeight="bold">
                        {metrics.llm_time.toFixed(3)}s
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={getPerformanceProgress(metrics.llm_time)}
                      color={getPerformanceColor(metrics.llm_time)}
                      sx={{ height: 4, borderRadius: 2 }}
                    />
                  </Box>
                )}

                {metrics.tts_time && (
                  <Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        <SpeakIcon fontSize="small" />
                        <Typography variant="body2">Text-to-Speech:</Typography>
                      </Box>
                      <Typography variant="body2" fontWeight="bold">
                        {metrics.tts_time.toFixed(3)}s
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={getPerformanceProgress(metrics.tts_time)}
                      color={getPerformanceColor(metrics.tts_time)}
                      sx={{ height: 4, borderRadius: 2 }}
                    />
                  </Box>
                )}

                {metrics.total_time && (
                  <>
                    <Divider />
                    <Box>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                        <Typography variant="body2" fontWeight="bold">Total Pipeline:</Typography>
                        <Typography variant="body2" fontWeight="bold" color="primary.main">
                          {metrics.total_time.toFixed(3)}s
                        </Typography>
                      </Box>
                      <LinearProgress
                        variant="determinate"
                        value={getPerformanceProgress(metrics.total_time)}
                        color={getPerformanceColor(metrics.total_time)}
                        sx={{ height: 6, borderRadius: 3 }}
                      />
                    </Box>
                  </>
                )}

                <Box sx={{ mt: 1 }}>
                  <Typography variant="caption" color="text.secondary">
                    🎯 Target: &lt;1s excellent, &lt;3s good
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Quick Actions Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.3 }}
      >
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              ⚡ Quick Tips
            </Typography>
            
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              <Typography variant="body2" sx={{ opacity: 0.8 }}>
                • Use voice for natural conversations
              </Typography>
              <Typography variant="body2" sx={{ opacity: 0.8 }}>
                • CUDA acceleration improves speed
              </Typography>
              <Typography variant="body2" sx={{ opacity: 0.8 }}>
                • Switch business types for context
              </Typography>
              <Typography variant="body2" sx={{ opacity: 0.8 }}>
                • WebSocket enables real-time chat
              </Typography>
            </Box>
          </CardContent>
        </Card>
      </motion.div>
    </Box>
  );
};

export default PerformanceMetrics;