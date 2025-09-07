"""
Ollama Integration Service
Handles dynamic AI responses with context management
"""

import aiohttp
import json
import logging
import time
from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ConversationContext:
    session_id: str
    messages: List[Dict[str, str]]
    business_type: str = "general"
    user_info: Dict[str, str] = None
    performance_metrics: Dict[str, float] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.user_info is None:
            self.user_info = {}
        if self.performance_metrics is None:
            self.performance_metrics = {"stt_time": 0, "llm_time": 0, "tts_time": 0}

class OllamaService:
    """Enhanced Ollama service for dynamic AI responses"""
    
    def __init__(self, model: str = "llama3.2:3b", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        self.session = None
        self._model_loaded = False
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30))
        await self._ensure_model_loaded()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def _ensure_model_loaded(self):
        """Pre-load model for faster responses"""
        if not self._model_loaded:
            try:
                await self._generate("Hello", stream=False)
                self._model_loaded = True
                logger.info(f"✅ Ollama model {self.model} pre-loaded")
            except Exception as e:
                logger.warning(f"⚠️ Model pre-loading failed: {e}")
    
    async def _generate(self, prompt: str, stream: bool = False) -> str:
        """Core generation method with optimized parameters"""
        try:
            async with self.session.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": stream,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "max_tokens": 150,  # Optimized for voice
                        "stop": ["User:", "Human:", "\n\n"],
                        "repeat_penalty": 1.1
                    }
                }
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('response', '').strip()
                else:
                    raise Exception(f"Ollama API error: {response.status}")
                    
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return "I'm experiencing technical difficulties. Please try again."
    
    def _create_context_prompt(self, context: ConversationContext, message: str) -> str:
        """Create context-aware prompt"""
        
        business_prompts = {
            "lenskart": "You are a helpful Lenskart eyecare assistant. Keep responses conversational and under 2 sentences.",
            "clinic": "You are a medical clinic assistant. Be professional but conversational. Keep responses brief.",
            "auto_service": "You are an auto service assistant. Be friendly and brief - this is a conversation.",
            "general": "You are a helpful assistant. Keep responses conversational and concise."
        }
        
        system_prompt = business_prompts.get(context.business_type, business_prompts["general"])
        
        # Build conversation history (last 3 messages for context)
        recent_messages = context.messages[-3:] if len(context.messages) > 3 else context.messages
        history = ""
        
        for msg in recent_messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            if role == 'user':
                history += f"User: {content}\n"
            elif role == 'assistant':
                history += f"Assistant: {content}\n"
        
        prompt = f"""{system_prompt}

{history}User: {message}
Assistant:"""
        
        return prompt
    
    async def get_response(self, context: ConversationContext, message: str) -> str:
        """Get AI response with full context"""
        prompt = self._create_context_prompt(context, message)
        return await self._generate(prompt, stream=False)