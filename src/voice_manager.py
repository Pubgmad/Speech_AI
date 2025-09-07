"""
Complete Voice Pipeline Manager
Orchestrates STT, AI, and TTS with performance monitoring
"""

import time
import logging
from typing import Dict, Tuple
from datetime import datetime

from .cuda_stt import CUDAAcceleratedSTT, check_cuda_availability
from .cuda_tts import CUDAAcceleratedTTS
from .ollama_service import OllamaService, ConversationContext

logger = logging.getLogger(__name__)

class VoiceManager:
    """Complete voice pipeline with CUDA acceleration and performance monitoring"""
    
    def __init__(self):
        self.stt = None
        self.tts = None
        self.ollama = None
        self.conversations: Dict[str, ConversationContext] = {}
        self.cuda_info = check_cuda_availability()
    
    async def __aenter__(self):
        """Initialize all services"""
        try:
            # Initialize STT with CUDA
            self.stt = CUDAAcceleratedSTT(
                model_size="base",  # Fast model for real-time
                device="cuda" if self.cuda_info['available'] else "cpu"
            )
            
            # Initialize TTS with CUDA  
            self.tts = CUDAAcceleratedTTS(
                device="cuda" if self.cuda_info['available'] else "cpu"
            )
            
            # Initialize Ollama
            self.ollama = await OllamaService().__aenter__()
            
            logger.info("✅ All voice services initialized")
            return self
            
        except Exception as e:
            logger.error(f"Voice service initialization failed: {e}")
            raise
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.ollama:
            await self.ollama.__aexit__(exc_type, exc_val, exc_tb)
    
    def get_or_create_conversation(self, session_id: str, business_type: str = "general") -> ConversationContext:
        """Get or create conversation context"""
        if session_id not in self.conversations:
            self.conversations[session_id] = ConversationContext(
                session_id=session_id,
                messages=[],
                business_type=business_type
            )
        return self.conversations[session_id]
    
    async def process_voice_message(self, session_id: str, audio_data: bytes, business_type: str = "general") -> Tuple[str, str, Dict, str]:
        """Complete voice processing pipeline with CUDA acceleration"""
        total_start = time.time()
        
        # Get conversation context
        context = self.get_or_create_conversation(session_id, business_type)
        
        # Step 1: Speech-to-Text (CUDA accelerated)
        stt_start = time.time()
        transcribed_text, confidence = await self.stt.transcribe(audio_data)
        stt_time = time.time() - stt_start
        
        if confidence < 0.3:
            return transcribed_text, "Sorry, I couldn't understand the audio clearly.", {
                "error": "low_confidence",
                "confidence": confidence,
                "stt_time": stt_time
            }, None
        
        # Add user message to context
        context.messages.append({
            "role": "user",
            "content": transcribed_text,
            "timestamp": datetime.now().isoformat(),
            "confidence": confidence
        })
        
        # Step 2: Generate AI response (Ollama)
        llm_start = time.time()
        context.performance_metrics['stt_time'] = stt_time
        ai_response = await self.ollama.get_response(context, transcribed_text)
        llm_time = time.time() - llm_start
        
        # Add AI response to context
        context.messages.append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Step 3: Text-to-Speech (CUDA accelerated)
        tts_start = time.time()
        audio_response = await self.tts.synthesize(ai_response)
        tts_time = time.time() - tts_start
        
        # Update performance metrics
        context.performance_metrics.update({
            "stt_time": stt_time,
            "llm_time": llm_time, 
            "tts_time": tts_time,
            "total_time": time.time() - total_start
        })
        
        # Convert audio to base64 for web transmission
        audio_b64 = None
        if audio_response:
            import base64
            audio_b64 = base64.b64encode(audio_response).decode()
        
        metadata = {
            "session_id": session_id,
            "transcribed_text": transcribed_text,
            "confidence": confidence,
            "performance": context.performance_metrics,
            "cuda_enabled": self.cuda_info['available'],
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Voice pipeline: STT={stt_time:.3f}s, LLM={llm_time:.3f}s, TTS={tts_time:.3f}s")
        
        return transcribed_text, ai_response, metadata, audio_b64
    
    async def process_text_message(self, session_id: str, message: str, business_type: str = "general") -> Tuple[str, Dict]:
        """Process text message with context"""
        start_time = time.time()
        
        context = self.get_or_create_conversation(session_id, business_type)
        
        # Add user message
        context.messages.append({
            "role": "user",
            "content": message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Get AI response
        ai_response = await self.ollama.get_response(context, message)
        
        # Add AI response
        context.messages.append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now().isoformat()
        })
        
        response_time = (time.time() - start_time) * 1000
        
        return ai_response, {
            "session_id": session_id,
            "response_time_ms": round(response_time),
            "message_count": len(context.messages),
            "business_type": context.business_type,
            "cuda_enabled": self.cuda_info['available'],
            "timestamp": datetime.now().isoformat()
        }