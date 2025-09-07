import React, { useState, useEffect } from 'react';
import { Routes, Route } from 'react-router-dom';
import { Container } from '@mui/material';
import { motion } from 'framer-motion';
import Header from './components/Header';
import VoiceInterface from './components/VoiceInterface';
import SystemStatus from './components/SystemStatus';
import { ApiService } from './services/ApiService';
import toast from 'react-hot-toast';

function App() {
  const [systemStatus, setSystemStatus] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const checkSystemStatus = async () => {
      try {
        const status = await ApiService.getSystemStatus();
        setSystemStatus(status);
        
        if (!status.ollama_status) {
          toast.error('Ollama not running. Please start Ollama service.');
        } else if (status.cuda_available) {
          toast.success('🔥 CUDA acceleration enabled!');
        } else {
          toast('💻 Running in CPU mode');
        }
      } catch (error) {
        toast.error('Failed to connect to Speech AI backend');
        console.error('System status check failed:', error);
      } finally {
        setIsLoading(false);
      }
    };

    checkSystemStatus();
    
    // Check system status every 30 seconds
    const interval = setInterval(checkSystemStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  if (isLoading) {
    return (
      <div className="loading-screen">
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
        >
          🎤 Initializing Speech AI v2.0...
        </motion.div>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.8 }}
      style={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      }}
    >
      <Container maxWidth="xl" sx={{ py: 2 }}>
        <Header systemStatus={systemStatus} />
        
        <Routes>
          <Route 
            path="/" 
            element={
              <VoiceInterface 
                systemStatus={systemStatus} 
                onSystemUpdate={setSystemStatus}
              />
            } 
          />
          <Route 
            path="/status" 
            element={<SystemStatus systemStatus={systemStatus} />} 
          />
        </Routes>
      </Container>
    </motion.div>
  );
}

export default App;