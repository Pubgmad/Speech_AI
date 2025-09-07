# 🎤 Speech AI v2.0 - React Frontend with CUDA Acceleration

A modern conversational AI system with **CUDA acceleration**, **React frontend**, and **real-time voice processing**. Upgraded from Gradio to professional React UI with Material Design.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![React 18](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![CUDA](https://img.shields.io/badge/CUDA-Accelerated-green.svg)](https://developer.nvidia.com/cuda-downloads)
[![Ollama](https://img.shields.io/badge/Ollama-Compatible-orange.svg)](https://ollama.ai/)

---

## ✨ What's New in v2.0

### 🎨 **Modern React Frontend**
- **Material-UI Design** - Professional, aesthetic interface
- **Framer Motion Animations** - Smooth, responsive interactions
- **Real-time WebSocket** - Instant bidirectional communication
- **Voice Interface** - WebRTC-based audio recording
- **Performance Dashboard** - Live metrics and system monitoring

### ⚡ **Enhanced Performance**
- **CUDA Acceleration** - 3-5x faster voice processing
- **WebSocket Communication** - Real-time chat experience
- **Dynamic AI Responses** - Powered by Ollama/Llama3.2
- **Optimized Pipeline** - 250ms-1s voice-to-voice response

### 🏗️ **Modern Architecture**
- **FastAPI Backend** - High-performance API with WebSocket support
- **React Frontend** - Component-based, scalable UI
- **Modular Design** - Easy to extend and maintain
- **Production Ready** - Docker support and deployment guides

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+**
- **Node.js 16+** 
- **Ollama** (for AI inference)
- **NVIDIA GPU** (optional, for CUDA acceleration)

### Installation

#### 1. Install Backend Dependencies
```bash
# Navigate to project directory
cd Speech_AI2

# Install Python dependencies
pip install -r requirements.txt

# For CUDA acceleration (recommended)
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
```

#### 2. Setup Ollama
```bash
# Install Ollama from https://ollama.ai/download
# Start Ollama service
ollama serve

# Install AI model (in new terminal)
ollama pull llama3.2:3b
```

#### 3. Setup React Frontend
```bash
# Navigate to frontend directory
cd frontend

# Install React dependencies
npm install

# Build production frontend
npm run build

# Return to main directory
cd ..
```

#### 4. Launch Application
```bash
# Start the integrated server
python main.py

# Access at http://localhost:8000
```

### Development Mode
```bash
# Terminal 1: Start backend
python main.py

# Terminal 2: Start React dev server
cd frontend
npm start

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
```

---

## 🎨 Modern UI Features

### Interface Components
- **Header** - System status with real-time indicators
- **Chat Interface** - WhatsApp-style conversation bubbles
- **Voice Recorder** - Professional audio recording with animations  
- **Performance Metrics** - Live system monitoring dashboard
- **Business Mode Selector** - Context-aware conversation types
- **System Status** - Comprehensive health monitoring

### User Experience
- **Smooth Animations** - Framer Motion powered transitions
- **Real-time Updates** - WebSocket-based instant communication
- **Responsive Design** - Works on desktop, tablet, and mobile
- **Toast Notifications** - User-friendly feedback system
- **Dark Theme** - Modern glass-morphism design
- **Loading States** - Professional loading indicators

---

## 🏗️ Architecture

```
Speech_AI2/
├── 🎯 main.py                 # Application entry point
├── 📁 api/                    # FastAPI backend
│   ├── main.py               # API routes + WebSocket
│   └── websocket_manager.py  # Real-time communication
├── 📁 frontend/               # React frontend
│   ├── public/               # Static assets
│   ├── src/
│   │   ├── App.js           # Main React app
│   │   ├── components/      # React components
│   │   │   ├── Header.js
│   │   │   ├── VoiceInterface.js
│   │   │   ├── VoiceRecorder.js
│   │   │   ├── PerformanceMetrics.js
│   │   │   └── SystemStatus.js
│   │   └── services/
│   │       └── ApiService.js # API integration
│   ├── package.json         # React dependencies
│   └── build/              # Production build
├── 📁 core/                   # AI processing
│   ├── speech_processing.py  # Whisper STT + TTS
│   ├── dialogue_manager.py   # Conversation flow
│   └── nlu.py                # Natural Language Understanding
├── 📁 src/                    # CUDA services
│   ├── cuda_stt.py           # CUDA-accelerated STT
│   ├── cuda_tts.py           # CUDA-accelerated TTS
│   ├── ollama_service.py     # AI model integration
│   └── voice_manager.py      # Voice pipeline
└── requirements.txt          # Python dependencies
```

---

## ⚡ Performance

### With CUDA GPU:
- **Speech-to-Text**: 50-200ms
- **AI Processing**: 100-500ms  
- **Text-to-Speech**: 100-300ms
- **Total Pipeline**: 250-1000ms

### CPU Only:
- **Speech-to-Text**: 200-500ms
- **AI Processing**: 500-2000ms
- **Text-to-Speech**: 300-1000ms
- **Total Pipeline**: 1-3 seconds

### React Frontend:
- **Initial Load**: <2s
- **Component Updates**: <100ms
- **WebSocket Latency**: <50ms
- **Voice Recording**: Real-time

---

## 🔌 API Endpoints

### Frontend Routes
- `GET /` - Serve React application
- `GET /static/*` - Static assets

### System API
- `GET /api/system/status` - Comprehensive system status
- `GET /health` - Basic health check

### Conversation API
- `POST /conversations/start` - Initialize session
- `POST /conversations/message` - Send text message
- `POST /conversations/audio` - Send audio file
- `WebSocket /ws/{session_id}` - Real-time chat

### Business API
- `POST /appointments/book` - Schedule appointment
- `GET /appointments/available` - Available time slots
- `POST /feedback` - Submit user feedback

---

## 🎮 Usage Guide

### Web Interface
1. **Access Application**: Navigate to http://localhost:8000
2. **Start Conversation**: Click "Start New Conversation"
3. **Text Chat**: Type messages for instant AI responses
4. **Voice Chat**: Use microphone button for speech interaction
5. **Monitor Performance**: View real-time metrics in sidebar

### Business Modes
- **🌐 General** - Universal customer service
- **🥽 Lenskart** - Eyewear retail assistance  
- **🏥 Medical** - Healthcare appointment booking
- **🔧 Auto Service** - Vehicle service scheduling

### Voice Features
- **WebRTC Recording** - High-quality audio capture
- **Real-time Transcription** - Live speech-to-text
- **Audio Playback** - AI voice responses
- **Confidence Scoring** - Transcription accuracy indicators

---

## 🔧 Configuration

### Environment Variables
```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Database  
DATABASE_URL=sqlite:///./speech_ai.db

# AI Models
WHISPER_MODEL=base
OLLAMA_MODEL=llama3.2:3b

# Frontend
NODE_ENV=production
```

### React Configuration
Edit `frontend/src/services/ApiService.js`:
```javascript
const API_BASE_URL = process.env.NODE_ENV === 'production' 
  ? window.location.origin 
  : 'http://localhost:8000';
```

### AI Model Selection
```bash
# Faster model (1.3GB)
ollama pull llama3.2:1b

# Default model (2.0GB)  
ollama pull llama3.2:3b

# Best quality (4.1GB)
ollama pull llama3.2:7b
```

---

## 🛠️ Development

### Frontend Development
```bash
cd frontend

# Development server with hot reload
npm start

# Production build
npm run build  

# Run tests
npm test
```

### Backend Development
```bash
# Run with hot reload
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Format code
black . && flake8

# Run tests  
pytest
```

### Adding Features

#### New React Components
```bash
# Add component to frontend/src/components/
touch frontend/src/components/NewComponent.js
```

#### New API Endpoints
```python
# Add routes to api/main.py
@app.post("/api/new-endpoint")
async def new_endpoint():
    return {"message": "Hello World"}
```

---

## 🚀 Deployment

### Production Build
```bash
# Build React frontend
cd frontend
npm run build
cd ..

# Start production server
python main.py
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim

# Install Node.js
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
RUN apt-get install -y nodejs

WORKDIR /app
COPY . .

# Install dependencies
RUN pip install -r requirements.txt
RUN cd frontend && npm install && npm run build

EXPOSE 8000
CMD ["python", "main.py"]
```

### Nginx Configuration
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

---

## 🔍 Troubleshooting

### Common Issues

**Frontend not loading:**
```bash
cd frontend
npm run build
```

**API connection failed:**
- Check backend is running on port 8000
- Verify CORS settings in FastAPI

**WebSocket connection failed:**
- Check firewall settings  
- Ensure WebSocket support in proxy

**Voice recording not working:**
- Enable microphone permissions in browser
- Use HTTPS for production (WebRTC requirement)

**Ollama model not found:**
```bash
ollama pull llama3.2:3b
ollama list
```

### Performance Issues

**Slow responses:**
1. Use smaller AI model (`llama3.2:1b`)
2. Enable CUDA acceleration
3. Check system resources
4. Optimize max_tokens setting

**High memory usage:**
1. Close unused applications
2. Use CPU-only mode if GPU memory limited
3. Reduce model size

---

## 📦 Dependencies

### Python (Backend)
```txt
fastapi              # High-performance web framework
uvicorn             # ASGI server
pydantic            # Data validation
torch               # Deep learning framework
openai-whisper      # Speech recognition
TTS                 # Text-to-speech
sqlalchemy          # Database ORM
websockets          # WebSocket support
aiohttp             # Async HTTP client
```

### JavaScript (Frontend)  
```json
{
  "@mui/material": "^5.15.0",
  "@mui/icons-material": "^5.15.0", 
  "react": "^18.2.0",
  "framer-motion": "^10.16.16",
  "axios": "^1.6.2",
  "socket.io-client": "^4.7.4",
  "react-hot-toast": "^2.4.1"
}
```

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Make changes and test thoroughly
4. Commit changes (`git commit -m 'Add amazing feature'`)
5. Push to branch (`git push origin feature/amazing-feature`)
6. Open Pull Request

### Code Style
- **Python**: Black formatting, flake8 linting
- **JavaScript**: ESLint with React rules
- **Components**: Functional components with hooks
- **API**: RESTful design with OpenAPI docs

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **[FastAPI](https://fastapi.tiangolo.com/)** - Modern web framework
- **[React](https://reactjs.org/)** - Frontend library  
- **[Material-UI](https://mui.com/)** - React component library
- **[Framer Motion](https://www.framer.com/motion/)** - Animation library
- **[Ollama](https://ollama.ai/)** - Local AI model hosting
- **[OpenAI Whisper](https://openai.com/research/whisper)** - Speech recognition
- **[Coqui TTS](https://coqui.ai/)** - Text-to-speech synthesis

---

<div align="center">

**🎤 Speech AI v2.0 - Professional conversational AI with modern React frontend**

[🚀 Quick Start](#-quick-start) • [🎨 UI Features](#-modern-ui-features) • [🔧 Configuration](#-configuration) • [🚀 Deploy](#-deployment)

**Built with ❤️ using modern web technologies**

</div>