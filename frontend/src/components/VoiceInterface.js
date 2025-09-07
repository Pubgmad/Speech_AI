import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  IconButton,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  Avatar,
  Chip,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import {
  Mic as MicIcon,
  MicOff as MicOffIcon,
  Send as SendIcon,
  Person as PersonIcon,
  Smart toy as BotIcon,
  VolumeUp as VolumeUpIcon,
  Clear as ClearIcon,
  PlayArrow as PlayIcon,
  Stop as StopIcon,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { ApiService } from '../services/ApiService';
import VoiceRecorder from './VoiceRecorder';
import PerformanceMetrics from './PerformanceMetrics';
import toast from 'react-hot-toast';

const VoiceInterface = ({ systemStatus }) => {
  const [sessionId, setSessionId] = useState(null);
  const [businessType, setBusinessType] = useState('general');
  const [messages, setMessages] = useState([]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [performanceMetrics, setPerformanceMetrics] = useState({});
  const [wsConnection, setWsConnection] = useState(null);
  
  const messagesEndRef = useRef(null);
  const audioRef = useRef(null);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (sessionId && systemStatus?.ollama_status) {
      initializeWebSocket();
    }
    return () => {
      if (wsConnection) {
        wsConnection.close();
      }
    };
  }, [sessionId]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const initializeWebSocket = () => {
    try {
      const ws = ApiService.createWebSocket(sessionId);
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        setWsConnection(ws);
      };

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        handleWebSocketMessage(data);
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setWsConnection(null);
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        toast.error('WebSocket connection failed');
      };
    } catch (error) {
      console.error('Failed to create WebSocket:', error);
    }
  };

  const handleWebSocketMessage = (data) => {
    if (data.type === 'text_response' || data.type === 'audio_response') {
      setMessages(prev => prev.map(msg => 
        msg.id === 'processing' 
          ? {
              id: Date.now(),
              type: 'bot',
              content: data.response,
              timestamp: new Date(),
              audio: data.audio,
              transcribed: data.transcribed_text,
              confidence: data.confidence,
            }
          : msg
      ));
      
      // Play audio if available
      if (data.audio && audioRef.current) {
        const audioBlob = ApiService.base64ToBlob(data.audio);
        const audioUrl = URL.createObjectURL(audioBlob);
        audioRef.current.src = audioUrl;
        audioRef.current.play().catch(console.error);
      }

      setIsProcessing(false);
      
      // Update performance metrics
      if (data.context?.performance) {
        setPerformanceMetrics(data.context.performance);
      }
    }
  };

  const startNewConversation = async () => {
    try {
      setIsProcessing(true);
      const response = await ApiService.startConversation(businessType);
      setSessionId(response.session_id);
      
      setMessages([{
        id: Date.now(),
        type: 'bot',
        content: response.response,
        timestamp: new Date(),
        audio: response.audio_response,
      }]);

      // Play greeting audio
      if (response.audio_response && audioRef.current) {
        const audioBlob = ApiService.base64ToBlob(response.audio_response);
        const audioUrl = URL.createObjectURL(audioBlob);
        audioRef.current.src = audioUrl;
        audioRef.current.play().catch(console.error);
      }

      toast.success('New conversation started!');
    } catch (error) {
      toast.error('Failed to start conversation');
      console.error(error);
    } finally {
      setIsProcessing(false);
    }
  };

  const sendTextMessage = async () => {
    if (!currentMessage.trim() || !sessionId || isProcessing) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: currentMessage,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setCurrentMessage('');
    setIsProcessing(true);

    // Add processing message
    const processingMessage = {
      id: 'processing',
      type: 'bot',
      content: '⏳ Processing...',
      timestamp: new Date(),
      isProcessing: true,
    };
    setMessages(prev => [...prev, processingMessage]);

    try {
      if (wsConnection && wsConnection.readyState === WebSocket.OPEN) {
        // Send via WebSocket for real-time response
        wsConnection.send(JSON.stringify({
          type: 'text',
          message: currentMessage,
          business_type: businessType,
        }));
      } else {
        // Fallback to HTTP API
        const response = await ApiService.sendTextMessage(sessionId, currentMessage, businessType);
        
        setMessages(prev => prev.map(msg => 
          msg.id === 'processing' 
            ? {
                id: Date.now(),
                type: 'bot',
                content: response.response,
                timestamp: new Date(),
                audio: response.audio_response,
              }
            : msg
        ));

        if (response.audio_response && audioRef.current) {
          const audioBlob = ApiService.base64ToBlob(response.audio_response);
          const audioUrl = URL.createObjectURL(audioBlob);
          audioRef.current.src = audioUrl;
          audioRef.current.play().catch(console.error);
        }

        setIsProcessing(false);
      }
    } catch (error) {
      setMessages(prev => prev.filter(msg => msg.id !== 'processing'));
      toast.error('Failed to send message');
      console.error(error);
      setIsProcessing(false);
    }
  };

  const handleVoiceRecording = async (audioBlob) => {
    if (!sessionId) {
      toast.error('Please start a conversation first');
      return;
    }

    setIsProcessing(true);
    
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: '🎤 Voice message...',
      timestamp: new Date(),
      isVoice: true,
    };
    setMessages(prev => [...prev, userMessage]);

    const processingMessage = {
      id: 'processing',
      type: 'bot',
      content: '⏳ Transcribing and processing...',
      timestamp: new Date(),
      isProcessing: true,
    };
    setMessages(prev => [...prev, processingMessage]);

    try {
      const audioFile = await ApiService.uploadAudio(audioBlob);
      
      if (wsConnection && wsConnection.readyState === WebSocket.OPEN) {
        // Convert audio to base64 for WebSocket
        const reader = new FileReader();
        reader.onload = () => {
          const base64Audio = reader.result.split(',')[1];
          wsConnection.send(JSON.stringify({
            type: 'audio',
            audio: base64Audio,
            business_type: businessType,
          }));
        };
        reader.readAsDataURL(audioBlob);
      } else {
        // Fallback to HTTP API
        const response = await ApiService.sendAudioMessage(sessionId, audioFile, businessType);
        
        // Update user message with transcribed text
        setMessages(prev => prev.map(msg => 
          msg.id === userMessage.id 
            ? { ...msg, content: `🎤 "${response.context.transcribed_text}"` }
            : msg
        ));

        setMessages(prev => prev.map(msg => 
          msg.id === 'processing' 
            ? {
                id: Date.now(),
                type: 'bot',
                content: response.response,
                timestamp: new Date(),
                audio: response.audio_response,
                transcribed: response.context.transcribed_text,
                confidence: response.context.confidence,
              }
            : msg
        ));

        if (response.audio_response && audioRef.current) {
          const audioBlob = ApiService.base64ToBlob(response.audio_response);
          const audioUrl = URL.createObjectURL(audioBlob);
          audioRef.current.src = audioUrl;
          audioRef.current.play().catch(console.error);
        }

        setIsProcessing(false);
        toast.success(`Voice processed (${(response.context.confidence * 100).toFixed(1)}% confidence)`);
      }
    } catch (error) {
      setMessages(prev => prev.filter(msg => msg.id === 'processing' ? false : msg.id !== userMessage.id));
      toast.error('Voice processing failed');
      console.error(error);
      setIsProcessing(false);
    }
  };

  const clearConversation = () => {
    setMessages([]);
    setSessionId(null);
    setPerformanceMetrics({});
    if (wsConnection) {
      wsConnection.close();
    }
    toast.success('Conversation cleared');
  };

  const businessTypes = [
    { value: 'general', label: '🌐 General' },
    { value: 'lenskart', label: '🥽 Lenskart' },
    { value: 'clinic', label: '🏥 Medical' },
    { value: 'auto_service', label: '🔧 Auto Service' },
  ];

  return (
    <Grid container spacing={3}>
      {/* Main Chat Interface */}
      <Grid item xs={12} md={8}>
        <Card sx={{ height: '70vh', display: 'flex', flexDirection: 'column' }}>
          <CardContent sx={{ flex: 1, display: 'flex', flexDirection: 'column', p: 2 }}>
            {/* Chat Header */}
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Typography variant="h6">💬 AI Conversation</Typography>
              <Box sx={{ display: 'flex', gap: 1 }}>
                <FormControl size="small" sx={{ minWidth: 160 }}>
                  <InputLabel>Business Type</InputLabel>
                  <Select
                    value={businessType}
                    label="Business Type"
                    onChange={(e) => setBusinessType(e.target.value)}
                    disabled={isProcessing}
                  >
                    {businessTypes.map((type) => (
                      <MenuItem key={type.value} value={type.value}>
                        {type.label}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
                
                <Button
                  variant="outlined"
                  onClick={clearConversation}
                  startIcon={<ClearIcon />}
                  disabled={isProcessing}
                >
                  Clear
                </Button>
              </Box>
            </Box>

            {/* Messages */}
            <Box sx={{ flex: 1, overflowY: 'auto', mb: 2 }}>
              {!sessionId ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                  >
                    <Button
                      variant="contained"
                      size="large"
                      onClick={startNewConversation}
                      disabled={isProcessing || !systemStatus?.ollama_status}
                      sx={{ py: 2, px: 4 }}
                    >
                      {isProcessing ? <CircularProgress size={24} /> : '🚀 Start New Conversation'}
                    </Button>
                    {!systemStatus?.ollama_status && (
                      <Typography variant="caption" display="block" sx={{ mt: 1, textAlign: 'center', opacity: 0.7 }}>
                        Ollama service required
                      </Typography>
                    )}
                  </motion.div>
                </Box>
              ) : (
                <List sx={{ p: 0 }}>
                  <AnimatePresence>
                    {messages.map((message, index) => (
                      <motion.div
                        key={message.id}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -20 }}
                        transition={{ duration: 0.3, delay: index * 0.1 }}
                      >
                        <ListItem
                          sx={{
                            flexDirection: message.type === 'user' ? 'row-reverse' : 'row',
                            alignItems: 'flex-start',
                            mb: 1,
                          }}
                        >
                          <ListItemAvatar>
                            <Avatar
                              sx={{
                                bgcolor: message.type === 'user' ? 'primary.main' : 'secondary.main',
                                ml: message.type === 'user' ? 1 : 0,
                                mr: message.type === 'user' ? 0 : 1,
                              }}
                            >
                              {message.type === 'user' ? <PersonIcon /> : <BotIcon />}
                            </Avatar>
                          </ListItemAvatar>
                          
                          <Card
                            sx={{
                              maxWidth: '70%',
                              bgcolor: message.type === 'user' 
                                ? 'rgba(102, 126, 234, 0.2)' 
                                : 'rgba(118, 75, 162, 0.2)',
                              backdropFilter: 'blur(10px)',
                            }}
                          >
                            <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
                              <Typography variant="body1">
                                {message.isProcessing ? (
                                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                    <CircularProgress size={16} />
                                    {message.content}
                                  </Box>
                                ) : message.content}
                              </Typography>
                              
                              <Box sx={{ mt: 1, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <Typography variant="caption" sx={{ opacity: 0.7 }}>
                                  {message.timestamp.toLocaleTimeString()}
                                </Typography>
                                
                                {message.audio && (
                                  <IconButton 
                                    size="small" 
                                    onClick={() => {
                                      if (audioRef.current) {
                                        const audioBlob = ApiService.base64ToBlob(message.audio);
                                        const audioUrl = URL.createObjectURL(audioBlob);
                                        audioRef.current.src = audioUrl;
                                        audioRef.current.play();
                                      }
                                    }}
                                  >
                                    <VolumeUpIcon fontSize="small" />
                                  </IconButton>
                                )}
                              </Box>
                              
                              {message.confidence && (
                                <Chip 
                                  label={`${(message.confidence * 100).toFixed(1)}% confidence`}
                                  size="small"
                                  color={message.confidence > 0.8 ? 'success' : message.confidence > 0.5 ? 'warning' : 'error'}
                                  sx={{ mt: 1 }}
                                />
                              )}
                            </CardContent>
                          </Card>
                        </ListItem>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </List>
              )}
              <div ref={messagesEndRef} />
            </Box>

            {/* Input Area */}
            {sessionId && (
              <Box sx={{ display: 'flex', gap: 1, alignItems: 'flex-end' }}>
                <TextField
                  fullWidth
                  multiline
                  maxRows={3}
                  placeholder="Type your message here..."
                  value={currentMessage}
                  onChange={(e) => setCurrentMessage(e.target.value)}
                  onKeyPress={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      sendTextMessage();
                    }
                  }}
                  disabled={isProcessing}
                />
                
                <VoiceRecorder
                  onRecordingComplete={handleVoiceRecording}
                  disabled={isProcessing}
                  isRecording={isRecording}
                  setIsRecording={setIsRecording}
                />
                
                <Button
                  variant="contained"
                  onClick={sendTextMessage}
                  disabled={!currentMessage.trim() || isProcessing}
                  sx={{ minWidth: 64, height: 56 }}
                >
                  {isProcessing ? <CircularProgress size={24} /> : <SendIcon />}
                </Button>
              </Box>
            )}
          </CardContent>
        </Card>
      </Grid>

      {/* Sidebar */}
      <Grid item xs={12} md={4}>
        <PerformanceMetrics 
          systemStatus={systemStatus}
          metrics={performanceMetrics}
          sessionId={sessionId}
          messageCount={messages.length}
        />
      </Grid>

      {/* Audio element for playing responses */}
      <audio ref={audioRef} style={{ display: 'none' }} />
    </Grid>
  );
};

export default VoiceInterface;