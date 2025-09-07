"""
CUDA-Accelerated Speech-to-Text Module
Handles voice recognition with GPU acceleration
"""

import torch
import whisper
import tempfile
import os
import time
import logging
import numpy as np
from typing import Tuple

logger = logging.getLogger(__name__)

def check_cuda_availability():
    """Check CUDA availability and setup"""
    cuda_info = {
        'available': torch.cuda.is_available(),
        'device_count': torch.cuda.device_count() if torch.cuda.is_available() else 0,
        'device_name': torch.cuda.get_device_name(0) if torch.cuda.is_available() else "None",
        'memory_gb': torch.cuda.get_device_properties(0).total_memory / 1e9 if torch.cuda.is_available() else 0
    }
    
    if cuda_info['available']:
        logger.info(f"✅ CUDA Available: {cuda_info['device_name']} ({cuda_info['memory_gb']:.1f}GB)")
    else:
        logger.warning("⚠️ CUDA not available - using CPU (will be slower)")
    
    return cuda_info

class CUDAAcceleratedSTT:
    """CUDA-accelerated speech recognition with Whisper"""
    
    def __init__(self, model_size: str = "base", device: str = "auto"):
        self.model_size = model_size
        self.device = self._get_device(device)
        self.model = None
        self.cuda_info = check_cuda_availability()
        self._load_model()
    
    def _get_device(self, device: str) -> str:
        """Determine the best device to use"""
        if device == "auto":
            return "cuda" if torch.cuda.is_available() else "cpu"
        return device
    
    def _load_model(self):
        """Load Whisper model with CUDA acceleration"""
        try:
            logger.info(f"Loading Whisper {self.model_size} on {self.device}...")
            start_time = time.time()
            
            self.model = whisper.load_model(self.model_size, device=self.device)
            
            load_time = time.time() - start_time
            logger.info(f"✅ Whisper model loaded in {load_time:.2f}s")
            
            # Warm up the model
            if self.cuda_info['available']:
                self._warmup_model()
                
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def _warmup_model(self):
        """Warm up CUDA model for faster inference"""
        try:
            # Create dummy audio for warmup
            dummy_audio = torch.randn(16000, device=self.device)  # 1 second of audio
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                import torchaudio
                torchaudio.save(tmp_file.name, dummy_audio.unsqueeze(0).cpu(), 16000)
                
                # Run inference once to warm up
                _ = self.model.transcribe(tmp_file.name)
                os.unlink(tmp_file.name)
                
            logger.info("🔥 CUDA model warmed up for optimal performance")
        except Exception as e:
            logger.warning(f"Model warmup failed: {e}")
    
    async def transcribe(self, audio_data: bytes) -> Tuple[str, float]:
        """Transcribe audio with CUDA acceleration"""
        start_time = time.time()
        
        try:
            # Save audio to temp file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                tmp_file.write(audio_data)
                tmp_path = tmp_file.name
            
            # Transcribe with GPU acceleration
            result = self.model.transcribe(tmp_path)
            
            # Cleanup
            os.unlink(tmp_path)
            
            # Extract results
            text = result["text"].strip()
            confidence = np.mean([
                segment.get("confidence", 0.8)
                for segment in result.get("segments", [{"confidence": 0.8}])
            ])
            
            processing_time = time.time() - start_time
            logger.info(f"STT processed in {processing_time:.3f}s (CUDA: {self.cuda_info['available']})")
            
            return text, confidence
            
        except Exception as e:
            logger.error(f"STT transcription failed: {e}")
            return "", 0.0