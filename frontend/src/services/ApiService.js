import axios from 'axios';
import toast from 'react-hot-toast';

const API_BASE_URL = process.env.NODE_ENV === 'production' 
  ? window.location.origin 
  : 'http://localhost:8000';

class ApiService {
  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        console.log(`🚀 API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        console.error('❌ API Request Error:', error);
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => {
        console.log(`✅ API Response: ${response.config.url}`, response.data);
        return response;
      },
      (error) => {
        console.error('❌ API Response Error:', error);
        
        if (error.code === 'ECONNABORTED') {
          toast.error('Request timeout - please try again');
        } else if (error.response?.status === 500) {
          toast.error('Server error - please check system status');
        } else if (!error.response) {
          toast.error('Cannot connect to Speech AI server');
        }
        
        return Promise.reject(error);
      }
    );
  }

  // System APIs
  async getSystemStatus() {
    const response = await this.client.get('/api/system/status');
    return response.data;
  }

  async getHealth() {
    const response = await this.client.get('/health');
    return response.data;
  }

  // Conversation APIs
  async startConversation(businessType = 'general') {
    const response = await this.client.post(`/conversations/start?business_type=${businessType}`);
    return response.data;
  }

  async sendTextMessage(sessionId, message, businessType = 'general') {
    const response = await this.client.post('/conversations/message', {
      session_id: sessionId,
      message: message,
      business_type: businessType,
    });
    return response.data;
  }

  async sendAudioMessage(sessionId, audioFile, businessType = 'general') {
    const formData = new FormData();
    formData.append('audio', audioFile);
    formData.append('session_id', sessionId);
    formData.append('business_type', businessType);

    const response = await this.client.post('/conversations/audio', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }

  async getConversation(sessionId) {
    const response = await this.client.get(`/conversations/${sessionId}`);
    return response.data;
  }

  // Appointment APIs
  async bookAppointment(appointmentData) {
    const response = await this.client.post('/appointments/book', appointmentData);
    return response.data;
  }

  async getAvailableSlots(date, businessType = 'general') {
    const response = await this.client.get(`/appointments/available?date=${date}&business_type=${businessType}`);
    return response.data;
  }

  // Feedback APIs
  async submitFeedback(feedbackData) {
    const response = await this.client.post('/feedback', feedbackData);
    return response.data;
  }

  async getFeedbackAnalytics(businessType = 'general', days = 30) {
    const response = await this.client.get(`/analytics/feedback?business_type=${businessType}&days=${days}`);
    return response.data;
  }

  // WebSocket connection
  createWebSocket(sessionId) {
    const wsUrl = API_BASE_URL.replace('http', 'ws') + `/ws/${sessionId}`;
    return new WebSocket(wsUrl);
  }

  // Helper methods
  async uploadAudio(audioBlob, fileName = 'audio.wav') {
    return new File([audioBlob], fileName, { type: 'audio/wav' });
  }

  base64ToBlob(base64, type = 'audio/wav') {
    const byteCharacters = atob(base64);
    const byteNumbers = new Array(byteCharacters.length);
    for (let i = 0; i < byteCharacters.length; i++) {
      byteNumbers[i] = byteCharacters.charCodeAt(i);
    }
    const byteArray = new Uint8Array(byteNumbers);
    return new Blob([byteArray], { type });
  }

  formatError(error) {
    if (error.response?.data?.detail) {
      return error.response.data.detail;
    }
    if (error.message) {
      return error.message;
    }
    return 'Unknown error occurred';
  }
}

export const ApiService = new ApiService();
export default ApiService;