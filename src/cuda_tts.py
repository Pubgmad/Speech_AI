"""
CUDA-Accelerated Text-to-Speech Module
Handles voice synthesis with GPU acceleration
"""

import tempfile
import os
import time
import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    from TTS.api import TTS
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    logger.warning("TTS not available - install with: pip install TTS")

class CUDAAcceleratedTTS:
    """CUDA-accelerated text-to-speech with Coqui TTS"""
    
    def __init__(self, model_name: str = None, device: str = "auto"):
        self.device = self._get_device(device)
        self.model_name = model_name or "tts_models/en/ljspeech/tacotron2-DDC"
        self.model = None
        from .cuda_stt import check_cuda_availability
        self.cuda_info = check_cuda_availability()
        self._load_model()
    
    def _get_device(self, device: str) -> str:
        """Determine the best device to use"""
        if device == "auto":
            import torch
            return "cuda" if torch.cuda.is_available() else "cpu"
        return device
    
    def _load_model(self):
        """Load TTS model with CUDA acceleration"""
        if not TTS_AVAILABLE:
            logger.warning("TTS not available - install with: pip install TTS")
            return
            
        try:
            logger.info(f"Loading TTS model {self.model_name} on {self.device}...")
            start_time = time.time()
            
            # Initialize with GPU support
            self.model = TTS(model_name=self.model_name, gpu=self.cuda_info['available'])
            
            load_time = time.time() - start_time
            logger.info(f"✅ TTS model loaded in {load_time:.2f}s")
            
        except Exception as e:
            logger.error(f"Failed to load TTS model: {e}")
            # Fallback to basic model
            try:
                self.model = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", gpu=False)
                logger.info("✅ TTS loaded with CPU fallback")
            except:
                logger.error("TTS initialization failed completely")
                self.model = None
    
    async def synthesize(self, text: str) -> Optional[bytes]:
        """Synthesize speech with CUDA acceleration"""
        if not self.model:
            return None
            
        start_time = time.time()
        
        try:
            # Create temp file for output
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                tmp_path = tmp_file.name
            
            # Generate speech with GPU acceleration
            self.model.tts_to_file(text=text, file_path=tmp_path)
            
            # Read generated audio
            with open(tmp_path, 'rb') as f:
                audio_data = f.read()
            
            # Cleanup
            os.unlink(tmp_path)
            
            processing_time = time.time() - start_time
            logger.info(f"TTS processed in {processing_time:.3f}s (CUDA: {self.cuda_info['available']})")
            
            return audio_data
            
        except Exception as e:
            logger.error(f"TTS synthesis failed: {e}")
            return None